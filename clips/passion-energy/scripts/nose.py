import cv2,json,sys,numpy as np
SRC=sys.argv[1];t0,t1=float(sys.argv[2]),float(sys.argv[3])
cap=cv2.VideoCapture(SRC);cap.set(cv2.CAP_PROP_ORIENTATION_AUTO,0)
cap.set(cv2.CAP_PROP_POS_FRAMES,round(t0*30)-1)
det=cv2.FaceDetectorYN.create("/tmp/claude-0/s/318028508740/scratchpad/models/yunet.onnx","",(640,360),0.6,0.3,50)
out={}
fi=round(t0*30)-1
while fi<=round(t1*30)+1:
    ok,f=cap.read()
    if not ok:break
    if f.shape[1]!=1600: f=cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE) if f.shape[0]==1600 else f
    g=cv2.resize(f[:,160:1440],(640,360))
    _,faces=det.detect(g)
    L=[]
    if faces is not None:
        for r in faces:
            L.append({"nose":[float(r[8]*2+160),float(r[9]*2)],"box":[float(v*2) for v in r[:4]],"score":float(r[14])})
    out[fi]=L;fi+=1
json.dump(out,open(sys.argv[4],"w"))
print(len(out),"frames; sample:",{k:out[k] for k in list(out)[::150]})
