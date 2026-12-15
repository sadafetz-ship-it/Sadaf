# key.py variant: keys pure green only inside a rectangle; despill only there
import sys, numpy as np
from PIL import Image, ImageFilter
src,dst,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); x0,y0,x1,y1=map(int,sys.argv[5:9])
im=Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)
a=np.asarray(im).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
k=g-np.maximum(r,b); inside=np.zeros(k.shape,bool); inside[y0:y1,x0:x1]=True
alpha=np.where(inside,1-np.clip((k-40)/60,0,1),1.0)
a[...,1]=np.where(inside&(k>0),np.maximum(r,b),g)
al=Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
out=Image.fromarray(a.clip(0,255).astype(np.uint8)); out.putalpha(al); out.save(dst)
ys,xs=np.where(alpha<0.5); print('hole',xs.min(),ys.min(),xs.max(),ys.max())
