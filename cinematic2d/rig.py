"""Resolution-independent skeletal motion for illustrated cutout characters."""
import math
def ik(root,target,a,b,bend=1):
    dx,dy=target[0]-root[0],target[1]-root[1]
    distance=math.hypot(dx,dy)
    d=max(abs(a-b)+1e-6,min(a+b-1e-6,distance))
    angle=math.atan2(dy,dx)
    offset=math.acos(max(-1,min(1,(a*a+d*d-b*b)/(2*a*d))))
    joint=(root[0]+a*math.cos(angle+bend*offset),root[1]+a*math.sin(angle+bend*offset))
    end=(root[0]+d*math.cos(angle),root[1]+d*math.sin(angle))
    return root,joint,end
def walk(t, speed=70, period=1.2, thigh=48, shin=48):
    """World-space foot contacts remain stationary during stance."""
    x=t*speed
    hip=(x, -(thigh+shin)*.85+2*math.cos(4*math.pi*t/period))
    legs=[]
    for offset in (0,.5):
        u=t/period+offset
        cycle=math.floor(u); p=u-cycle
        anchor=(cycle-offset)*period*speed+period*speed*.3
        if p<.6:
            foot=(anchor,0)
        else:
            q=(p-.6)/.4
            smooth=q*q*(3-2*q)
            foot=(anchor+period*speed*smooth,-22*math.sin(math.pi*q))
        legs.append(ik(hip,foot,thigh,shin,-1))
    arms=[]
    for offset in (0,.5):
        swing=.5*math.sin(2*math.pi*(t/period+offset))
        shoulder=(x,hip[1]-60)
        elbow=(x+30*math.sin(swing),shoulder[1]+30*math.cos(swing))
        hand=(elbow[0]+28*math.sin(swing+.25),elbow[1]+28*math.cos(swing+.25))
        arms.append((shoulder,elbow,hand))
    return dict(hip=hip,legs=legs,arms=arms)
if __name__=='__main__':
    for i in range(240):
        pose=walk(i/24)
        for chain in pose['legs']:
            for a,b in zip(chain,chain[1:]):
                assert abs(math.dist(a,b)-48)<1e-5
    print('240 poses: fixed bone lengths verified')
