"""Independent side-view human rig, using Cairo paths and planted-foot IK."""
import math
from motion import gait,ik

def pose(t):
    period=1.15
    stride=65*period
    phase=t/period
    hip=(65*t,-103+2.2*math.cos(4*math.pi*phase))
    legs=[]
    for offset in (0,.5):
        cycle=phase+offset
        n=math.floor(cycle); p=cycle-n
        anchor=(n-offset+.30)*stride
        if p<.60:
            foot=(anchor,-5)
        else:
            u=(p-.60)/.40
            foot=(anchor+stride*u*u*(3-2*u),-5-16*math.sin(math.pi*u)**2)
        legs.append(ik(hip,foot,55,52,-1))
    x,y=hip
    shoulder=(x+5+2*math.sin(2*math.pi*phase),y-69)
    arms=[]
    for i in range(2):
        a=-.38*math.cos(2*math.pi*phase+i*math.pi)
        elbow=(shoulder[0]+32*math.sin(a),shoulder[1]+32*math.cos(a))
        forearm_angle=a+.32
        hand=(elbow[0]+29*math.sin(forearm_angle),elbow[1]+29*math.cos(forearm_angle))
        arms.append((shoulder,elbow,hand))
    return hip,shoulder,legs,arms

def color(c,rgb):c.set_source_rgb(*rgb)
def shade(c,rgb,x,y,w):
    import cairocffi as cairo
    g=cairo.LinearGradient(x-w,y,x+w,y)
    for stop,k in ((0,.65),(.38,1.13),(.72,1), (1,.72)):
        g.add_color_stop_rgb(stop,*(min(1,v*k) for v in rgb))
    c.set_source(g)


