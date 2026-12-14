import cv2, numpy as np
D='/tmp/claude-0/s/041009523303/scratchpad/refclean/'
IG=(785,435,1030,620); IGL=(105,1250,350,1430); HB=(310,1795,775,1895)
BAR=lambda y0,y1:[(35,y0,395,y1),(905,y0,1045,y1)]
BOX={3:[HB],4:[IG],5:[HB],6:[HB],7:BAR(70,125),8:BAR(215,285),9:[IGL],12:[IG],13:[HB],14:BAR(215,285),15:[IGL],
     16:BAR(215,282),18:[IG],19:[(340,1905,800,1985)],20:[(320,1805,765,1895)]}
for k in range(1,21):
    im=cv2.imread(D+f'c{k:02d}.png')
    if k in BOX:
        L=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); med=cv2.medianBlur(L.astype(np.uint8),41).astype(np.float32)
        m=np.zeros(L.shape,np.uint8)
        for (x0,y0,x1,y1) in BOX[k]:
            dd=(L-med)[y0:y1,x0:x1]; sub=((np.abs(dd) if k in (3,6,13,19,20) else dd)>(14 if k in (3,6,13,19,20) else 7)).astype(np.uint8)*255
            m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],sub)
        m=cv2.dilate(m,np.ones((9,9) if k in (3,6,13,19,20) else (7,7),np.uint8))
        im=cv2.inpaint(im,m,11,cv2.INPAINT_TELEA)
        cv2.imwrite(D+f'm{k:02d}.png',m)
    cv2.imwrite(D+f'clean_{k:02d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,93])
