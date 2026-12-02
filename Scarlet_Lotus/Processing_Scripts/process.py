from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import json,shutil
R=Path('/workspace/Scarlet_Lotus'); T=R/'Textures';T.mkdir(exist_ok=True)
P=R/'Report_Materials';P.mkdir(exist_ok=True)
# crop coordinates exclude frame/background; metal uses the straight brushed shaft only
boxes=[(80,100,1070,1410),(70,90,1080,1430),(60,70,1090,1450),(100,220,1040,1370),(310,100,610,870),(80,100,1060,1420),(70,60,1060,1440),(90,100,1060,1400)]
tints=[(.46,.22,.10),(.24,.045,.025),(.7,.57,.44),(.065,.055,.052),(.66,.38,.10),(.32,.055,.045),(.22,.055,.026),(.52,.018,.035)]
rough=[.42,.3,.76,.19,.28,.49,.42,.65];strength=[.45,.32,.6,.06,.15,.8,.65,.25]
log=[]
for i,p in enumerate(sorted((R/'Source/originals').glob('*'))):
 name=p.stem;out=T/name;out.mkdir(exist_ok=True);rep=P/name;rep.mkdir(exist_ok=True);shutil.copy2(p,rep/'01_original.jpeg')
 im=Image.open(p).convert('RGB').crop(boxes[i]);im.save(rep/'02_crop.png');im=im.resize((2048,2048),Image.Resampling.LANCZOS)
 a=np.asarray(im,dtype=np.float32)/255;lum=a.mean(2);light=gaussian_filter(lum,90);detail=lum/(light+.001);detail=np.clip(detail,.45,1.7)
 a=np.clip(detail[:,:,None]*np.array(tints[i])[None,None,:],0,1).astype(np.float32)
 def save(a,p):Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(p)
 save(a,rep/'03_light_color.png');save(np.roll(a,(1024,1024),(0,1)),rep/'04_offset_seam.png')
 # periodic plus smooth decomposition removes boundary discontinuity without mirroring
 def periodic(s):
  h,w=s.shape;v=np.zeros_like(s);v[0,:]=s[-1,:]-s[0,:];v[-1,:]=-v[0,:];v[:,0]+=s[:,-1]-s[:,0];v[:,-1]-=s[:,-1]-s[:,0]
  yy,xx=np.meshgrid(np.arange(h),np.arange(w),indexing='ij');den=2*np.cos(2*np.pi*xx/w)+2*np.cos(2*np.pi*yy/h)-4;den[0,0]=1
  f=np.fft.fft2(v)/den;f[0,0]=0;return s-np.fft.ifft2(f).real
 a=np.stack([periodic(a[:,:,c]) for c in range(3)],2);save(a,out/'BaseColor.png');save(a,rep/'05_seamless.png')
 tile=Image.open(out/'BaseColor.png').resize((512,512));grid=Image.new('RGB',(1536,1536))
 for x in range(3):
  for y in range(3):grid.paste(tile,(512*x,512*y))
 grid.save(rep/'06_tile_3x3.jpg',quality=93)
 l=a.mean(2);micro=l-gaussian_filter(l,3,mode='wrap');h=gaussian_filter(l,1.2,mode='wrap')-gaussian_filter(l,18,mode='wrap')
 if i==3:h=micro*.12 # stone veins are color, no deep cracks
 if i==4:h=micro*.3
 dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength[i]*12;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength[i]*12
 n=np.stack([-dx,dy,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2)[:,:,None];save(n*.5+.5,out/'Normal.png');save(rough[i]+micro*1.6,out/'Roughness.png');save(.5+h,out/'Height.png')
 if i==4:save(np.ones_like(l),out/'Metallic.png')
 log.append({'material':name,'crop':boxes[i],'roughness_mean':rough[i],'normal':'OpenGL; band-limited relief estimate, not measured','seam_method':'periodic plus smooth FFT; visual 3x3 review required'})
(R/'processing_log.json').write_text(json.dumps(log,indent=2),encoding='utf8')
