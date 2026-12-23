"""Reusable drawing primitives for the supplied Pillow character design."""
import math
from PIL import Image, ImageDraw

def bezier(p0,p1,p2,p3,steps=30,scale=2):
    return [tuple(round(scale*((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)) for a,b,c,d in zip(p0,p1,p2,p3)) for t in (i/steps for i in range(steps+1))]

def rot(pt,piv,deg):
    r=math.radians(deg)
    x,y=pt[0]-piv[0],pt[1]-piv[1]
    return piv[0]+x*math.cos(r)-y*math.sin(r),piv[1]+x*math.sin(r)+y*math.cos(r)

def finger(draw,p1,p2,r1,r2,fill,out,width,scale=2):
    S=lambda v:round(v*scale)
    p=math.atan2(p2[1]-p1[1],p2[0]-p1[0])+math.pi/2
    x,y=math.cos(p),math.sin(p)
    pts=[(S(a+sign*x*r),S(b+sign*y*r)) for (a,b),r,sign in [(p1,r1,1),(p2,r2,1),(p2,r2,-1),(p1,r1,-1)]]
    for (a,b),r in [(p1,r1),(p2,r2)]:
        draw.ellipse((S(a-r),S(b-r),S(a+r),S(b+r)),fill=fill,outline=out,width=width)
    draw.polygon(pts,fill=fill)
    draw.line(pts[:2],fill=out,width=width)
    draw.line(pts[2:],fill=out,width=width)

def selftest():
    assert bezier((0,0),(1,0),(2,0),(3,0))[0]==(0,0)
    assert bezier((0,0),(1,0),(2,0),(3,0))[-1]==(6,0)
    assert abs(math.dist(rot((4,5),(1,2),30),(1,2))-math.sqrt(18))<1e-9

if __name__=="__main__":
    selftest()
