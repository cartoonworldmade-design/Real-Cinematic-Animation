"""Artwork-independent triangular mesh skinning. Coordinates are in pixels."""
import numpy as np

def bind(vertices, bones, power=3):
    v=np.asarray(vertices,dtype=float)
    distances=[]
    for a,b in bones:
        a,b=np.asarray(a),np.asarray(b)
        d=b-a
        t=np.clip((v-a)@d/max(d@d,1e-9),0,1)
        distances.append(np.linalg.norm(v-a-t[:,None]*d,axis=1))
    w=(np.stack(distances,axis=1)+3)**(-power)
    return w/w.sum(axis=1,keepdims=True)

def deform(vertices, rest, posed, weights):
    v=np.asarray(vertices,dtype=float)
    out=np.zeros_like(v)
    for j,((a,b),(c,d)) in enumerate(zip(rest,posed)):
        a,b,c,d=map(lambda x:np.asarray(x,dtype=float),(a,b,c,d))
        u=b-a; z=d-c
        angle=np.arctan2(z[1],z[0])-np.arctan2(u[1],u[0])
        co,si=np.cos(angle),np.sin(angle)
        R=np.array([[co,-si],[si,co]])
        out+=weights[:,j,None]*((v-a)@R.T+c)
    return out

def selftest():
    v=np.array([[0,0],[5,1],[10,0],[15,2],[20,0]])
    bones=[((0,0),(10,0)),((10,0),(20,0))]
    w=bind(v,bones)
    assert np.allclose(w.sum(axis=1),1)
    assert np.allclose(deform(v,bones,bones,w),v)
    moved=[((3,4),(13,4)),((13,4),(23,4))]
    assert np.allclose(deform(v,bones,moved,w),v+[3,4])
    print("Skin weights, rest pose and translation passed")

if __name__=='__main__':selftest()
