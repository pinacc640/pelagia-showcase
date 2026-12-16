"""Pelagia Drift V7. Python + numpy scipy moderngl Pillow and ffmpeg.
python drift_v7.py --film [path/to/water7.wav]. Without --film: contact sheet.
Coordinates in metres. CC0 texture maps by Poly Haven: https://polyhaven.com/a/dark_rock_02 and https://polyhaven.com/a/rock_face_03.
"""
import sys,os,time,subprocess
from pathlib import Path
import numpy as np, moderngl as gl
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
film='--film' in sys.argv
W,H=(1920,1080) if film else (960,540)
ctx=gl.create_standalone_context(require=330)
print(ctx.info['GL_RENDERER'],flush=True)
rng=np.random.default_rng(8357)
u=rng.uniform
pi=np.pi
sin,cos=np.sin,np.cos
def unit(x):
 return x/np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))
def field(n,octaves):
 a=np.zeros((n,n))
 for freq,amp in octaves:
  a+=amp*map_coordinates(rng.normal(size=(freq+3,freq+3)),np.mgrid[1:freq+1:complex(n),1:freq+1:complex(n)],order=3)
 return a
N=680
X,Y=np.mgrid[-8:8:680j,-5:11:680j]
Z=field(N,[(4,.29),(11,.14),(24,.081),(48,.05),(105,.027),(215,.016),(460,.009)])+.14*Y
Z+=1.15*np.exp(-((X-.45*Y)**2+(Y-.85)**2)*.51)+.7*np.exp(-((X+1.5)**2+(Y+.55)**2)*1.4)
def floor(x,y):
 return map_coordinates(Z,np.array([np.atleast_1d(x)+8,np.atleast_1d(y)+5])*(N-1)/16,order=1,mode='nearest').squeeze()
verts=[];indices=[];offset=0
def grid(P,kind,r=0,s=0,t=0,normal=None):
 global offset
 m,n=P.shape[:2]
 if normal is None: normal=unit(np.cross(*np.gradient(P,axis=(0,1))))
 attrs=np.stack(np.broadcast_arrays(kind,r,s,t,np.zeros((m,n)))[:4],-1)
 verts.append(np.concatenate((P,normal,attrs),-1).reshape(-1,10).astype('f4'))
 i=np.arange(m*n,dtype='i4').reshape(m,n)[:-1,:-1].reshape(-1,1)+offset
 indices.append((i+np.array([0,n,1,1,n,n+1],dtype='i4')).ravel())
 offset+=m*n
