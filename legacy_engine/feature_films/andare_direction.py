"""Andare scene details and single-speaker dialogue camera, using original vector rigs."""
import math,random,cairo
import daily_comedy as daily
import village_vector
import episode_living_world
import heritage_routes
import ambient_people
from animate import shape,ell,line,gradient
import voice_studio_v4 as voice
# Distinct base voice models for narrator and farmer. V4 remains offline.
voice.ROLES.update({
 'narrator':('si_LK-dilu-medium.onnx',-2,.96,'calm'),
 'farmer':('si_LK-ashoka-medium.onnx',-4,.99,'firm'),
 'andare':('si_LK-ashoka-medium.onnx',2,1.12,'comedy'),
 'wife':('si_LK-dilu-medium.onnx',2,1.04,'neutral'),
 'villager':('si_LK-ashoka-medium.onnx',0,1.03,'neutral'),
 'king':('si_LK-ashoka-medium.onnx',-2,.88,'royal')
})
_original_land=village_vector.render
_original_extras=episode_living_world.poses
def field(c,t):
 # Preserve distant village, then lay out the actual irrigated paddy in perspective.
 gradient(c,0,365,0,605,[(0,'#9aa56a'),(1,'#80784d')])
 c.rectangle(0,365,1280,240);c.fill()
 rng=random.Random(937)
 for row in range(5):
  y=377+row*47;dy=30+row*3
  shape(c,[('M',0,y),('L',1280,y-6),('L',1280,y+dy),('L',0,y+dy+5),('Z',)],['#9eaa62','#89985a','#a2a461','#8d8f55','#9a9862'][row])
  # Raised earthen bunds, not a generic grass field.
  shape(c,[('M',0,y+dy),('L',1280,y+dy-1),('L',1280,y+dy+8),('L',0,y+dy+12),('Z',)],'#ad9163','#786d45',1)
  for j in range(42):
   x=(j*33+row*13)%1280;yy=y+12+rng.uniform(-3,8)
   if 400-row*46<x<490-row*46:continue
   for k in range(4):
    dx=(k-1.5)*5;h=rng.uniform(8,18)+row*2
    shape(c,[('M',x,yy),('Q',x+dx*.6,yy-h*.7,x+dx+2*math.sin(t*1.4+j+k),yy-h*.75)],None,rng.choice(['#747c38','#9b963c','#b5a051','#66783b']),1.4)
 # A receding narrow irrigation channel runs between bunds, with exposed mud.
 channel=[('M',614,365),('C',565,410,520,464,426,518),('C',365,553,337,571,270,597),('L',420,597),('C',460,568,474,553,518,520),('C',574,473,600,420,630,365),('Z',)]
 shape(c,channel,'#826b4c','#5e543e',2)
 water=[('M',620,367),('C',574,416,538,467,449,522),('C',410,551,385,571,341,595),('L',373,595),('C',416,567,444,550,479,521),('C',555,467,583,418,625,367),('Z',)]
 shape(c,water,'#789c91','#698679',1)
 for j in range(13):
  u=(j/13+t*.13)%1;y=369+225*u;x=623-260*u**1.25
  ell(c,x,y,2+u*7,.6+u*.5,'#c5d6b4')
 # Small dry cracks, visible near the path.
 for j in range(24):
  x=rng.uniform(30,1250);y=rng.uniform(550,582)
  if 270<x<450:continue
  line(c,[(x-8,y-2),(x,y),(x+7,y-4)],'#82704b',.8)
 # Continuous dry footpath: both characters stay on it.
 shape(c,[('M',0,598),('C',340,590,850,593,1280,586),('L',1280,720),('L',0,720),('Z',)],'#c1a372')
 for j in range(120):
  ell(c,rng.uniform(0,1280),rng.uniform(602,719),rng.uniform(1,3),.9,'#ac8d62')
def landscape(c,kind,variant,period,t,weather):
 _original_land(c,kind,variant,period,t,weather)
 if kind=='field':field(c,t)
