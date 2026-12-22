# Adds the gradient and glow to the Blender render (needs numpy and Pillow).
# python3 scripts/hero-grade.py raw.png hero.png, then save it as the .avif and .webp files in site/img
import sys,numpy as np
from PIL import Image,ImageFilter
i=Image.open(sys.argv[1]).convert('RGB');W,H=i.size
a=np.asarray(i)/255.;bl=lambda r:np.asarray(i.filter(ImageFilter.GaussianBlur(r*W/1300)))/255.
y,x=np.mgrid[0:H,0:W];x=x/W;y=y/H
stops=[0,.45,1];ramp=np.array([[2,50,48],[3,32,58],[3,24,76]])/255  # left to right
t=np.clip(x+(y-.5)*.25,0,1)
b=np.stack([np.interp(t,stops,ramp[:,k]) for k in range(3)],-1)*(0.152+0.340*y[...,None])
# quieter behind the text
calm=1-0.86*np.exp(-(((x-.5)/.29)**4+((y-.38)/.27)**4))[...,None]
l=(a+.28*bl(5)+.42*bl(30))*calm
o=1-(1-b)*(1-np.clip(l,0,1)**1.35*.84)
o+=np.random.default_rng(1).normal(0,.004,o.shape)
Image.fromarray((np.clip(o,0,1)*255).astype('uint8')).save(sys.argv[2])
