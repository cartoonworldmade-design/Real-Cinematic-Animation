"""World-space locomotion controller, independent of character artwork.
Heading zero faces screen-right; pi/2 faces camera.
"""
import math
from dataclasses import dataclass

@dataclass
class State:
    x:float=0
    z:float=0
    heading:float=0
    speed:float=0
    phase:float=0

def advance(s,dt,target_heading,target_speed,turn_rate=math.pi,acceleration=120):
    delta=(target_heading-s.heading+math.pi)%(2*math.pi)-math.pi
    heading=s.heading+max(-turn_rate*dt,min(turn_rate*dt,delta))
    speed=s.speed+max(-acceleration*dt,min(acceleration*dt,target_speed-s.speed))
    distance=(s.speed+speed)*.5*dt
    mid=(heading+s.heading)*.5
    return State(s.x+distance*math.cos(mid),s.z+distance*math.sin(mid),heading,speed,s.phase+abs(distance)/75)

def project(x,y,z,scale=1):
    return x*scale,(y+z*.32)*scale

def view_weights(heading):
    # Eight directional artwork views; continuous adjacent-view weights.
    u=(heading%(2*math.pi))/(math.pi/4)
    i=int(u);f=u-i
    return i,(i+1)%8,1-f,f

def blend_pose(a,b,u):
    u=max(0,min(1,u));u=u*u*(3-2*u)
    return {k:a.get(k,0)*(1-u)+b.get(k,0)*u for k in a.keys()|b.keys()}

def selftest():
    s=State()
    for i in range(240):s=advance(s,1/120,0,60)
    assert s.x>90 and abs(s.z)<1e-8
    for i in range(240):s=advance(s,1/120,math.pi/2,60)
    assert s.z>90 and abs(s.heading-math.pi/2)<1e-8
    for i in range(120):s=advance(s,1/120,math.pi/2,0)
    assert s.speed==0
    for i in range(720):
        a,b,x,y=view_weights(i*math.pi/180)
        assert 0<=a<8 and 0<=b<8 and abs(x+y-1)<1e-9
    assert blend_pose({'a':10},{'a':30},.5)['a']==20
    print('World travel, turn, stop, directional weights and transition checks passed')
if __name__=='__main__':selftest()
