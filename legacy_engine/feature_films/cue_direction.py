"""Cue-bound blocking for these two feature films. Coordinates are logical 1280x720."""
import math
import world_tumbling_hare as h
from jungle_animals import hop_travel
# (cue index, actor, destination x, destination y, motion).
# The first narration establishes arrivals; the last narration performs departures.
JUNGLE={
 0:[(0,'son',330,625,'hop'),(6,'wife',1430,105,'fly'),(6,'son',665,625,'hop')],
 1:[(0,'son',350,625,'hop'),(0,'andare',835,625,'walk'),(6,'son',610,625,'hop'),(6,'andare',1080,615,'walk')],
 2:[(0,'wife',1000,260,'fly'),(6,'king',515,620,'walk'),(6,'farmer',165,625,'walk'),(6,'wife',1430,115,'fly')],
 3:[(0,'son',600,625,'hop'),(0,'andare',940,610,'walk'),(6,'villager',145,610,'slither'),(6,'son',815,625,'hop'),(6,'andare',1130,610,'walk')],
 4:[(0,'mother',790,625,'walk'),(2,'wife',495,285,'fly'),(6,'wife',-150,125,'fly')],
 5:[(0,'wife',920,280,'fly'),(6,'king',575,620,'walk'),(6,'andare',875,615,'walk'),(6,'wife',1430,120,'fly')],
 6:[(0,'son',420,625,'hop'),(0,'farmer',1040,620,'walk'),(6,'mother',875,625,'walk'),(6,'son',650,625,'hop'),(6,'farmer',1170,620,'walk')],
 7:[(0,'farmer',300,625,'walk'),(0,'mother',680,625,'walk'),(0,'son',1000,625,'hop'),(6,'farmer',120,625,'walk'),(6,'mother',430,625,'walk'),(6,'son',770,625,'hop')],
 8:[(0,'son',350,625,'hop'),(0,'mother',720,625,'walk'),(0,'wife',1000,275,'fly')]
}
JUNGLE_START={
 0:{'son':(120,625),'wife':(900,310)},
 1:{'son':(120,625),'andare':(1110,625)},
 2:{'wife':(1200,170)},
 3:{'son':(440,625),'andare':(760,625)},
 4:{'mother':(610,625),'wife':(150,180)},
 5:{'wife':(1170,160)},
 6:{'son':(150,625),'farmer':(1170,625)},
 7:{'farmer':(490,625),'mother':(860,625),'son':(1140,625)},
 8:{'son':(145,625),'mother':(960,625),'wife':(1190,155)}
}
# Human arrivals/exits follow the stated narration instead of walking only at scene start.
HUMAN={
 0:{'andare':((370,625),[(0,(540,625)),(6,(180,625))])},
 1:{'andare':((1190,625),[(0,(970,625))])},
 2:{'andare':((120,625),[(0,(520,625))]),'farmer':((320,625),[(0,(720,625))])},
 3:{'andare':((640,690),[(0,(640,555)),(4,(640,460)),(6,(640,405))])},
 4:{'andare':((120,625),[(0,(470,625))]),'farmer':((110,580),[(0,(235,625))])},
 5:{'andare':((470,625),[(0,(540,625))])},
 6:{'andare':((140,625),[(0,(600,625)),(6,(340,625))]),'villager':((950,625),[(6,(680,625))])},
 7:{'andare':((630,625),[]),'farmer':((110,625),[(0,(325,625))]),'villager':((1170,625),[(0,(960,625))])},
 8:{'andare':((130,625),[(0,(530,625))])}
}
def window(q):
 start=q['start']+.10;end=q['end']-.14
 assert end-start>.5,(q['text'],'movement cue too short')
 return start,end
