import os, math
import numpy as np
import cv2
from PIL import Image
from mesh import Mesh
from story import pose
os.makedirs("render25d",exist_ok=True)
W,H=1280,720
bg=cv2.imread("assets25d/background.png")
fg=cv2.imread("assets25d/character.png",cv2.IMREAD_UNCHANGED)
assert bg is not None and fg is not None and fg.shape[2]==4
ys,xs=np.where(fg[:,:,3]>32)
assert len(xs)>100
fg=fg[ys.min():ys.max()+1,xs.min():xs.max()+1]
h=440; w=round(fg.shape[1]*h/fg.shape[0]); fg=cv2.resize(fg,(w,h))
mesh=Mesh(fg,step=16)
pad=120
actor={'motion':'walk','x':220,'y':215}
def composite(dst,src,x,y):
    x0=max(0,x); y0=max(0,y); x1=min(W,x+src.shape[1]); y1=min(H,y+src.shape[0])
    if x1<=x0 or y1<=y0:return
    s=src[y0-y:y1-y,x0-x:x1-x]; a=s[:,:,3:4].astype(np.float32)/255
    dst[y0:y1,x0:x1]=(s[:,:,:3]*a+dst[y0:y1,x0:x1]*(1-a)).astype(np.uint8)
for f in range(144):
    t=f/24; phase=t*2*math.pi*1.3
    p=pose(actor,t)
    sprite=mesh.render(p.joints,pad=pad)
    scene=cv2.resize(bg,(W+160,H+90),interpolation=cv2.INTER_CUBIC)
    cx=int(25+t*12); cy=35
    scene=scene[cy:cy+H,cx:cx+W].copy()
    x=int(p.x); y=int(p.y)
    shadow=np.zeros((H,W),np.uint8)
    cv2.ellipse(shadow,(x+w//2,y+h-5),(max(20,w//3),12),0,0,360,110,-1)
    shadow=cv2.GaussianBlur(shadow,(0,0),9).astype(np.float32)/255
    scene=(scene*(1-shadow[:,:,None]*.45)).astype(np.uint8)
    composite(scene,sprite,x-pad,y-pad)
    cv2.imwrite(f"render25d/frame_{f:04d}.png",scene)
