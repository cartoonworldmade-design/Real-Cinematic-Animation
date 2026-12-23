"""Original Cairo rabbit: curved anatomy, layered fur, four directional poses.
No source-image pixels, no image generation. Coordinates in local ground space.
"""
import math,random
try: import cairo
except ImportError: import cairocffi as cairo
P=('#eac7a3','#b8865d','#765035'); C=('#fff2dc','#e4c5a2','#b28d68'); E=('#facfc3','#d28d91','#a46069')
def rgb(s):return tuple(int(s[i:i+2],16)/255 for i in (1,3,5))
def path(c,ops):
 c.new_path()
 for k,*a in ops:
  if k=='M':c.move_to(*a)
  elif k=='L':c.line_to(*a)
  elif k=='C':c.curve_to(*a)
  else:c.close_path()
def paint(c,ops,p=P,seed=1,fur=0):
 path(c,ops);x,y,X,Y=c.path_extents();w=max(1,X-x);h=max(1,Y-y)
 g=cairo.RadialGradient(x+w*.32,y+h*.24,0,x+w*.48,y+h*.45,max(w,h)*.69)
 for a,col in zip((0,.51,1),p):g.add_color_stop_rgb(a,*rgb(col))
 c.set_source(g);c.fill_preserve();c.save();c.clip()
 r=random.Random(seed)
 for _ in range(fur):
  u=r.uniform(x,X);v=r.uniform(y,Y);dx=r.uniform(-3,3)+(u-(x+X)/2)*.09;dy=r.uniform(2,8)
  for off,col,alpha in [(0,p[2],.25),(.8,p[0],.25)]:
   c.set_source_rgba(*rgb(col),alpha);c.set_line_width(r.uniform(.28,.65));c.move_to(u+off,v);c.curve_to(u+dx*.2+off,v+dy*.3,u+dx*.7+off,v+dy*.8,u+dx+off,v+dy);c.stroke()
 c.restore()
def oval(c,x,y,rx,ry,col):
 c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,math.tau);c.restore();c.set_source_rgb(*rgb(col));c.fill()
def stroke(c,ops,col,w=1):
 path(c,ops);c.set_source_rgb(*rgb(col));c.set_line_width(w);c.set_line_cap(cairo.LINE_CAP_ROUND);c.stroke()
def ear(c,x,y,rot,front=True,seed=4):
 c.save();c.translate(x,y);c.rotate(rot)
 paint(c,[('M',-9,8),('C',-18,-13,-22,-59,-14,-79),('C',-7,-97,7,-92,14,-76),('C',24,-51,17,-15,9,8),('Z',)],P,seed,260)
 if front:paint(c,[('M',-5,-5),('C',-13,-25,-13,-60,-8,-76),('C',-2,-88,6,-77,9,-64),('C',15,-43,9,-14,4,-5),('Z',)],E,seed,30)
 c.restore()
def eye(c,x,y,t,rx=10,gaze=0):
 blink=min(1,max(.04,min(abs(t%6.8-b) for b in (1.41,4.21,4.55))/.115));ry=13*blink
 gx=3.1*max(-1,min(1,gaze));gy=.8*math.sin(t*2.1)
 oval(c,x,y,rx+1,ry+1,'#76503d');oval(c,x,y,rx,ry,'#fff9ee')
 if blink>.25:
  oval(c,x+1+gx,y+1+gy,rx*.68,ry*.85,'#174d93');oval(c,x+1+gx,y+gy,rx*.53,ry*.72,'#287bd1');oval(c,x+2+gx,y+gy,rx*.35,ry*.60,'#172237');oval(c,x-3+gx,y-4+gy,2.6,2.6,'#ffffff');oval(c,x+5+gx,y+5+gy,1.2,1.2,'#b8e1ff')
 stroke(c,[('M',x-rx,y-ry*.6),('C',x-rx*.8,y-ry-3,x+rx*.7,y-ry-3,x+rx,y-ry*.5)],'#65402f',1.5)
