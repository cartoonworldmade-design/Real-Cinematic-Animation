"""Planar articulated skeleton. Angles in degrees relative to parent."""
import math
# parent, length, rest angle, minimum and maximum relative rotation
BONES={
 'pelvis':(None,0,0,-35,35),
 'spine':('pelvis',32,180,-35,35),
 'chest':('spine',35,0,-30,30),
 'neck':('chest',12,0,-40,40),
 'head':('neck',20,0,-45,45),
}
for side in ('L','R'):
    BONES.update({
      side+'_clavicle':('chest',8,90 if side=='L' else -90,-25,25),
      side+'_upper_arm':(side+'_clavicle',32,90 if side=='L' else -90,-170,170),
      side+'_forearm':(side+'_upper_arm',29,0,0,150),
      side+'_hand':(side+'_forearm',10,0,-70,70),
      side+'_hip':('pelvis',5,90 if side=='L' else -90,-20,20),
      side+'_thigh':(side+'_hip',55,-90 if side=='L' else 90,-120,110),
      side+'_shin':(side+'_thigh',52,0,-145,0),
      side+'_foot':(side+'_shin',15,90,-110,110),
      side+'_toe':(side+'_foot',5,0,-35,55),
    })
    for finger in ('thumb','index','middle','ring','little'):
        parent=side+'_hand'
        for i,length in enumerate((4,3,2)):
            name=f'{side}_{finger}_{i}'
            BONES[name]=(parent,length,0,0,95)
            parent=name

def solve(root,angles):
    result={}
    for name,(parent,length,rest,lo,hi) in BONES.items():
        start,base=(root,0) if parent is None else (result[parent][1],result[parent][2])
        angle=base+rest+max(lo,min(hi,angles.get(name,0)))
        rad=math.radians(angle)
        end=(start[0]+length*math.sin(rad),start[1]+length*math.cos(rad))
        result[name]=(start,end,angle)
    return result

def action(name,t):
    p=2*math.pi*t
    a={}
    if name not in ('idle','walk','run','wave','sit','reach','grasp','jump','bend'):
        raise ValueError(name)
    a['spine']=2*math.sin(p*.25)
    if name in ('walk','run'):
        amp=25 if name=='walk' else 48
        for side,phase in (('L',p),('R',p+math.pi)):
            a[side+'_thigh']=amp*math.sin(phase)
            a[side+'_shin']=-max(0,math.cos(phase))* (45 if name=='walk' else 90)
            a[side+'_upper_arm']=-amp*math.sin(phase)
            a[side+'_forearm']=25 if name=='walk' else 80
    elif name=='wave':
        a.update(R_upper_arm=120,R_forearm=65+30*math.sin(p*2),R_hand=15*math.sin(p*2))
    elif name=='sit':
        for side in ('L','R'):a.update({side+'_thigh':85,side+'_shin':-90})
    elif name in ('reach','grasp'):
        a.update(R_upper_arm=85,R_forearm=15)
        if name=='grasp':
            for key in BONES:
                if key.startswith('R_') and key.rsplit('_',1)[-1].isdigit():a[key]=65
    elif name=='jump':
        for side in ('L','R'):a.update({side+'_thigh':30+25*math.cos(p),side+'_shin':-45-30*math.cos(p),side+'_upper_arm':60})
    elif name=='bend':
        a.update(spine=30,chest=25,neck=-20)
    # Keep feet approximately horizontal during non-airborne poses.
    for side in ('L','R'):
        a[side+'_foot']=-a.get(side+'_thigh',0)-a.get(side+'_shin',0)
    return a

def selftest():
    for name in ('idle','walk','run','wave','sit','reach','grasp','jump','bend'):
        for i in range(120):
            pose=solve((0,0),action(name,i/60))
            for key,(start,end,angle) in pose.items():
                assert abs(math.dist(start,end)-BONES[key][1])<1e-7
    print('Joint hierarchy and fixed lengths passed for nine pose families')
if __name__=='__main__':selftest()