def well_people(sc,t):
 out=_original_extras(sc,t)
 if sc.get('env')!='well':return out
 # Separate background lanes, well away from foreground speaking cast.
 for j,(design,x0,x1,y) in enumerate([('village_woman',-100,330,557),('elder_man',1320,970,568),('young_woman',-110,235,574),('boy',1400,1120,550)]):
  start=2+j*3;end=start+abs(x1-x0)/58
  if t<start or t>end+5:continue
  _,_,_,_,_,_,width,height=ambient_people.DESIGNS[design]
  z=.60*height;face='right' if x1>x0 else 'left'
  p=heritage_routes.at(t,(x0,y),[(start,end,'walk',(x1,y))],face,scale_fn=lambda yy:z,width=width)
  p.update(scale=z,body_width=width,npc_kind='passerby',npc_design=design,npc_seed=j,design_role='ambient',mouth=0,happy=0,face_time=t+j*.4)
  p['head_view']=p['view'];out['well_visitor_'+str(j)]=p
 return out
# Cue-local physical comedy beats. The spoken phrase determines the gesture window;
# this is phrase-proportional timing, not phoneme-level alignment.
from stage import reach
from motion import ease
_original_people=daily.people
BEATS={
 'cue-0-2':('sky','අහස දිහා',.35),
 'cue-1-3':('stop','දෙන්නාම නවතින්න',.34),
 'cue-2-2':('sky','හිරුත්',.40),
 'cue-3-3':('belly','මට බඩක් තියෙනවානේ',.99),
 'cue-3-5':('belly','මගේ බඩට බත්',.40),
 'cue-4-2':('sniff','කෑම සුවඳ',.38),
 'cue-5-1':('chicken','කුකුළන් රෑනක්',.98),
 'cue-5-5':('belly','මගේ බත් වාරය',.98),
 'cue-6-4':('belly','බත් නැතිව අන්දරේ',.82),
 'cue-7-6':('mouth','කට වහගෙන',.98),
 'cue-8-4':('belly','බත් කන්න',.72),
 'cue-8-6':('head','අයියෝ හාමිනේ',.40)
}
def beat_window(row,q):
 kind,phrase,finish=BEATS[row['en']]
 text=row['si'];at=text.find(phrase)
 assert at>=0,(row['en'],phrase)
 span=q['end']-q['start']
 # Anticipation before the key phrase and a short hold after the punchline.
 a=max(0,(at/max(1,len(text)))-.075)
 b=max(a+.23,finish,min(1,(at+len(phrase))/max(1,len(text))+.13))
 return kind,q['start']+span*a,min(q['end'],q['start']+span*b)
def physical_comedy(sc,t,cues):
 ps=_original_people(sc,t,cues)
 p=ps.get('andare')
 if not p or p.get('motion') in ('walk','depth_walk','turn','pivot','run') or p.get('view')=='back':return ps
 q=next((q for q in cues if q['speaker']=='andare' and q['start']<=t<q['end'] and q.get('text') in BEATS),None)
 if not q:return ps
 row=next(r for r in sc['rows'] if r['en']==q['text'])
 kind,lo,hi=beat_window(row,q)
 if not lo<=t<hi:return ps
 u=t-lo;span=hi-lo;rise=min(.32,span*.23)
 w=ease(t,lo,lo+rise)*(1-ease(t,hi-rise,hi))
 side=p['view'] in ('left','right');sign=-1 if p['view']=='left' else 1
 near=(0 if sign==-1 else 1) if side else 1
 sx,sy=p['shoulder'];hx,hy=p['head']
 p['comedy_gesture']=kind;p['comedy_weight']=w
 p['happy']=max(p.get('happy',0),.83*w)
 p['tilt']=p.get('tilt',0)+.055*w*math.sin(u*4)
 p['hand_poses']=dict(p.get('hand_poses',{}))
 if kind=='belly':
  # Palm tracks the shirt's belly contour in actor-local coordinates; no detached hand.
  # A small ellipse produces a readable rubbing movement, not a generic wave.
  center=(sx+sign*(11 if side else 5),sy+49)
  phase=u*math.tau*1.6
  goal=(center[0]+8*math.cos(phase),center[1]-8+5*math.sin(phase))
  reach(p,near,goal,w)
  p['hand_poses'][near]='open'
  p['head_angle']=.055*w*math.sin(u*4)
  p['gaze']=.24*w
 elif kind=='sky':
  reach(p,near,(sx+sign*29,sy-24),w);p['hand_poses'][near]='point'
  p['head_angle']=-.10*w
 elif kind=='stop':
  for idx in (0,1):
   ax,ay=p['arms'][idx]['root']
   reach(p,idx,(ax+(-1 if idx==0 else 1)*21,ay-8),w);p['hand_poses'][idx]='open'
 elif kind=='sniff':
  reach(p,near,(hx+sign*20,hy+18),w);p['hand_poses'][near]='open'
  p['head_angle']=-.07*w;p['gaze']=.3*w
 elif kind=='chicken':
  for idx in (0,1):
   ax,ay=p['arms'][idx]['root']
   reach(p,idx,(ax+(-1 if idx==0 else 1)*24,ay+26+10*math.sin(u*10+idx)),w)
   p['hand_poses'][idx]='open'
 elif kind=='mouth':
  reach(p,near,(hx+sign*9,hy+15),w);p['hand_poses'][near]='open'
 elif kind=='head':
  reach(p,near,(hx+sign*15,hy-10),w);p['hand_poses'][near]='open'
  p['head_angle']=-.09*w
 return ps
