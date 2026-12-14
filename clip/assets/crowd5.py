import numpy as np, cv2
from PIL import Image
im=np.asarray(Image.open('/home/user/Sadaf/clip/assets/ai_images/s05_success.png').convert('RGB').resize((1080,1920)))
L=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype(np.float32)
man=np.asarray(Image.open('mattes/s05_success.png').convert('L').resize((1080,1920)),np.float32)/255
dark=(cv2.GaussianBlur(L,(0,0),3)<110).astype(np.uint8)
dark[:820]=0
dark=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
# fill below the first dark pixel in each column (smoothed top line)
top=np.full(1080,1920.)
for x in range(1080):
    ys=np.where(dark[:,x])[0]
    if len(ys): top[x]=ys[0]
H=np.arange(1920)[:,None]
m=(H>=top[None,:]).astype(np.float32)
# keep head bumps from dark mask too (union), remove man box
m=np.maximum(m,dark)
m=cv2.GaussianBlur(m,(0,0),1.5)
mm=cv2.dilate((man>0.3).astype(np.uint8),np.ones((15,15),np.uint8)).astype(np.float32)
mm[975:]=0; mm[:900,330:750]=1
m=m*(1-cv2.GaussianBlur(mm,(0,0),2))
d2=(cv2.GaussianBlur(L,(0,0),2)<95).astype(np.uint8)
d2=cv2.morphologyEx(d2,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
d2=cv2.morphologyEx(d2,cv2.MORPH_CLOSE,np.ones((21,21),np.uint8)).astype(np.float32)
reg=np.zeros_like(m); reg[975:,330:750]=1
m=np.where(reg>0, np.maximum(d2, (H>=1180).astype(np.float32)), m)
m=cv2.GaussianBlur(m,(0,0),1.2)
np.save('crowd5.npy',m)
Image.fromarray((m*255).astype(np.uint8)).resize((270,480)).save('c5.png')
print(top.min(),top.max())
