#!/usr/bin/env python3
"""screen_track.py - find a glowing screen (TV/monitor/phone) in every frame and save its 4 corners.
  python3 tools/screen_track.py clip.mp4 [step]   ->  clip.mp4.quad.json  (tl,tr,br,bl per frame, px)
Then clean/smooth (see tools/tv_open_preview.py notes) and feed the AE corner-pin builder."""
import cv2, numpy as np, sys, json
def quad(frame):
    g=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    _,t=cv2.threshold(g,215,255,cv2.THRESH_BINARY)
    t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    cs,_=cv2.findContours(t,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    c=max(cs,key=cv2.contourArea)
    peri=cv2.arcLength(c,True); ap=cv2.approxPolyDP(c,0.02*peri,True)
    hull=cv2.convexHull(c).reshape(-1,2)
    # corners: extreme points by sums/diffs (robust for rounded CRT)
    s=hull.sum(1); d=np.diff(hull,axis=1).ravel()
    tl=hull[np.argmin(s)]; br=hull[np.argmax(s)]; tr=hull[np.argmin(d)]; bl=hull[np.argmax(d)]
    return [tl.tolist(),tr.tolist(),br.tolist(),bl.tolist()], cv2.contourArea(c)
src=sys.argv[1]; step=int(sys.argv[2]) if len(sys.argv)>2 else 1
cap=cv2.VideoCapture(src); fps=cap.get(cv2.CAP_PROP_FPS); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
out=[]; i=0
while True:
    ok,f=cap.read()
    if not ok: break
    if i%step==0:
        q,a=quad(f); out.append({'f':i,'t':round(i/fps,3),'q':q,'area':a})
    i+=1
json.dump({'fps':fps,'frames':n,'w':int(cap.get(3)),'h':int(cap.get(4)),'track':out},open(sys.argv[1]+'.quad.json','w'))
print(src,'fps',fps,'frames',n); print('first',out[0]); print('last',out[-1])
