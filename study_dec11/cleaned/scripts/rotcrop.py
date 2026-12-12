import cv2,subprocess,sys,numpy as np
src,out=sys.argv[1],sys.argv[2]
cx,cy,ang,W,H=633,809,1.76,554,1000
cap=cv2.VideoCapture(src); fps=cap.get(5)
M=cv2.getRotationMatrix2D((cx,cy),ang,1.0)
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)); BX=(80,915,420,1000)
def cropf(f):
    r=cv2.warpAffine(f,M,(f.shape[1],f.shape[0]),flags=cv2.INTER_CUBIC)
    return np.ascontiguousarray(r[cy-H//2:cy+H//2,cx-W//2:cx+W//2])
acc=None;n=0
while True:
    ok,f=cap.read()
    if not ok: break
    c=cropf(f); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)[BX[1]:BX[3],BX[0]:BX[2]]
    m=(cv2.morphologyEx(g,cv2.MORPH_TOPHAT,K)>4).astype(np.float32)
    acc=m if acc is None else acc+m; n+=1
FM=(acc/n>0.5).astype(np.uint8); print('wm px',FM.sum())
cv2.imwrite('meas/wm.png',FM*255)
cap.release(); cap=cv2.VideoCapture(src)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a?','-shortest',
 '-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',out],stdin=subprocess.PIPE)
while True:
    ok,f=cap.read()
    if not ok: break
    c=cropf(f); MM=np.zeros(c.shape[:2],np.uint8); MM[BX[1]:BX[3],BX[0]:BX[2]]=FM
    MM=cv2.dilate(MM,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
    c=cv2.inpaint(c,MM*255,7,cv2.INPAINT_TELEA)
    ff.stdin.write(c.tobytes())
ff.stdin.close(); ff.wait()
