"""Independent side-view human rig, using Cairo paths and planted-foot IK."""
import math
from motion import gait,ik

def pose(t):
    hip,legs=gait(t,speed=65,period=1.15)
    x,y=hip
    shoulder=(x+5,y-69)
    arms=[]
    for i in range(2):
        a=.40*math.sin(2*math.pi*t/1.15+i*math.pi)
        elbow=(shoulder[0]+32*math.sin(a),shoulder[1]+32*math.cos(a))
        hand=(elbow[0]+29*math.sin(a+.27),elbow[1]+29*math.cos(a+.27))
        arms.append((shoulder,elbow,hand))
    return hip,shoulder,legs,arms

def color(c,rgb):c.set_source_rgb(*rgb)

def limb(c,chain,widths,fill):
    # One closed curved outline, not disconnected rigid pieces.
    normals=[]
    for i,p in enumerate(chain):
        a=chain[max(0,i-1)];b=chain[min(len(chain)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy) or 1
        normals.append((-dy/d,dx/d))
    sides=[[(p[0]+s*n[0]*w,p[1]+s*n[1]*w) for p,n,w in zip(chain,normals,widths)] for s in (1,-1)]
    pts=sides[0]+sides[1][::-1]
    c.new_path()
    for i,p in enumerate(pts):
        q=pts[(i+1)%len(pts)];m=((p[0]+q[0])/2,(p[1]+q[1])/2)
        if i==0:
            z=pts[-1];c.move_to((z[0]+p[0])/2,(z[1]+p[1])/2)
        x,y=c.get_current_point()
        c.curve_to(x+2*(p[0]-x)/3,y+2*(p[1]-y)/3,m[0]+2*(p[0]-m[0])/3,m[1]+2*(p[1]-m[1])/3,*m)
    c.close_path();color(c,fill);c.fill()

def draw(c,t):
    hip,shoulder,legs,arms=pose(t);x,y=hip
    skin=(.72,.43,.27);shirt=(.20,.48,.52)
    for i in (1,0):
        if i==0:
            c.move_to(x-17,y+8);c.curve_to(x-24,y-16,x-20,y-55,x-9,y-72)
            c.curve_to(x+4,y-82,x+22,y-69,x+21,y-48)
            c.curve_to(x+17,y-25,x+21,y-6,x+16,y+8);c.close_path();color(c,shirt);c.fill()
        limb(c,legs[i],(13,9,5),(.19,.24,.32) if i==0 else (.13,.17,.23))
        fx,fy=legs[i][-1]
        c.move_to(fx-6,fy-5);c.curve_to(fx+1,fy-8,fx+18,fy-6,fx+18,fy)
        c.line_to(fx-7,fy);c.close_path();color(c,(.17,.11,.08));c.fill()
        limb(c,arms[i],(9,6,4),skin if i==0 else (.55,.32,.21))
    c.save();c.translate(x+7,y-92)
    c.move_to(-10,12);c.line_to(-8,29);c.line_to(7,29);c.line_to(8,9);c.close_path();color(c,skin);c.fill()
    c.move_to(-17,1);c.curve_to(-24,-24,-6,-34,12,-25);c.curve_to(20,-20,15,-10,23,-4)
    c.line_to(17,0);c.curve_to(20,14,7,19,-5,15);c.curve_to(-13,12,-17,8,-17,1);c.close_path();color(c,skin);c.fill()
    c.move_to(-17,5);c.curve_to(-30,-22,-9,-39,13,-28);c.curve_to(20,-25,20,-19,13,-17)
    c.curve_to(1,-24,-7,-10,-9,1);c.close_path();color(c,(.09,.065,.05));c.fill()
    c.arc(12,-9,1.7,0,math.tau);color(c,(.12,.08,.06));c.fill()
    c.restore()