def face(c,t,m,side=False,gaze=0,sniff=0):
 if side:
  paint(c,[('M',-25,-25),('C',-9,-52,22,-50,33,-27),('C',39,-15,41,-7,49,0),('C',60,9,44,24,24,29),('C',-4,38,-31,22,-32,3),('C',-33,-9,-28,-20,-25,-25),('Z',)],P,8,650)
  paint(c,[('M',14,4),('C',24,-3,38,-2,48,4),('C',55,10,46,20,33,21),('C',21,28,9,21,14,4),('Z',)],C,10,160)
  eye(c,18,-13,t,11,gaze);oval(c,47,3-sniff,5,3.6,'#b56e77')
  mx,my=36,20
 else:
  paint(c,[('M',-35,-21),('C',-32,-44,-10,-52,0,-43),('C',21,-51,38,-36,36,-16),('C',39,-1,50,9,44,22),('C',34,41,-34,41,-44,22),('C',-50,9,-39,-1,-35,-21),('Z',)],P,8,850)
  for sg in (-1,1):
   paint(c,[('M',sg*5,-31),('C',sg*20,-43,sg*31,-28,sg*31,-9),('C',sg*22,0,sg*12,-4,sg*5,-16),('Z',)],C,sg+5,85);eye(c,sg*18,-13,t,10,gaze)
  paint(c,[('M',0,5),('C',-16,-4,-28,7,-25,19),('C',-23,33,-4,32,0,24),('C',7,34,26,29,27,17),('C',28,4,10,-3,0,5),('Z',)],C,12,240)
  path(c,[('M',-7,7-sniff),('C',-4,4-sniff,4,4-sniff,7,7-sniff),('L',0,14-sniff),('Z',)]);c.set_source_rgb(*rgb('#b86b76'));c.fill();mx,my=0,26
 if m>.05:
  oval(c,mx,my,8,2+5*m,'#61343c');oval(c,mx,my+2*m,4,1.5*m,'#d88d93')
 else:stroke(c,[('M',mx-7,my-1),('C',mx-3,my+3,mx+4,my+3,mx+7,my-1)],'#74503f',1)
 for sg in (-1,1):
  if side and sg<0:continue
  for k in range(3):stroke(c,[('M',mx+sg*10,my-12+k*3),('C',mx+sg*23,my-16+k*5,mx+sg*37,my-17+k*7,mx+sg*45,my-15+k*8+sniff*1.7)],'#d4bca2',.52)