def animal_pose(i,actor,t,qs):
 role,kind,x,y,z=actor
 x,y=JUNGLE_START.get(i,{}).get(role,(x,y));speed=0;phase=None;moving=False;last_face=None
 for j,n,tx,ty,action in JUNGLE[i]:
  if n!=role:continue
  start,end=window(qs[j])
  # Motions use a realistic speed rather than consuming the entire spoken sentence.
  dist=math.dist((x,y),(tx,ty));pace={'hop':125,'walk':83,'run':155,'fly':170,'slither':64}[action]
  end=end if action=='fly' and (tx<0 or tx>1280) else min(end,start+max(1.15,dist/pace+.30))
  if t<start:break
  if t>=end:
   if tx!=x:last_face='right' if tx>x else 'left'
   x,y=tx,ty;continue
  face='right' if tx>x else 'left'
  if action=='hop':
   xx,speed,phase=hop_travel(t,start,end,x,tx)
   # Keep the airborne silhouette energetic even between short hops.
   speed=max(speed,65)
  else:xx,speed=h.travel(t,start,end,x,tx)
  yy,_=h.travel(t,start,end,y,ty)
  if action=='fly':
   # Wing flaps follow flight state, not the slowly varying screen-space speed.
   u=(t-start)/(end-start)
   depart=tx<0 or tx>1280
   speed=75*min(1,u*9 if 0<=x<=1280 else 1,1 if depart else (1-u)*7);yy-=42*math.sin(math.pi*u)
  elif action=='hop':
   # Preserve hop phase at low travel speeds as well.
   speed=max(speed,35*math.sin(math.pi*phase)**2)
  return xx,yy,speed,phase,face,True
 return x,y,0,None,last_face,False
def human_plan(original,sc,n,origin,actions,face,dest,cues):
 i=sc.get('_feature_scene')
 if i is None or n not in HUMAN.get(i,{}):return original(sc,n,origin,actions,face,dest,cues)
 start,events=HUMAN[i][n]
 if not events or not cues:return start,[],face
 route=[];prev=start;initial=None
 for j,point in events:
  if j>=len(cues):continue
  lo,hi=window(cues[j])
  # Travel at a normal pace; do not stretch a short walk across the whole narration.
  distance=math.dist(prev,point)
  hi=min(hi,lo+max(1.05,distance/(72 if abs(point[0]-prev[0])>abs(point[1]-prev[1]) else 48))+.24)
  direction='right' if point[0]>prev[0] else 'left' if point[0]<prev[0] else 'front' if point[1]>prev[1] else 'back'
  if initial is None:initial=direction
  if route:route.append((lo,lo+.23,'turn',direction));lo+=.23
  route.append((lo,hi-.22,'walk',point))
  # On the paddy path, both walk right in a single group then turn to converse.
  if point[1]==625:route.append((hi-.22,hi,'turn',('right' if n=='andare' else 'left') if i==2 else face))
  elif i==3 and j!=6:route.append((hi-.22,hi,'turn','front'))
  prev=point
 return start,route,initial or face
def verify_jungle(scenes,local):
 count=0
 for i,sc in enumerate(scenes):
  actors={a[0]:a for a in sc['actors']}
  for j,role,tx,ty,action in JUNGLE[i]:
   lo,hi=window(local[i][j])
   p0=animal_pose(i,actors[role],lo,local[i]);samples=[animal_pose(i,actors[role],lo+(hi-lo)*k/37,local[i]) for k in range(1,37)];p2=animal_pose(i,actors[role],hi+.01,local[i])
   assert math.dist(p0[:2],p2[:2])>25,(i,role,action,'not moving')
   assert any(p[5] and p[2]>0 for p in samples),(i,role,action,'no motion')
   assert max(math.dist(p0[:2],p[:2]) for p in samples)>20,(i,role,'no intermediate displacement')
   assert math.dist(p2[:2],(tx,ty))<2,(i,role,'wrong destination')
   for sample in samples:
    if sample[5] and abs(tx-p0[0])>5:assert sample[4]==('right' if tx>p0[0] else 'left'),(i,role,'wrong facing')
   count+=1
 return count
