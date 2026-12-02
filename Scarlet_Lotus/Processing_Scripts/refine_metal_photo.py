from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,gaussian_filter1d
R=Path('/workspace/Scarlet_Lotus');P=R/'Report_Materials/05_gold_metal_IMG_5816';T=R/'Textures/05_gold_metal_IMG_5816'
a=np.asarray(Image.open(P/'02_crop.png').convert('RGB').resize((2048,2048),Image.Resampling.LANCZOS),dtype=np.float32)/255
l=a.mean(2);log=np.log(l+.005)
# The handle's cylindrical curvature creates a strong vertical illumination band.
# Estimate that persistent column bias robustly across rows, preserving local brushed marks.
column=gaussian_filter1d(np.median(log,axis=0),4)
res=log-column[None,:];row=gaussian_filter1d(np.median(res,axis=1),120)
res=res-row[:,None];illum=gaussian_filter(res,90)
detail=np.clip(np.exp(res-illum),.60,1.5)
a=detail[:,:,None]*np.array([.66,.38,.10])[None,None,:]
def save(a,p):Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(p)
save(a,P/'03_light_color_refined.png');save(np.roll(a,(1024,1024),(0,1)),P/'04_offset_seam_refined.png')
def periodic(s):
 h,w=s.shape;v=np.zeros_like(s);v[0]=s[-1]-s[0];v[-1]=-v[0];v[:,0]+=s[:,-1]-s[:,0];v[:,-1]-=s[:,-1]-s[:,0];yy,xx=np.meshgrid(np.arange(h),np.arange(w),indexing='ij');den=2*np.cos(2*np.pi*xx/w)+2*np.cos(2*np.pi*yy/h)-4;den[0,0]=1;f=np.fft.fft2(v)/den;f[0,0]=0;return s-np.fft.ifft2(f).real
# Smooth source-only overlapping patches: zero weight at original photograph boundaries.
h,w=a.shape[:2];wx=np.sin(np.pi*np.arange(w)/w)**2;wy=np.sin(np.pi*np.arange(h)/h)**2;wx=wx[None,:,None];wy=wy[:,None,None]
a=a*wx*wy+np.roll(a,w//2,axis=1)*(1-wx)*wy+np.roll(a,h//2,axis=0)*wx*(1-wy)+np.roll(a,(h//2,w//2),(0,1))*(1-wx)*(1-wy)
save(a,P/'05_seamless_refined.png')
im=Image.open(P/'05_seamless_refined.png').resize((512,512));g=Image.new('RGB',(1536,1536))
for x in range(3):
 for y in range(3):g.paste(im,(x*512,y*512))
g.save(P/'06_tile_3x3_refined.jpg',quality=95)