def rabbit(c,x,y,t,z,v,m,view='right',q=None,action='auto',focus=None):
 depth=view in ('front','rear');rear=view=='rear';strength=min(1,max(0,v)/65);q=t*1.8%1 if q is None else q
 air=math.sin(math.pi*q)**2*strength;reach=math.sin(math.tau*q)*strength
 idle=1-strength
 breath=.013*math.sin(t*3.2)
 alert=math.sin(t*3.1)*idle
 # Gaze holds on a conversational partner, with brief small eye movements.
 gaze=(.58+.14*math.tanh(6*math.sin(2.1*t)))*idle+.40*strength
 if focus is not None:gaze=max(-1,min(1,focus[0]))
 sniff=(.5+.5*math.sin(t*22))*(1.8 if action=='sniff' else .65)*idle
 twitch=.055*math.sin(t*8.7)+.15*math.exp(-((t%3.9-.8)/.18)**2)
 crouch=(.5+.5*math.cos(math.tau*q))*strength
 if action=='sniff':crouch=max(crouch,.40)
 if action=='stand':crouch=-.18
 if action=='groom':crouch=.16
 headtilt=.034*math.sin(t*3.3)+.04*m+.048*alert
 if focus is not None:
  headtilt+=max(-.32,min(.32,focus[1]))*idle
  twitch+=.21*math.exp(-((t-1.72)/.14)**2)
 if action=='sniff':headtilt+=.13
 if action=='groom':headtilt-=.10
 c.save();c.translate(x,y);c.scale(z,z);c.scale(.95-.2*air, .10);oval(c,0,0,46,30,'#31452d');c.restore()
 c.save();c.translate(x,y-40*z*air);c.scale(-z if view=='left' else z,z)
 c.scale(1+.10*crouch-.055*air,1-.14*crouch+.08*air+breath)
 if not depth:
  for sg in (0,1):
   c.save();c.translate(-19+sg*9,-22);c.rotate(-.70*reach-.25*air);paint(c,[('M',-23,-12),('C',-36,-48,5,-52,15,-26),('C',20,-15,10,-2,5,4),('C',12,9,36,12,31,19),('C',25,25,-10,24,-19,17),('C',-25,9,-24,0,-23,-12),('Z',)],P,sg+1,240);c.restore()
  paint(c,[('M',-43,-47),('C',-56,-73,-35,-91,-10,-79),('C',6,-72,20,-74,32,-90),('C',52,-86,54,-62,44,-38),('C',36,-17,8,-13,-21,-15),('C',-42,-16,-55,-26,-43,-47),('Z',)],P,3,950)
  paint(c,[('M',17,-72),('C',33,-82,46,-65,38,-44),('C',30,-29,22,-20,11,-25),('C',-3,-35,12,-62,17,-72),('Z',)],C,7,250)
  for sg in (0,1):
   c.save();c.translate(27+sg*8,-48);c.rotate(.95*reach+.32*air+(.70*math.sin(t*8) if action=='groom' and sg==1 else 0));paint(c,[('M',-7,-4),('C',-11,12,-7,29,-10,38),('C',-11,47,12,50,17,42),('C',19,36,7,32,8,23),('C',12,11,11,0,8,-4),('Z',)],P,sg+4,140);c.restore()
  paint(c,[('M',-42,-33),('C',-61,-23,-64,-44,-51,-50),('C',-39,-55,-30,-39,-42,-33),('Z',)],C,5,100)
  c.translate(29+4*reach,-90+4*crouch+2*alert);c.rotate(.18*reach+headtilt);ear(c,-9,-29,-.20-.32*reach+twitch,True,6);ear(c,14,-30,.12-.22*reach-.65*twitch+.05*math.sin(7*t-.56),True,7);face(c,t,m,True,gaze,sniff)
 else:
  for sg in (-1,1):
   paint(c,[('M',sg*9,-50),('C',sg*36,-55,sg*49,-29,sg*42,-11),('C',sg*54,-5,sg*45,4,sg*23,2),('C',sg*5,2,sg*3,-25,sg*9,-50),('Z',)],P,sg+7,300)
  paint(c,[('M',-26,-85),('C',-42,-65,-43,-27,-29,-13),('C',-18,2,18,2,29,-13),('C',43,-27,42,-65,26,-85),('C',10,-98,-10,-98,-26,-85),('Z',)],P,13,900)
  if not rear:
   paint(c,[('M',-18,-81),('C',-31,-67,-24,-37,-14,-24),('C',-2,-15,10,-18,20,-32),('C',30,-51,24,-75,15,-81),('Z',)],C,14,450)
   for sg in (-1,1):
    lift=15*air+(22*(.5+.5*math.sin(t*8)) if action=='groom' and sg==1 else 0);paint(c,[('M',sg*13,-53),('C',sg*25,-48,sg*20,-26,sg*21,-10-lift),('C',sg*26,1-lift,sg*8,4-lift,sg*5,-5-lift),('C',sg*4,-23,sg*5,-41,sg*13,-53),('Z',)],P,sg+20,240)
  else:paint(c,[('M',-15,-17),('C',-25,-32,0,-41,13,-29),('C',26,-13,-6,-4,-15,-17),('Z',)],C,6,220)
  c.translate(3*alert,-92+4*crouch);c.rotate(headtilt);ear(c,-16,-29,-.19-.25*reach+twitch,not rear,10);ear(c,16,-29,.19-.20*reach-.8*twitch,not rear,11)
  if rear:paint(c,[('M',-35,-15),('C',-38,-44,38,-44,35,-15),('C',49,9,38,32,0,32),('C',-38,32,-49,9,-35,-15),('Z',)],P,8,850)
  else:face(c,t,m,False,gaze,sniff)
 c.restore()
