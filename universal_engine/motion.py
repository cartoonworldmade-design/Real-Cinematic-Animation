"""Independent animation core: planted feet and two-bone IK in world coordinates."""
import math

def ik(root, target, upper, lower, bend=1):
    dx,dy=target[0]-root[0],target[1]-root[1]
    d=max(1e-6,min(math.hypot(dx,dy),upper+lower-1e-6))
    d=max(d,abs(upper-lower)+1e-6)
    a=math.atan2(dy,dx)
    q=math.acos(max(-1,min(1,(upper*upper+d*d-lower*lower)/(2*upper*d))))
    knee=(root[0]+upper*math.cos(a+bend*q),root[1]+upper*math.sin(a+bend*q))
    end=(root[0]+d*math.cos(a),root[1]+d*math.sin(a))
    return root,knee,end

def gait(t, speed=90, period=1.1, ground=0, upper=55, lower=55):
    stride=speed*period
    hip=(speed*t,ground-95+2*math.cos(4*math.pi*t/period))
    legs=[]
    for offset in (0,.5):
        cycle=t/period+offset
        n=math.floor(cycle); p=cycle-n
        anchor=(n-offset+.30)*stride
        if p<.60:
            foot=(anchor,ground)
        else:
            u=(p-.60)/.40
            foot=(anchor+stride*u*u*(3-2*u),ground-22*math.sin(math.pi*u)**2)
        legs.append(ik(hip,foot,upper,lower,-1))
    return hip,legs

def selftest():
    for i in range(240):
        hip,legs=gait(i/120)
        for a,b,c in legs:
            assert abs(math.dist(a,b)-55)<1e-5
            assert abs(math.dist(b,c)-55)<1e-5
    for i in range(30):
        _,legs=gait(i/120)
        assert math.dist(legs[0][-1],gait(0)[1][0][-1])<1e-5
    print("IK bone lengths and stance contacts passed")

if __name__=="__main__":
    selftest()
