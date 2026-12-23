import cv2
import numpy as np
import math

# Normalized frontal human landmarks; override per character with measured landmarks.
DEFAULT={"head":(.5,.13),"neck":(.5,.25),"pelvis":(.5,.53),"left_shoulder":(.32,.28),"right_shoulder":(.68,.28),"left_elbow":(.24,.43),"right_elbow":(.76,.43),"left_wrist":(.22,.57),"right_wrist":(.78,.57),"left_hip":(.41,.54),"right_hip":(.59,.54),"left_knee":(.40,.73),"right_knee":(.60,.73),"left_ankle":(.40,.95),"right_ankle":(.60,.95)}
BONES=[("pelvis","neck",None),("neck","head","head")]
for side in ("left","right"):
    BONES += [( "neck",side+"_shoulder",None),(side+"_shoulder",side+"_elbow",side+"_shoulder"),(side+"_elbow",side+"_wrist",side+"_elbow"),("pelvis",side+"_hip",None),(side+"_hip",side+"_knee",side+"_hip"),(side+"_knee",side+"_ankle",side+"_knee")]

class Mesh:
    def __init__(self,rgba,landmarks=None,step=12):
        self.image=rgba
        h,w=rgba.shape[:2]
        self.points={k:np.array(v)*[w-1,h-1] for k,v in (landmarks or DEFAULT).items()}
        xs=np.unique(np.r_[np.arange(0,w,step),w-1]); ys=np.unique(np.r_[np.arange(0,h,step),h-1])
        self.vertices=np.array([(x,y) for y in ys for x in xs],np.float32)
        n=len(xs)
        self.faces=np.array([(a,b,c) for j in range(len(ys)-1) for i in range(n-1) for a,b,c in [(j*n+i,j*n+i+1,(j+1)*n+i), (j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)]])
        weights=[]
        for a,b,_ in BONES:
            u=self.points[a]; d=self.points[b]-u
            t=np.clip((self.vertices-u)@d/max(d@d,1e-8),0,1)
            dist=np.linalg.norm(self.vertices-u-t[:,None]*d,axis=1)
            weights.append(1/(dist**2+36)**2)
        self.weights=np.array(weights).T
        self.weights/=self.weights.sum(axis=1,keepdims=True)
    def deform(self,joints):
        positions={"pelvis":self.points["pelvis"]}; angles={"pelvis":0}
        result=np.zeros_like(self.vertices)
        for i,(a,b,key) in enumerate(BONES):
            angle=angles[a]+math.radians(joints.get(key,0) if key else 0)
            c,s=math.cos(angle),math.sin(angle)
            R=np.array([[c,-s],[s,c]])
            positions[b]=positions[a]+R@(self.points[b]-self.points[a])
            angles[b]=angle
            result+=((self.vertices-self.points[a])@R.T+positions[a])*self.weights[:,i,None]
        return result
    def render(self,joints,pad=100):
        dst=self.deform(joints)+pad
        h,w=self.image.shape[:2]
        out=np.zeros((h+2*pad,w+2*pad,4),np.uint8)
        for face in self.faces:
            src=self.vertices[face]; target=dst[face]
            x,y,ww,hh=cv2.boundingRect(target)
            x0,y0=max(0,x),max(0,y); x1,y1=min(out.shape[1],x+ww),min(out.shape[0],y+hh)
            if x1<=x0 or y1<=y0: continue
            local=target-[x0,y0]
            M=cv2.getAffineTransform(src.astype(np.float32),local.astype(np.float32))
            patch=cv2.warpAffine(self.image,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
            mask=np.zeros(patch.shape[:2],np.uint8)
            cv2.fillConvexPoly(mask,np.round(local).astype(np.int32),255)
            region=out[y0:y1,x0:x1]
            region[mask>0]=patch[mask>0]
        return out