def xyz(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
grid(xyz(X,Y,Z),0)
def surface(m,n):
 return np.linspace(0,1,m)[:,None],np.linspace(0,2*pi,n+1)[None,:]
# Intergrown vent flanges and pinnacles.
def tower(x,y,z,h,w,dx,dy,main=False):
 m,n=(205,144) if main else (46,36)
 v,a=surface(m,n)
 p,q=u(0,7,2)
 f=field(m,[(5,.14),(12,.076),(27,.044),(59,.023),(135,.013)])[:,:n]
 f=np.concatenate([f,f[:,:1]],1)
 f[:,-5:]=f[:,-5:]*(1-np.linspace(0,1,5))+f[:,:1]*np.linspace(0,1,5)
 taper=(1-v)**.66+.092
 rad=w*taper*(1+f+.11*sin(7*a+v*7+p)+.1*cos(3*a+q+v*4)+.064*sin(17*a+v*3)+.088*sin(v*33+sin(3*a))+ .042*cos(v*82+sin(a*7)))
 k=v*(1-v)
 P=xyz(x+dx*v+w*.52*k*sin(v*9+p)+rad*cos(a),y+dy*v+w*.43*k*cos(v*8+q)+rad*sin(a),z+h*v+w*(f*.22+.052*sin(4*a+v*8)))
 grid(P,0,v**6)
 grid(np.stack([P[-1],P[-1]*.06+np.array([x+dx,y+dy,z+h-.07])*.94]),0,1)
tower(0,.68,.48,3.12,.96,.02,.03,True)
for x,y,h,w in [(-.82,1,2.94,.57),(.73,.93,2.53,.68),(2.4,2.5,3.5,1.1),(-3,3,2.7,1.2),(-1.85,1.25,1.92,.54),(4,5,4,1.6),(-1,6,3,1.55)]:
 tower(x,y,.22,h,w,u(-.3,.3),u(-.2,.2))
 for j in range(13):
  a=u(0,6.28)
  tower(x+w*.75*cos(a),y+w*.69*sin(a),.18,h*u(.37,.96),w*u(.13,.47),.29*cos(a),.24*sin(a))
for j in range(58):
 a=u(0,6.28);v=u(.25,.94)
 w=.86*(1-v)**.67
 tower(w*cos(a),.68+w*sin(a),.48+3.12*v-.44,min(.49+3.12*(1-v),u(.48,.93)),u(.07,.29),.16*cos(a),.16*sin(a))
def pebble(x,y,z,size,shell=False):
 v,a=surface(10 if shell else 7,12 if shell else 9)
 b=pi*(v-.5)
 c=u(0,6.28)
 R=1 if shell else u(.72,1.22,(7,10))
 if not shell:R[:,-1]=R[:,0];R[[0,-1]]=1
 l=cos(a)*cos(b)*size*R
 d=sin(a)*cos(b)*size*R
 if shell:
  d*=.43+.11*sin(b);l+=.24*size*sin(b)
 else:d*=u(.49,1.)
 P=xyz(x+l*cos(c)-d*sin(c),y+l*sin(c)+d*cos(c),z+size*R*sin(b)*(.34 if shell else u(.41,1.1))+l*u(-.55,.55))
 grid(P,3 if shell else 0,v,a,u(0,1))
for j in range(3900):
 x,y=u(-4.5,4.5),u(-3,4)
 size=.013+.32*u()**6
 pebble(x,y,floor(x,y),size)
# Tubes use a local moving frame along the centreline; collapsed and empty tubes intermixed.
for x,y,num,H0 in [(-1.32,-.6,175,.84),(-.59,-.8,90,.49),(.47,-.4,125,.7),(1.1,-.18,70,.41),(-2.3,.1,110,.54),(1.94,-1.26,85,.61),(-1.1,-1.41,65,.31),(.04,-1.36,36,.25)]:
 for j in range(145):
  xx,yy=rng.normal([x,y],[.39,.26])
  pebble(xx,yy,floor(xx,yy)+.023,u(.029,.095),True)
 for j in range(int(num*1.63)):
  dx,dy=rng.normal(size=2)*[.25,.15]
  xx,yy=x+dx,y+dy
  phase=u(0,6.28);h=H0*u(.19,.86)*np.exp(-2*(dx*dx+dy*dy))
  w=u(.008,.019)*(.82+.54*h)
  v,a=surface(76,16)
  bend=u(-.094,.094)
  P=xyz(xx+h*(dx*.75*v**1.43+.24*v**1.6+.095*v*sin(phase*8+v*3)+bend*sin(v*5+phase)*v),yy+h*(dy*1.18*v**1.6+.095*v*sin(v*6+phase)),floor(xx,yy)-.055+h*v)
  T=unit(np.gradient(P,axis=0));B=unit(np.cross(T,[0,1,0]));A=np.cross(B,T)
  D=cos(a)[...,None]*B+sin(a)[...,None]*A
  bands=.5+.5*sin(v*h*163+sin(38*v+phase)*4+phase+.61*sin(a*2+v*21))
  radius=w*(.64+.31*v+.028*bands**8+.094*sin(v*21+phase)+.06*sin(a*3+phase+v*9)+.09*v**18)
  skin=P+D*radius[...,None]+T*(w*(.18*sin(a*3+phase)+.09*sin(a*8))*v**15)[...,None]
  grid(skin,1,v,phase,h,D)
  rim=skin[-1];inside=P[-1]+.86*(rim-P[-1])
  grid(np.stack([rim,inside,P[-3]+.71*(skin[-3]-P[-3])]),1,np.array([[1.],[.84],[-1.]]),phase,h)
  if u()<.15:continue
  # Arc-length parameterized branchial plume. Local offsets keep the base anchored.
  O=P[-1,0];Z0=T[-1,0];angle=u(-1.8,1.8)+.9*sin(x*4.)
  K=B[-1,0]*cos(angle)+A[-1,0]*sin(angle)
  M=np.cross(K,Z0);L=w*u(8.5,14.7);curv=u(.59,2.17)
  def arch(t):
   b=t*curv
   C=O+L/curv*(sin(b)*Z0+(1-cos(b))*K)-.23*w*Z0
   return C,cos(b)*K-sin(b)*Z0,cos(b)*Z0+sin(b)*K
  v,a=surface(36,24);t=v[...,None]
  C,E,F=arch(t)
  twist=.91*sin(phase)*t+.19*cos(phase*9.)
  J=E*cos(twist)+M*sin(twist);U=M*cos(twist)-E*sin(twist)
  width=w*(.61+u(.78,1.25)*sin(pi*v)**.8)*(1-v**5)**.48
  groove=np.exp(-((cos(a)-.085*sin(v*5+phase))/.19)**2)*sin(v*pi)**.51
  yfold=sin(a)*(1.-(.11+.13*cos(phase*3.))*groove+.14*sin(2*a+phase)*sin(pi*v))
  depth=w*(.79+.58*sin(v*pi))*(1-v**4)**.58
  body=C+J*(width*cos(a))[...,None]+U*(depth*yfold)[...,None]
  grid(body,2,v,phase,cos(a),body-O)
# A zoarcid with an undulating posterior, continuous fin and paired pectorals.
v,a=surface(154,48)
def profile(v):
 return .028*(1-v)**.84*(1-np.exp(-v*36))**.52*(1+.11*np.exp(-((v-.11)/.085)**2))
def centre(v):return -.007*np.exp(-v*19)+.004*sin(5*v)
r=profile(v)
grid(xyz(.398*v-.199,r*cos(a),centre(v)+r*sin(a)*(1.1+.15*sin(v*5))),4,v,a,0)
for side in (-1,1):
 v,a=surface(19,24)
 b=(v-.5)*pi
 for j in [0,1]:
  rad=[.0054,.0037][j]
  grid(xyz(-.163+rad*cos(b)*cos(a),side*(.022+.002*j+rad*.67*cos(b)*sin(a)),.007+rad*sin(b)),5,.09,a,j)
 for gill in [False,True]:
  v,a=surface(30,6)
  q=.19+.02*sin(v*pi) if gill else .002+.111*v
  b=(v-.5)*1.78 if gill else -.23-.23*sin(v*pi)
  grid(xyz(q*.398-.199,side*(profile(q)*cos(b)+.00055+.00055*cos(a)),centre(q)+profile(q)*sin(b)*(1.1+.15*sin(q*5))+.00083*sin(a)),5,q,a,2)
 v,a=surface(48,12);a=a/(2*pi)
 grid(xyz(-.122+.066*v,.021*side*(1+1.36*v),-.004-.019*v+.034*(a-.5)*sin(pi*v)**.58),6,.193+.166*v,a,side)
 v,a=surface(86,6);v=.24+.76*v;a=a/(2*pi)
 grid(xyz(.398*v-.199,0,centre(v)+side*(profile(v)*1.04+.013*a*sin((v-.24)*pi/.76)**.58)),6,v,a,0)
print(offset,'vertices',flush=True)
vb=ctx.buffer(np.vstack(verts).tobytes());ib=ctx.buffer(np.concatenate(indices).tobytes())
del verts,indices

maps=[]
for rock in ['dark_rock_02','rock_face_03']:
 def readmap(n):
  return Image.open(Path(__file__).parent/(rock+'_'+n+'.jpg')).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 for pic in [Image.merge('RGBA',(*readmap('Diffuse').convert('RGB').split(),readmap('AO').convert('L'))),Image.merge('RGBA',(*readmap('nor_gl').convert('RGB').split()[:2],readmap('Rough').convert('L'),readmap('Displacement').convert('L')))]:
  tex=ctx.texture(pic.size,4,pic.tobytes());tex.build_mipmaps();maps.append(tex)
noise=ctx.texture3d((96,)*3,4,rng.integers(256,size=96**3*4,dtype='u1').tobytes())
noise.build_mipmaps()
shadow=ctx.depth_texture((2048,)*2);shadow.repeat_x=shadow.repeat_y=False
sf=ctx.framebuffer(depth_attachment=shadow)
scene=ctx.texture((W,H),4,dtype='f2');scene.repeat_x=scene.repeat_y=False
fb=ctx.framebuffer([scene],ctx.depth_renderbuffer((W,H)))
out=ctx.simple_framebuffer((W,H))
vs="""#version 330
in vec3 p,normal;in vec4 attr;uniform mat4 view;uniform float time;
out vec3 P,N;out vec4 a;
void main(){
 P=p;N=normal;a=attr;
 if(attr.x>=4.){
 float v=attr.y;
 P.y+=.065*v*v*sin(time*9.-v*8.+sin(time*3.))+.006*sin(time*4.-v*3.);
 P.z+=.007*v*sin(time*3.+v);
 if(attr.x==6.)P.y+=attr.w*.012*v*sin(time*8.);
 P*=.79;
 P+=vec3(.57-.26*(time-41.)+.023*sin(3.*time),-1.03+.123*sin(time*.83),.92+.102*sin(time*.92));
 }
 if(attr.x==2.){
 float s=attr.z;
 float pull=smoothstep(.978,1.,sin(.54*time+12.*s))*.22;
 P-=normal*pull;
 P.xy+=min(.143,length(normal))*attr.y*attr.y*(1.-pull)*vec2(.042*sin(time*1.27+p.y*4.+.6*s)+.034*sin(time*.76+p.x*4.),.024*sin(time*1.46+s));
 }
 gl_Position=view*vec4(P,1);
}"""
sh=ctx.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
sv=ctx.vertex_array(sh,[(vb,'3f 3f 4f','p','normal','attr')],ib)
prog=ctx.program(vertex_shader=vs,fragment_shader="""#version 330
in vec3 P,N;in vec4 a;out vec4 frag;
uniform mat4 lamp;uniform vec3 cam,light;uniform float power;
uniform sampler2D plume;
uniform sampler2D c1,c2,b1,b2;
vec4 triplanar(sampler2D im,vec3 x,vec3 w){
 return texture(im,x.yz)*w.x+texture(im,x.xz)*w.y+texture(im,x.xy)*w.z;
}
uniform sampler2DShadow sm;uniform sampler3D tex;
vec4 noise4(vec3 p){return texture(tex,p/96.)-.5;}
void main(){
 vec3 V=cam-P,L=light-P;float d=length(V),r=length(L);V/=d;L/=r;
 vec3 n=normalize(N);if(dot(n,V)<0.)n=-n;
 vec4 big=noise4(P*2.8),mid=noise4(P*13.+big.xyz*1.3),grain=noise4(P*55.),fine=noise4(P*202.);
 float var=big.x+.66*mid.x+.49*grain.x+.34*fine.x;
 vec3 base;float shine=.014;
 if(a.x<.5){
 vec3 w=pow(abs(n),vec3(4));w/=dot(w,vec3(1));
 vec3 p=P*.47;vec3 p2=P*.62+.34;
 vec4 m=triplanar(b1,p,w),m2=triplanar(b2,p2,w);
 float f=smoothstep(-.19,.46,big.z+.34*mid.y+.76*(m2.w-m.w)+.39*a.y+.11*n.z);
 vec4 stone=mix(triplanar(c1,p,w),triplanar(c2,p2,w)*vec4(.69,.77,.86,1.),f);
 vec4 normal=mix(m,m2,f);
 vec2 delta=2.*normal.xy-1.;
 n=normalize(n+1.88*(w.x*vec3(0,delta)+w.y*vec3(delta.x,0,delta.y)+w.z*vec3(delta,0))+.5*fine.xyz+.41*grain.yzw);
 base=pow(stone.rgb,vec3(1.86))*1.59*pow(stone.a,2.);
 float salt=smoothstep(.45,.88,var+.43*a.y+.13*n.z+.08+.39*(normal.w-.5));
 base=mix(base,vec3(.58,.56,.49)*stone.a,salt*.64);
 base*=exp(.91*grain.z+.61*fine.x+.62*mid.y+.55*big.z);
 shine=.044*(1.-normal.b);
 }else if(a.x<1.5){
 float rings=pow(.5+.5*sin(a.y*a.w*420.+grain.r*4.+mid.y*5.+2.*sin(a.y*47.+a.z)),6.);
 n=normalize(n+.25*grain.xyz+.21*fine.xyz+vec3(0,0,.09*rings));
 base=mix(vec3(.134,.088,.033),vec3(.54,.51,.43),smoothstep(.21,.97,a.y+.43*var+.18*sin(a.z*14.)+.19*grain.r));
 base*=.77+.045*rings+.33*fine.z+.21*sin(a.z*31.);
 base*=smoothstep(-.3,.8,a.y+.32)+.07;
 base=mix(base,vec3(.073,.039,.008),smoothstep(.34,.7,mid.y+grain.z*.82+fine.x*.7-.17*a.y));
 }else if(a.x<2.5){
 float warm=.5+.5*sin(a.z*5.12);
 vec2 uv7=vec2(.094+.78*a.y+.063*sin(a.z*6.)+.021*sin(a.z*13.+a.y*8.),.5+.41*a.w+.041*sin(a.y*6.+a.z*3.));
 vec3 tissue=mix(textureLod(plume,uv7,2.6).rgb,texture(plume,uv7).rgb,.60);
 tissue=mix(tissue,vec3(.48,.125,.138),.23);
 base=pow(tissue,vec3(1.88))*vec3(1.12,.79,.66)*mix(vec3(.67,.63,.71),vec3(1.48,1.21,.92),warm);
 base*=.91+.24*fine.r+.13*sin(242.*a.y+a.z+grain.r);
 shine=.014;
 }else if(a.x>3.5){
 float mottling=noise4(vec3(a.y*27.,cos(a.z)*3.,sin(a.z)*3.)).x;
 base=mix(vec3(.38,.31,.23),vec3(.093,.072,.061),smoothstep(-.85,.65,sin(a.z)+mottling));
 base*=.89+.73*mottling+.33*fine.x+.16*sin(65.*a.y+4.*mottling);shine=.052;
 if(a.x==5.){base=a.w==0.?vec3(.21,.15,.08):vec3(.003);shine=a.w==2.?0.:.35;}
 if(a.x==6.)base=vec3(.085,.062,.049)*(.85+.14*sin(a.y*301.));
 }else{
 base=mix(vec3(.04,.021,.014),vec3(.23,.13,.053),a.y*a.y)*(.81+.14*cos(a.y*105.));shine=.13;
 }
 if(a.x==2.){n=normalize(cross(dFdx(P),dFdy(P)));if(dot(n,V)<0.)n=-n;}
 float nl=dot(n,L);
 vec4 s=lamp*vec4(P+.002*n,1);vec3 q=s.xyz/s.w*.5+.5;
 float vis=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 vis+=texture(sm,vec3(q.xy+vec2(i,j)*.00058,q.z-.000016))/9.;
 float cone=exp(-9.8*dot(q.xy-.5,q.xy-.5));
 vec3 direct=exp(-vec3(.192,.121,.097)*(d+r))*power/(.38+r*r)*cone;
 float spec=pow(max(0.,dot(n,normalize(L+V))),32.)*shine;
 float fill=.041*(.38+.62*abs(dot(n,V)))+.028*(n.z+.8);
 vec3 c=direct*(base*(fill+vis*(max(0.,nl)+(a.x==2.?.27:0.)))+spec*vis);
 if(a.x==2.){
 float edge=pow(1.-abs(dot(n,V)),3.);
 c+=direct*(vec3(.036,.009,.011)*edge*(.31+vis)+vec3(.011,.001,.002)*max(0.,-nl))*(1.-.8*smoothstep(.32,1.97,a.w));
 }
 frag=vec4(c,d);
}""")
vao=ctx.vertex_array(prog,[(vb,'3f 3f 4f','p','normal','attr')],ib)
for i,name in enumerate(['c1','b1','c2','b2']):prog[name]=3+i
im7=Image.open(Path(__file__).parent/'plume7.png')
red=ctx.texture(im7.size,3,im7.tobytes());red.build_mipmaps();red.repeat_x=red.repeat_y=False
prog['plume']=7
prog['tex']=0;prog['sm']=1
post=ctx.program(vertex_shader="""#version 330
out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2.*uv-1.,0,1);}""",fragment_shader="""#version 330
in vec2 uv;out vec4 frag;uniform sampler2D src;uniform sampler3D tex;
uniform float time,focus;uniform vec3 cam;uniform mat3 basis;
float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 cloud(vec3 col,vec3 ray,float d){
 vec3 O=vec3(.02,.71,3.56)-cam;
 float t=dot(O,ray);
 if(t<0.||d<t-1.3||length(O-t*ray)>2.7)return col;
 float start=min(t+1.35,d);
 for(int i=0;i<52;i++){
 float h=start-.052*(float(i)+hash(gl_FragCoord.xy));vec3 p=h*ray-O;
 if(p.z<0.||h<0.)continue;
 p.x-=(.3+.1*sin(p.z*5.-time*1.3))*p.z;
 float w=.069+.47*p.z;
 if(length(p.xy)>w*2.3)continue;
 vec3 b=(p-vec3(0,0,time*.41))*4.;
 vec3 swirl=textureLod(tex,(b+1.18*textureLod(tex,(b*.63+time*.24)/96.,0.).xyz)/96.,0.).rgb-.5;
 p.xy+=swirl.xy*w*1.3;
 float f=textureLod(tex,(b*2.7+swirl*2.)/96.,0.).r*.6+.4*textureLod(tex,b*9./96.,0.).r;
 float m=smoothstep(.04,.73,1.-length(p.xy)/w+.96*(f-.45));
 col=mix(col,vec3(.006,.007,.009)*(.055+f*f*2.3),m*.39);
 }return col;
}
void main(){
 vec2 xy=uv-.5;vec2 st=.5+xy*(.976+.069*dot(xy,xy));
 vec3 ray=normalize(basis*vec3(st*2.-1.,1.));
 vec2 px=1./vec2(textureSize(src,0));
 vec4 sample0=texture(src,st);float d=sample0.a;
 float blur=min(9.,5.4*abs(focus/d-1.))+.79;
 vec3 c=sample0.rgb;float ao=0.;
 for(int i=0;i<12;i++){
 float k=float(i)+.5;vec2 dir=vec2(cos(2.4*k),sin(2.4*k));
 c+=texture(src,st+dir*px*blur*sqrt(k/12.)).rgb;
 float delta=(d-texture(src,st+px*dir*k*2.).a)/d;
 ao+=smoothstep(.001,.013,delta)*(1.-smoothstep(.04,.19,delta));
 }
 c=c/13.*exp(-ao*.112);
 
 float beam=exp(-2.5*dot(xy+vec2(.09,-.065),xy+vec2(.09,-.065)));
 c+=vec3(.005,.014,.022)*beam*(1.-exp(-d*.39))*(.88+.28*texture(tex,(ray*5.+cam*.72+time*.025)/96.).x);
 c+=vec3(.005,.011,.014)*smoothstep(8.,25.,d)*beam;
 c=cloud(c,ray,d);
 c*=1.-1.07*dot(xy,xy);
 c=pow(c/(.84+c),vec3(.51));
 c+=.018*(hash(gl_FragCoord.xy+time*51.)-.5);
 frag=vec4(c,1);
}""")
quad=ctx.vertex_array(post,[])
post['src']=2;post['tex']=0

snow=ctx.program(vertex_shader="""#version 330
in vec4 pos;uniform mat4 view;uniform float time,res;out float alpha;
void main(){
 vec3 p=pos.xyz+vec3(.026*time+.044*sin(time*.43+pos.y),.06*cos(time*.51+pos.x),-.013*time+.038*sin(time*.63+pos.x));
 gl_Position=view*vec4(p,1);
 float z=max(.08,gl_Position.w);
 float sz=1.35+pos.w*pos.w*3.5/z+max(0.,1./z-.9)*3.;
 gl_PointSize=res*min(42.,sz);
 alpha=(.041+.72*pow(pos.w,5.))*exp(-.44*z)*smoothstep(.08,.68,z)*min(1.,5./sz);
}""",fragment_shader="""#version 330
in float alpha;out vec4 col;
void main(){vec2 p=gl_PointCoord-.5;col=vec4(vec3(.83,.94,1.)*alpha*exp(-dot(p,p)*12.),0);}""")
sb=ctx.buffer(u([-6,-7,-.5,0],[6,3,6,1],(31000,4)).astype('f4').tobytes())
particles=ctx.vertex_array(snow,[(sb,'4f','pos')])

def matrix(pos,target,scale,aspect,roll=0):
 f=unit(target-pos);r=unit(np.cross(f,[0,0,1]));r=cos(roll)*r+sin(roll)*np.cross(r,f)
 up=np.cross(r,f)
 mat=np.zeros((4,4));mat[:,:3]=[r/(scale*aspect),up/scale,f*1.002,f]
 mat[:,3]=-mat[:,:3]@pos;mat[2,3]-=.08
 return mat,np.stack([r*scale*aspect,up*scale,f])
from scipy.interpolate import CubicSpline
keys=np.array([
[0,-3.9,-6.8,3.88,-.61,.25,1.8],
[8,-2.65,-4.75,3.76,-.18,.56,2.61],
[15,-1.71,-3.54,3.49,-.15,.47,3.25],
[20,-1.47,-3.22,3.12,-.45,.16,2.46],
[26,-1.59,-2.96,2.56,-1.09,-.47,1.19],
[32,-1.25,-2.69,2.02,-1.01,-.6,.92],
[37,-.68,-2.62,1.79,-.44,-.56,.93],
[42,.12,-2.85,1.73,.26,-.48,.74],
[47,.97,-3.41,2.05,.47,-.25,.95],
[53,1.99,-4.73,2.86,.12,.33,1.66],
[60,3.48,-6.98,3.81,.03,.68,2.12]])
route=CubicSpline(keys[:,0],keys[:,1:],bc_type='natural')
def render(t):
 eye,target=route(t).reshape(2,3);s=.351
 eye+=np.array([.021*sin(t*.59),.022*cos(.54*t),.02*sin(.73*t)])
 target+=np.array([.022*sin(t*.72),0,.02*cos(t*.82)])
 focus=np.linalg.norm(target-eye)
 view,basis=matrix(eye,target,s,16/9,.032*sin(.49*t)+.008*sin(1.24*t))
 light=eye-.81*unit(basis[0])+.54*unit(basis[1])
 lamp,_=matrix(light,target+np.array([.26*sin(.52*t),0,.15]),.94,1)
 for i,tex in enumerate(maps):tex.use(3+i)
 red.use(7);noise.use(0);shadow.use(1);scene.use(2)
 ctx.enable(gl.DEPTH_TEST)
 for f,pr,va,mat in [(sf,sh,sv,lamp),(fb,prog,vao,view)]:
  f.use();f.clear(0,0,0,32)
  pr['view'].write(mat.T.astype('f4').tobytes());pr['time']=t
  if pr==prog:
   pr['lamp'].write(lamp.T.astype('f4').tobytes());pr['light']=tuple(light);pr['cam']=tuple(eye)
   pr['power']=5.17*(.8+focus**1.66)
  va.render()
 fb.use();ctx.enable(gl.BLEND|gl.PROGRAM_POINT_SIZE);ctx.blend_func=gl.ONE,gl.ONE
 fb.depth_mask=False
 snow['view'].write(view.T.astype('f4').tobytes());snow['time']=t;snow['res']=H/540
 particles.render(mode=gl.POINTS)
 fb.depth_mask=True;ctx.disable(gl.BLEND)
 out.use();ctx.disable(gl.DEPTH_TEST)
 post['basis'].write(basis.astype('f4').tobytes());post['time']=t;post['focus']=focus;post['cam']=tuple(eye)
 quad.render(vertices=3)
 return out.read(components=3)
if not film:
 sheet=Image.new('RGB',(1440,1350))
 for i,t in enumerate([0,9,15,20,24,27,30,33,36,39,41,43,47,52,59]):
  im=Image.frombytes('RGB',(W,H),render(t)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  if i in (4,8,10):im.save(Path(__file__).with_suffix('.%d.jpg'%i),quality=97)
  sheet.paste(im.resize((480,270)),(480*(i%3),270*(i//3)))
 sheet.save(Path(__file__).with_suffix('.jpg'),quality=95)

else:
 root=Path(__file__).resolve().parent
 audio=Path(sys.argv[2]) if len(sys.argv)>2 else root/'water7.wav'
 dest=root/'Pelagia_Drift_V7_Continuous.mp4'
 if dest.exists() or not audio.exists(): raise SystemExit('Check output name and soundtrack')
 enc=subprocess.Popen(['ffmpeg','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i',str(audio),'-vf','vflip,scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','16','-af','volume=0dB','-c:a','aac','-b:a','192k','-metadata','comment=Pacific Ocean Sound Recordings, MBARI MARS, 2021-04-01 00:00 UTC, first 60 s. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ https://doi.org/10.1109/OCEANS.2016.7761363 https://pacific-sound-2khz.s3.amazonaws.com/2021/04/MARS-20210401T000000Z-2kHz.wav . Filtered, resampled and mixed with synthetic ROV and water flow.','-movflags','+faststart','-t','60',str(dest)],stdin=subprocess.PIPE)
 start=time.time()
 for i in range(1440):
  data=render(i/24)
  enc.stdin.write(data)
  if i in (120,410,720,768,984,1330):
   Image.frombytes('RGB',(W,H),data).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((800,450)).save('finalV7_%d.jpg'%i,quality=95)
  if i%120==119 or i==11:print(i+1,round(time.time()-start,1),flush=True)
 enc.stdin.close()
 raise SystemExit(enc.wait())