def verify_comedy(scenes,local):
 checks=[]
 for sc,qs in zip(scenes,local):
  for q in qs:
   if q.get('text') not in BEATS:continue
   row=next(r for r in sc['rows'] if r['en']==q['text'])
   kind,lo,hi=beat_window(row,q)
   frames=[]
   for k in range(1,10):
    t=lo+(hi-lo)*k/10
    p=physical_comedy(sc,t,qs)['andare']
    if p.get('comedy_gesture')==kind:frames.append(p)
   assert frames,(row['en'],'gesture never visible')
   if kind=='belly':
    contacts=[]
    for p in frames:
     if p['comedy_weight']<.7:continue
     sx,sy=p['shoulder'];sign=-1 if p['view']=='left' else 1
     cx=sx+sign*(11 if p['view'] in ('left','right') else 5);cy=sy+49
     contacts.append(min(math.dist(h,(cx,cy)) for h in p['hands']))
    assert contacts and min(contacts)<22,(row['en'],'hand missing belly',contacts)
   checks.append((row['en'],kind))
 print('Verified comedy acting cue poses:',checks,flush=True)
 return len(checks)

def install():
 import body_repair_2d
 body_repair_2d.install()
 village_vector.render=landscape
 episode_living_world.poses=well_people
 daily.people=physical_comedy
def frame(sc,t,cues,genre):
 active=next((q for q in cues if q['start']<=t<q['end'] and q['speaker']!='narrator'),None)
 if not active:return daily.draw(sc,t,cues,genre)
 ps=daily.people(sc,t,cues)
 p=ps.get(active['speaker'])
 if not p or any(q.get('motion') in ('walk','depth_walk','run','turn','pivot') for q in ps.values()):
  return daily.draw(sc,t,cues,genre)
 if p.get('view')=='back':return daily.draw(sc,t,cues,genre)
 # Draw the selected speaking actor again from vector geometry, not an enlarged photo.
 # Only that actor is painted in this shot. Dialogue subtitles remain screen-sized.
 hx,hy=daily.world_point(p,p['head'])
 gesture=p.get('comedy_gesture')
 # During physical jokes use a medium shot, preserving the face AND the hands/belly.
 # Ease toward the speaking face and leave room in the direction of the gaze.
 phase=max(0.,min(1.,(t-active['start'])/max(.01,active['end']-active['start'])))
 ease=phase*phase*(3-2*phase)
 z=min(4.35,max(3.25,3.52/max(.8,p['scale'])))*(.975+.05*ease)
 anchor_x={'right':558,'left':722}.get(p.get('view'),640)
 if gesture:z=min(z,3.05/max(.8,p['scale']))
 anchor_y=172 if gesture else 253
 s,c=daily.v.canvas()
 c.save();c.translate(anchor_x-hx*z,anchor_y-hy*z);c.scale(z,z)
 # Allow source background to cover the camera edges without black bars.
 c.save()
 pat=cairo.SurfacePattern(daily.background(sc['env'],sc.get('_variant',0),sc.get('time_of_day','day')))
 pat.set_extend(cairo.EXTEND_PAD);c.set_source(pat);c.paint();c.restore()
 if sc['env']=='field':field(c,t)
 x,y=p['x'],p['y'];scale=p['scale']
 c.save();c.translate(x,y);c.scale(scale*p['body_width'],scale);c.translate(-x,-y)
 daily.heritage.draw(c,p,p.get('design_role',active['speaker']))
 daily.story_acting.face_overlay(c,p)
 c.restore();c.restore();s.flush()
 return daily.subtitles.compose(s,t,cues)
