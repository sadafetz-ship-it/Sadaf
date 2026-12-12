import cv2, numpy as np, json, sys
src, out_json = sys.argv[1], sys.argv[2]
cuts = [0,12.5333,14.0333,26.0667,27.5667,33.0333,34.0333,35.0333,36.5333,42.0333,61.0667,72.0667,73.5,91.0333,92.5333,94.0333,94.5,999]
cap = cv2.VideoCapture(src); fps = cap.get(5); N = int(cap.get(7)); W = int(cap.get(3)); H = int(cap.get(4))
fr = cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
pr = cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
STEP=3; det = {}
shot_of = lambda t: max(i for i,c in enumerate(cuts) if c<=t)
# shot 10 (61.07-72.07) is the wide two-shot: follow the guest (right-hand person)
for i in range(N):
    ok, f = cap.read()
    if not ok: break
    if i % STEP: continue
    g = cv2.equalizeHist(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
    faces = list(fr.detectMultiScale(g,1.1,6,minSize=(36,36)))
    faces += list(pr.detectMultiScale(g,1.1,6,minSize=(36,36)))
    fl = cv2.flip(g,1); faces += [(W-x-w,y,w,h) for x,y,w,h in pr.detectMultiScale(fl,1.1,6,minSize=(36,36))]
    faces = [f_ for f_ in faces if f_[1] < H*0.6]  # faces are in the upper part of frame
    if not faces: continue
    t = i/fps; s = shot_of(t)
    if s == 10: x,y,w,h = max(faces, key=lambda b: b[0])      # guest on the right in wide
    else: x,y,w,h = max(faces, key=lambda b: b[2])             # largest face
    det[i] = x+w/2
json.dump({'fps':fps,'N':N,'W':W,'H':H,'det':det,'cuts':cuts}, open(out_json,'w'))
print(len(det), 'detections of', N//STEP)