def limb(c,chain,widths,fill):
    # One closed curved outline, not disconnected rigid pieces.
    normals=[]
    for i,p in enumerate(chain):
        a=chain[max(0,i-1)];b=chain[min(len(chain)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy) or 1
        normals.append((-dy/d,dx/d))
    sides=[[(p[0]+s*n[0]*w,p[1]+s*n[1]*w) for p,n,w in zip(chain,normals,widths)] for s in (1,-1)]
    # Preserve the knee/elbow silhouette instead of smoothing across the whole limb.
    pts=sides[0]+sides[1][::-1]
    c.new_path()
    for i,p in enumerate(pts):
        q=pts[(i+1)%len(pts)];m=(p[0]+.18*(q[0]-p[0]),p[1]+.18*(q[1]-p[1]))
        if i==0:
            z=pts[-1];c.move_to(z[0]+.18*(p[0]-z[0]),z[1]+.18*(p[1]-z[1]))
        x,y=c.get_current_point()
        c.curve_to(x+2*(p[0]-x)/3,y+2*(p[1]-y)/3,m[0]+2*(p[0]-m[0])/3,m[1]+2*(p[1]-m[1])/3,*m)
    c.close_path();shade(c,fill,chain[1][0],chain[1][1],max(widths));c.fill()

def draw(c,t):
    hip,shoulder,legs,arms=pose(t);x,y=hip
    skin=(.72,.43,.27);shirt=(.20,.48,.52)
    for i in (1,0):
        if i==0:
            c.move_to(x-17,y+8);c.curve_to(x-24,y-16,x-20,y-55,x-9,y-72)
            c.curve_to(x+4,y-82,x+22,y-69,x+21,y-48)
            c.curve_to(x+17,y-25,x+21,y-6,x+16,y+8);c.close_path();shade(c,shirt,x,y-35,22);c.fill()
            c.set_line_width(1.1);c.set_source_rgba(.08,.22,.24,.55)
            for dx,dy in [(-11,-12),(3,-18),(-8,-28)]:
                c.move_to(x+dx,y+dy);c.curve_to(x+dx+6,y+dy+4,x+dx+11,y+dy+3,x+dx+15,y+dy+1);c.stroke()
            c.move_to(x-9,y-70);c.line_to(x+5,y-60);c.line_to(x+14,y-72);c.set_line_width(2);c.stroke()
            c.move_to(x+7,y-60);c.curve_to(x+8,y-45,x+10,y-19,x+10,y+3);c.set_line_width(.9);c.stroke()
            for yy in (-49,-35,-21,-7):
                c.arc(x+9,y+yy,1.2,0,math.tau);c.set_source_rgb(.78,.76,.57);c.fill()
        limb(c,legs[i],(13,9,5),(.19,.24,.32) if i==0 else (.13,.17,.23))
        fx,fy=legs[i][-1]
        c.move_to(fx-6,fy-5);c.curve_to(fx+1,fy-8,fx+18,fy-6,fx+18,fy)
        c.line_to(fx+18,fy+5);c.line_to(fx-7,fy+5);c.close_path();color(c,(.17,.11,.08));c.fill()
        limb(c,arms[i],(8,5.5,3.8),skin if i==0 else (.55,.32,.21))
        a,e,h=arms[i]
        sleeve=(a,(a[0]+.46*(e[0]-a[0]),a[1]+.46*(e[1]-a[1])))
        limb(c,sleeve,(11,9),shirt if i==0 else (.13,.32,.36))
        dx,dy=h[0]-e[0],h[1]-e[1];d=math.hypot(dx,dy)
        tip=(h[0]+dx/d*10,h[1]+dy/d*10)
        limb(c,(h,tip),(4.5,3),skin if i==0 else (.55,.32,.21))
    c.save();c.translate(x+7,y-92)
    c.move_to(-10,12);c.line_to(-8,29);c.line_to(7,29);c.line_to(8,9);c.close_path();color(c,skin);c.fill()
    c.move_to(-17,1);c.curve_to(-24,-24,-6,-34,12,-25);c.curve_to(20,-20,15,-10,23,-4)
    c.line_to(17,0);c.curve_to(20,14,7,19,-5,15);c.curve_to(-13,12,-17,8,-17,1);c.close_path();shade(c,skin,1,-5,22);c.fill()
    c.move_to(-17,5);c.curve_to(-30,-22,-9,-39,13,-28);c.curve_to(20,-25,20,-19,13,-17)
    c.curve_to(1,-24,-7,-10,-9,1);c.close_path();color(c,(.09,.065,.05));c.fill()
    c.arc(12,-9,1.7,0,math.tau);color(c,(.12,.08,.06));c.fill()
    c.set_line_width(1.2);c.move_to(8,-14);c.curve_to(11,-16,14,-15,16,-14);c.stroke()
    c.set_source_rgb(.43,.21,.16);c.move_to(12,7);c.curve_to(15,8,17,7,18,6);c.stroke()
    c.set_source_rgb(.60,.33,.20);c.arc(-8,-3,4,-1.5,1.5);c.stroke()
    c.set_source_rgba(.95,.71,.48,.45);c.set_line_width(1.3);c.move_to(4,-19);c.curve_to(10,-18,13,-15,14,-12);c.stroke()
    c.set_source_rgba(.43,.31,.22,.65);c.set_line_width(.8)
    for k in range(5):
        c.move_to(-17+k*3,-20);c.curve_to(-14+k*3,-29,-3+k*3,-30,6+k*2,-24);c.stroke()
    c.restore()

def selftest():
    for i in range(720):
        t=i/120
        hip,_,legs,arms=pose(t)
        for j,(a,b,c) in enumerate(legs):
            assert abs(math.dist(a,b)-55)<1e-5
            assert abs(math.dist(b,c)-52)<1e-5
            cycle=t/1.15+j*.5
            if cycle%1<.60:
                anchor=(math.floor(cycle)-j*.5+.30)*65*1.15
                assert math.dist(c,(anchor,-5))<1e-5
        for a,b,c in arms:
            assert abs(math.dist(a,b)-32)<1e-5
            assert abs(math.dist(b,c)-29)<1e-5
if __name__=='__main__':selftest()
