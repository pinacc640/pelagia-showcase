import {gl,program,full,binary,mesh,draw,bind,texture,noise,target,to,uniforms,run,failure,matrix,norm,dispose} from './common.js';
import {shaders as S} from './shaders.js';
async function start(){
 if(!gl||!gl.getExtension('EXT_color_buffer_float'))throw Error('此场景需要 WebGL 2 和浮点渲染支持，可先观看原成片。');
 const scene=program(S.vs,S.prog_fragment_shader),shadow=program(S.vs,'#version 300 es\nprecision highp float;void main(){}'),post=program(S.post_vertex_shader,S.post_fragment_shader),snow=program(S.snow_vertex_shader,S.snow_fragment_shader);
 const [vertices,indices,...maps]=await Promise.all([binary('web/vertices.bin.gz'),binary('web/indices.bin.gz',Uint32Array),...['c1','b1','c2','b2'].map(n=>texture('web/'+n+'.png',{flip:true})),texture('source/plume7.png',{repeat:false})]);
 const model=mesh(scene,vertices,[['p',3],['normal',3],['attr',4]],indices),n=noise(64,true),shade=target(1024,1024,{shadow:true}),particles=Float32Array.from({length:10000*4},(_,i)=>[Math.random()*12-6,Math.random()*10-7,Math.random()*6-.5,Math.random()][i%4]),snowMesh=mesh(snow,particles,[['pos',4]]);let frame=null;
 const presets=[{name:'热泉全景',camera:{yaw:-.38,pitch:.22,radius:7.2,target:[0,.7,2]}},{name:'管虫群落',camera:{yaw:-.28,pitch:.22,radius:2.2,target:[-1,-.5,.65]}},{name:'烟囱顶端',camera:{yaw:.3,pitch:.2,radius:3.1,target:[0,.7,3.5]}}];
 await run({camera:presets[0].camera,presets,radius:[.65,16],bounds:[[-6,6],[-5,8],[.1,6]],time:20,label:'实时三维',audio:true},({time,pos,camera,width,height})=>{
  if(!frame||frame.w!==width||frame.h!==height){dispose(frame);frame=target(width,height,{hdr:true});}
  const scale=.39,view=matrix(pos,camera.target,scale,width/height),light=pos.map((x,i)=>x-.81*view.right[i]+.54*view.up[i]),lamp=matrix(light,camera.target,.94,1),focus=Math.hypot(...pos.map((x,i)=>x-camera.target[i]));
  gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);to(shade);uniforms(shadow,{view:lamp.view,time});draw(model);
  to(frame,[0,0,0,32]);maps.forEach((t,i)=>bind(t,i+3));bind(n,0,gl.TEXTURE_3D);bind(shade.depth,1);
  uniforms(scene,{view:view.view,time,lamp:lamp.view,cam:pos,light,power:5.17*(.8+focus**1.66),tex:0,sm:1,c1:3,b1:4,c2:5,b2:6,plume:7});draw(model);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);uniforms(snow,{view:view.view,time:time%90,res:height/540});gl.bindVertexArray(snowMesh.vao);gl.drawArrays(gl.POINTS,0,snowMesh.count);gl.depthMask(true);gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);
  to(null);bind(frame.color,2);bind(n,0,gl.TEXTURE_3D);uniforms(post,{src:2,tex:0,time,focus,cam:pos,basis:view.basis});full();gl.drawArrays(gl.TRIANGLES,0,3);
 });
}start().catch(failure);
