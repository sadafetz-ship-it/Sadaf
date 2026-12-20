import cv2,json,sys,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
SRC,YU,OUT=sys.argv[1:4]
D={int(k):v for k,v in json.load(open(YU)).items()}
lm=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="/tmp/claude-0/s/318028508740/scratchpad/models/face_landmarker.task"),
    running_mode=vision.RunningMode.IMAGE,num_faces=1,min_face_detection_confidence=0.3,min_face_presence_confidence=0.3))
cap=cv2.VideoCapture(SRC);cap.set(cv2.CAP_PROP_ORIENTATION_AUTO,0)
f0,f1=min(D),max(D);pos=0;out={};miss=0
while pos<f0: cap.grab();pos+=1
while pos<=f1:
    ok,img=cap.read()
    if not ok:break
    res=[]
    for r in D[pos]:
        bx,by,bw,bh=r["box"];bx+=160          # YuNet box x lacked the 160 px pillarbox offset
        cx,cy=bx+bw/2,by+bh/2;S=max(bw,bh)*2.2
        x0,y0=int(max(0,cx-S/2)),int(max(0,cy-S/2));x1,y1=int(min(1600,cx+S/2)),int(min(720,cy+S/2))
        crop=np.ascontiguousarray(cv2.resize(img[y0:y1,x0:x1],(384,int(384*(y1-y0)/(x1-x0))))[:,:,::-1])
        R=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=crop))
        if R.face_landmarks:
            p=R.face_landmarks[0][1];nx=x0+p.x*(x1-x0);ny=y0+p.y*(y1-y0)
        else:
            nx,ny=r["nose"];miss+=1
        res.append({"nose":[nx,ny],"box":[bx,by,bw,bh],"yunet":r["nose"]})
    out[pos]=res;pos+=1
json.dump(out,open(OUT,"w"));print("frames",len(out),"fallbacks",miss)
