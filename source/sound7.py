"""Pacific Ocean Sound Recordings, MBARI MARS, 2021-04-01 00:00 UTC, first 60 s. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ https://doi.org/10.1109/OCEANS.2016.7761363 https://pacific-sound-2khz.s3.amazonaws.com/2021/04/MARS-20210401T000000Z-2kHz.wav . Filtered, resampled and mixed with synthetic ROV and water flow."""
import numpy as np,wave
from scipy.signal import butter,sosfiltfilt,resample_poly
from scipy.io.wavfile import write
from scipy.interpolate import PchipInterpolator
from pathlib import Path
root=Path(__file__).parent
with wave.open(str(root/'mars7.bin')) as f:
 assert f.getparams()[:3]==(1,3,2000)
 x=np.frombuffer(f.readframes(120000),'u1').reshape(-1,3).astype(float)@[1,256,65536]
x[x>=8388608]-=16777216
def filt(x,l,h,sr=48000):
 y=sosfiltfilt(butter(3,[l,h],fs=sr,btype='band',output='sos'),x)
 return y/np.std(y)
bed=resample_poly(filt(x,32,865,2000),24,1)
t=np.arange(len(bed))/48000
rng=np.random.default_rng(774)
def wash(l,h):
 return filt(rng.normal(size=len(t)),l,h)
thrust=PchipInterpolator([0,7,14,21,27,32,39,45,52,60],[.7,.63,.21,.44,.34,.16,.41,.3,.76,.45])(t)
phi=np.cumsum(2*np.pi*(54+19*thrust+1.3*np.sin(t*.91)+.6*np.sin(t*2.77))/48000)
motor=thrust*(.33*np.sin(phi)+.22*np.sin(2*phi)+.09*np.sin(5*phi)+.52*wash(60,205))
flow=(.15+.13*thrust+.19*np.exp(-((t-15)/6)**2))*wash(210,1320)
common=bed+motor+flow
stereo=np.stack([common+.075*wash(280,1980) for _ in range(2)],1)
stereo*=np.minimum(1,np.minimum(t/.95,(60-t)/1.65))[:,None]
stereo*=min(.79/abs(stereo).max(),.092/stereo.std())
print('peak RMS',abs(stereo).max(),stereo.std())
write(root/'water7.wav',48000,(stereo*32767).astype('int16'))
