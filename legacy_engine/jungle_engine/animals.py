import math,random,cairo
import world_tumbling_hare as h
# Original vector finishing pass: dappled canopy, layered foliage and forest floor.
from animate import shape, line, ell, src
import random
def forest_detail(c,i,t):
 r=random.Random(220+i)
 # Framing trees and vines remain behind the actors.
 for x,sg in [(28,1),(1250,-1)]:
  shape(c,[('M',x-35,565),('C',x+sg*12,420,x-sg*24,190,x-25,0),('L',x+35,0),('C',x+sg*12,220,x+sg*55,430,x+52,565),('Q',x,550,x-35,565),('Z',)],'#65513b','#493c2d',2)
  for j in range(9):
   xx=x+r.uniform(-19,24); yy=r.uniform(25,490)
   shape(c,[('M',xx,yy),('Q',xx+sg*7,yy+23,xx+sg*3,yy+51)],None,'#8d7150',1.4)
  for j in range(24):
   xx=x+sg*r.uniform(0,245); yy=r.uniform(-25,102)
   ell(c,xx,yy,r.uniform(28,65),r.uniform(12,28),r.choice(['#254b35','#376244','#4d7847','#62894c']),rot=r.uniform(-.5,.5))
 for j in range(32):
  x=r.uniform(55,1225); y=r.uniform(515,550)
  ell(c,x,y,r.uniform(3,11),r.uniform(1,3),r.choice(['#81965a','#b1ad72','#887950']))
 for j in range(5):
  x=95+j*245+10*math.sin(t*.5+j);y=125+36*math.sin(j*1.7+t*.35)
  ell(c,x,y,2.1,1.5,'#e5dfae')
def shaded(c,x,y,rx,ry,light,mid,dark,edge,rot=0):
 c.save();c.translate(x,y);c.rotate(rot);c.scale(rx,ry)
 g=cairo.RadialGradient(-.30,-.38,.04,0,0,1.12)
 for p,col in [(0,light),(.57,mid),(1,dark)]:
  g.add_color_stop_rgb(p,*[int(col[k:k+2],16)/255 for k in (1,3,5)])
 c.arc(0,0,1,0,math.tau);c.set_source(g);c.fill_preserve();c.restore()
 c.set_source_rgb(*[int(edge[k:k+2],16)/255 for k in (1,3,5)]);c.set_line_width(1.1);c.stroke()
def polished_actor(c,fn,role,x,y,t,face,z,v,m):
 if role=='farmer':
  elephant_reference(c,x,y,t,face,z,v,m);return
 if role=='villager':
  fn(c,x,y,t,face,z,v,m);return
 h.start(c,x,y,face,z);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
 phase=t/(.82 if v<100 else .58)
 if role in ('son','wife'):
  pale=role=='wife';mid='#d7c8b3' if pale else '#b99a73';light='#f2e5d2' if pale else '#e7c9a0';dark='#9c8c79' if pale else '#806346';edge='#65513c'
  phase=t*2.2
  if v>0:
   q=phase%1;strength=min(1,v/45);c.translate(0,-24*strength*math.sin(math.pi*q)**2);c.scale(1+.10*strength*math.sin(math.tau*q),1-.12*strength*math.sin(math.tau*q))
  for k,xx in enumerate((-26,20)):hop_paw(c,xx,-25,phase+(.10 if k else 0),v,z,dark,dark,7,True)
  shaded(c,-39,-27,12,12,'#fff9ed','#e9dfcd','#b8ac98',edge)
  shaded(c,-12,-32,34,28,light,mid,dark,edge,-.10)
  for k in range(7):
   xx=-32+k*5;yy=-40+3*math.cos(k);shape(c,[('M',xx,yy),('Q',xx-3,yy+3,xx-1,yy+6)],None,dark,.55)
  shaded(c,-24,-20,21,18,light,mid,dark,edge,.25)
  for k,xx in enumerate((-24,20)):hop_paw(c,xx,-22,phase+.28+(.10 if k else 0),v,z,mid,dark,8)
  for k,(xx,yy) in enumerate([(13,-78),(31,-80)]):
   tilt=-.30+.16*k+.12*math.sin(t*5+k)*float(v>1)
   shaded(c,xx,yy,8,30,light,mid,dark,edge,tilt)
   shaded(c,xx+1,yy,4,23,'#ffe1d6','#d99d9a','#a96d72',edge,tilt)
  shaded(c,24,-52,25,23,light,mid,dark,edge)
  ell(c,38,-41,16,12,'#f6e8d3');ell(c,47,-46,5,3.5,'#815451')
  h.animals.eye(c,31,-57,t,size=5.2)
  if m>.12:ell(c,40,-34,7,2+5*m,'#783f40',edge,1)
  else:shape(c,[('M',47,-42),('Q',44,-34,35,-36)],None,edge,1)
  for k in range(3):line(c,[(40,-41+k*3),(57,-44+k*5)],'#8d7359',.65)
 elif role=='farmer':
  mid='#929fa5';dark='#62747d';edge='#46565e';light='#c9d1d0'
  for k,xx in enumerate((-52,42)):h.paw(c,xx,-70,phase+k*.5+.5,v,z,dark,dark,20)
  shape(c,[('M',-79,-94),('C',-111,-69,-105,-43,-99,-38)],None,dark,4)
  ell(c,-99,-37,5,8,edge)
  shaded(c,-13,-91,85,55,light,mid,dark,edge)
  for k in range(5):
   xx=-67+k*18;shape(c,[('M',xx,-119),('Q',xx+7,-124,xx+13,-121)],None,'#a9b2b0',.75)
  for k,xx in enumerate((-48,42)):
   h.paw(c,xx,-66,phase+k*.5,v,z,mid,dark,21)
  shaded(c,77,-108,43,38,light,mid,dark,edge)
  c.save();c.translate(43,-108);c.rotate(.11*math.sin(t*2));shaded(c,0,0,34,47,'#d2c1bd','#a5959a','#65737d',edge,-.2)
  shape(c,[('M',-12,-30),('Q',-29,0,-8,31)],None,'#847e83',1.4);c.restore()
  lift=7*math.sin(t*2.1)+6*min(1,v/45)
  shape(c,[('M',104,-117),('C',131,-109,128,-80,123,-62),('Q',116,-34,139,-34-lift),('Q',151,-37-lift,153,-49-lift),('L',165,-47-lift),('Q',164,-22-lift,143,-19-lift),('C',110,-16,99,-40,103,-67),('L',91,-89),('Z',)],mid,edge,1.4)
  for k in range(5):
   yy=-94+k*8;shape(c,[('M',108,yy),('Q',117,yy+4,123,yy)],None,'#73858d',.8)
  shape(c,[('M',98,-87),('Q',123,-73,137,-91),('Q',127,-77,100,-98),('Z',)],'#f5ebd6',edge,.9)
  h.animals.eye(c,94,-117,t,size=4.8)
  if m>.1:ell(c,97,-81,7,2+4*m,'#65474a')
 elif role=='andare':
  mid='#a47650';light='#d7ad7c';dark='#67472f';edge='#513c2b'
  shape(c,[('M',-32,-43),('C',-90,-62,-88,-122,-60,-109),('Q',-40,-99,-57,-87)],None,dark,7)
  for k,xx in enumerate((-26,18)):h.paw(c,xx,-38,phase+k*.5+.5,v,z,dark,dark,8)
  shaded(c,-10,-47,36,28,light,mid,dark,edge,-.13)
  for k in range(8):
   xx=-32+k*5;yy=-53+4*math.sin(k*.5);shape(c,[('M',xx,yy),('Q',xx-3,yy+4,xx,yy+7)],None,dark,.65)
  for k,xx in enumerate((-24,22)):h.paw(c,xx,-38,phase+k*.5,v,z,mid,dark,9)
  shaded(c,19,-74,12,14,light,mid,dark,edge)
  ell(c,19,-74,6,8,'#ceaaa1')
  shaded(c,38,-71,27,25,light,mid,dark,edge)
  shaded(c,45,-67,19,18,'#ffe3bd','#dfb58d','#ad7857',edge)
  h.animals.eye(c,51,-76,t,size=4.5)
  ell(c,60,-64,4,3,edge)
  if m>.1:ell(c,54,-54,8,2+5*m,'#783e3c',edge,1)
  else:shape(c,[('M',48,-55),('Q',54,-51,61,-56)],None,edge,1.2)
 else:
  c.restore();fn(c,x,y,t,face,z,v,m);return
 c.restore()
def rock_y(x):return 641-0.047*x+8*math.sin(x/210)
def jungle_world(i,t):
 s=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720);c=cairo.Context(s)
 r=random.Random(800+i)
 from animate import gradient
 gradient(c,0,0,0,720,[(0,'#c4d9b7'),(.55,'#547952'),(1,'#334b32')]);c.paint()
 for layer in range(3):
  for j in range(12+layer*2):
   x=j*(1280/(12+layer*2))+r.randint(-44,44);base=365+layer*66+r.randint(-15,15);height=r.randint(150,440);w=r.randint(6,14)+layer*10
   col=['#729779','#426b4a','#34543b'][layer]
   shape(c,[('M',x-w,base),('Q',x-w*.2,base-height*.55,x-w*.35,base-height),('L',x+w*.5,base-height),('Q',x+w*.2,base-height*.5,x+w,base),('Z',)],col)
   for k in range(13):
    xx=x+r.uniform(-85,85);yy=base-height+r.uniform(-65,40)
    ell(c,xx,yy,r.uniform(20,57)+layer*7,r.uniform(12,37)+layer*5,r.choice(['#315c3b','#487b46','#658e50','#789e5b']),rot=.08*math.sin(t*.8+k))
 gradient(c,0,470,0,720,[(0,'#88a362'),(1,'#49653a')]);c.rectangle(0,470,1280,250);c.fill()
 if i==1:
  shape(c,[('M',0,395),('C',380,380,840,450,1280,375),('L',1280,510),('C',840,550,380,465,0,515),('Z',)],'#619b99','#365f60',3)
  for k in range(28):
   x=(k*63+t*19)%1280;yy=426+(k%5)*15+18*math.sin(x/220)
   shape(c,[('M',x,yy),('Q',x+12,yy-3,x+35,yy)],None,'#a9d3bc',1.5)
 shape(c,[('M',0,620),('C',280,525,780,595,1280,545),('L',1280,720),('L',0,720),('Z',)],'#9f8a5d')
 shape(c,[('M',0,641),('C',280,550,780,614,1280,568),('L',1280,690),('C',700,730,250,665,0,720),('Z',)],'#c4ac77')
 for k in range(120):
  x=r.uniform(0,1280);yy=r.uniform(550,715)
  ell(c,x,yy,r.uniform(1,5),r.uniform(.6,2),r.choice(['#a18a61','#d7bd86','#897a57']))
 if i==1:
  # A continuous rocky trail; all actors use the same centerline below.
  for k in range(34):
   x=k*40; yy=rock_y(x)
   for row in (-1,0,1):
    xx=x+r.uniform(-13,13);cy=yy+row*22+r.uniform(-5,5)
    shaded(c,xx,cy,r.uniform(14,26),r.uniform(8,13),'#d8cabb','#a49e89','#706f62','#64675b',r.uniform(-.2,.2))
  for k in range(22):
   x=r.uniform(0,1280);yy=rock_y(x)+r.choice([-1,1])*r.uniform(39,55)
   ell(c,x,yy,9,4,'#777c65')
 if i==2:
  # A natural rabbit burrow beneath roots, never a human building.
  shape(c,[('M',890,550),('Q',925,400,1020,412),('Q',1130,415,1180,550),('Z',)],'#86754b','#504c30',3)
  shaded(c,1020,522,50,43,'#514637','#352f28','#221e1a','#52472f')
  for k in range(8):
   x=890+k*37
   shape(c,[('M',x,480),('Q',x-20,512,x-37,558)],None,'#5a4930',7)
 for k in range(35):
  x=r.uniform(0,1280);yy=r.choice([r.uniform(485,535),r.uniform(706,735)])
  for j in range(5):
   dx=(j-2)*8;dy=18+6*math.sin(j+k);w=2*math.sin(t*1.4+k+j)
   shape(c,[('M',x,yy),('Q',x+dx*.5+w,yy-dy,x+dx+w,yy-dy*1.4)],None,r.choice(['#527d3e','#86a85a','#345b35']),2.5)
 forest_detail(c,i,t)
 # Warm translucent sunlight and varied tropical foliage, behind actors.
 for k in range(4):
  x=210+k*255
  c.move_to(x,0);c.line_to(x+34,0);c.line_to(x+290,540);c.line_to(x+120,540);c.close_path()
  c.set_source_rgba(.98,.91,.65,.045);c.fill()
 for k in range(18):
  x=r.uniform(20,1260);yy=r.uniform(465,522)
  for j in range(5):
   sg=-1 if j%2 else 1;dx=sg*(12+j*5);dy=18+j*5
   shape(c,[('M',x,yy),('Q',x+dx,yy-dy*.4,x+dx,yy-dy),('Q',x+dx*.25,yy-dy*.7,x,yy),('Z',)],r.choice(['#477c43','#63964f','#8bad61','#35643c']))
 # foreground foliage with rooted stems and a softer warm light pool
 for side in (0,1):
  for k in range(8):
   x=(18+k*9) if side==0 else (1262-k*9);yy=713
   dx=(1 if side==0 else -1)*(22+k*4);dy=35+k*5
   shape(c,[('M',x,yy),('Q',x+dx*.3,yy-dy,x+dx,yy-dy),('Q',x+dx*.7,yy-9,x,yy),('Z',)],['#31583c','#487444','#72924f'][k%3])
 return s,c
def hop_paw(c,x,top,phase,v,z,col,dark,w=8,hind=False):
 q=phase%1
 strength=min(1,max(0,v)/45)
 dx=12*strength*math.sin(math.tau*(q+(.18 if hind else -.08)))
 lift=(10 if hind else 7)*strength*max(0,math.sin(math.pi*q))
 line(c,[(x,top),(x+dx*.4,top*.45),(x+dx,-lift-3)],dark,w+2)
 line(c,[(x,top),(x+dx*.4,top*.45),(x+dx,-lift-3)],col,w)
 ell(c,x+dx+3,-lift-2,w*.8,3.8,col,dark,1)
def directional_view(c,role,x,y,t,z,v,m,front):
 if role=='farmer':
  elephant_depth(c,x,y,t,z,v,m,front);return
 # Dedicated front/rear silhouette with symmetric ears and paired limbs.
 col,light,dark={'son':('#b99a73','#e7c9a0','#806346'),'wife':('#d7c8b3','#f2e5d2','#9c8c79'),'farmer':('#929fa5','#c9d1d0','#62747d'),'andare':('#a47650','#d7ad7c','#67472f'),'villager':('#ae8452','#e8c58b','#765337')}[role]
 h.animals.shadow(c,x,y,43*z,6*z);c.save();c.translate(x,y);c.scale(z,z)
 rabbit=role in ('son','wife');ele=role=='farmer';monkey=role=='andare'
 w=39 if ele else 24;head_y=-100 if ele else -55;body_y=-65 if ele else -34
 if rabbit:c.translate(0,-22*min(1,v/45)*math.sin(math.pi*((t*2.2)%1))**2)
 # Depth-facing feet move vertically, not sideways across the silhouette.
 for k,xx in enumerate((-w*.63,w*.63)):
  q=(t*(2.2 if rabbit else 1.35)+(0 if rabbit else k*.5))%1
  lift=min(1,v/45)*max(0,math.sin(math.tau*q))* (9 if rabbit else 5)
  width=11 if ele else 6
  line(c,[(xx,body_y*.65),(xx, -12),(xx,-3-lift)],dark,width*2+2)
  line(c,[(xx,body_y*.65),(xx,-12),(xx,-3-lift)],col,width*2)
  ell(c,xx,-3-lift,width,5,col,dark,1)
 shaded(c,0,body_y,w,45 if ele else 28,light,col,dark,dark)
 if ele:
  for sg in (-1,1):shaded(c,sg*35,-103,23,35,light,col,dark,dark,sg*.17)
 elif rabbit:
  for sg in (-1,1):shaded(c,sg*13,-79,7,28,light,col,dark,dark,sg*.15)
 elif monkey:
  for sg in (-1,1):shaded(c,sg*23,-58,10,12,light,col,dark,dark)
 else:
  for sg in (-1,1):shaded(c,sg*18,-73,7,15,light,col,dark,dark,sg*.6)
 shaded(c,0,head_y,34 if ele else 24,30 if ele else 23,light,col,dark,dark)
 if front:
  for sg in (-1,1):h.animals.eye(c,sg*(13 if ele else 10),head_y-4,t,size=4.5)
  if ele:
   shape(c,[('M',-10,-94),('Q',-14,-58,-5,-35),('Q',8,-25,12,-38),('Q',4,-65,10,-94),('Z',)],col,dark,1.4)
  else:
   ell(c,0,head_y+10,13,9,light);ell(c,0,head_y+5,4,3,dark)
   if m>.1:ell(c,0,head_y+15,6,2+4*m,'#783f40')
 elif rabbit:shaded(c,0,-25,10,10,'#fff7e8',light,col,dark)
 else:shape(c,[('M',0,body_y),('Q',12+4*math.sin(t*3),-25,5,-12)],None,dark,4)
 c.restore()

def hop_travel(t,begin,end,xa,xb):
 # Displacement and airborne phase share the same clock. Integer hops land at destination.
 if end<=begin:return xb,0,0.
 count=max(1,round((end-begin)*2.0))
 u=max(0.,min(1.,(t-begin)/(end-begin)))*count
 q=u%1
 p=(math.floor(u)+q*q*(3-2*q))/count
 v=abs(xb-xa)*6*q*(1-q)/(end-begin) if begin<t<end else 0.
 return xa+(xb-xa)*p,v,q
def draw_bird(c,x,y,t,face,z,v,m=0):
 c.save();c.translate(x,y);c.scale(face*z,z)
 flap=math.sin(t*math.tau*3)
 shape(c,[('M',-12,0),('L',-55,10),('L',-31,-9),('Z',)],'#346546','#234735',1)
 shaded(c,0,0,24,15,'#b2d88d','#58965b','#326249','#234735')
 shape(c,[('M',-9,-3),('Q',-35,-15-28*flap,-12,-33-20*flap),('Q',17,-20-20*flap,13,0),('Z',)],'#408552','#24553d',1)
 shaded(c,19,-13,13,13,'#e4e8a2','#8cbb6c','#4a7951','#35583c')
 shape(c,[('M',28,-16),('L',40,-11),('L',28,-6),('Z',)],'#d9a74f','#825b34',1)
 h.animals.eye(c,22,-16,t,size=2.8)
 c.restore()
def draw_boar(c,x,y,t,face,z,v,m=0):
 h.start(c,x,y,face,z);phase=t/.82
 for k,xx in enumerate((-36,28)):h.paw(c,xx,-37,phase+k*.5+.5,v,z,'#57473c','#40352e',10)
 shaded(c,-10,-48,51,35,'#9d8371','#745e4c','#473d35','#43382e')
 for k,xx in enumerate((-36,28)):h.paw(c,xx,-35,phase+k*.5,v,z,'#806958','#514237',11)
 shape(c,[('M',-45,-72),('L',-33,-85),('L',-21,-76),('L',-11,-87),('L',0,-77),('L',8,-82),('L',21,-71),('Z',)],'#4d4035')
 shaded(c,38,-46,29,24,'#a18b77','#796252','#503d34','#43382e')
 shape(c,[('M',27,-60),('Q',10,-92,30,-82),('L',42,-64),('Z',)],'#927765','#483a31',1.3)
 shaded(c,64,-38,15,10,'#b5a094','#8d7165','#655046','#483a31')
 ell(c,70,-39,2.7,2.2,'#463532');h.animals.eye(c,44,-52,t,size=4)
 shape(c,[('M',51,-28),('Q',65,-28,65,-43),('Q',73,-29,56,-23),('Z',)],'#f2e7cb','#75664c',1)
 c.restore()
def draw_snake(c,x,y,t,face,z,v,m=0):
 c.save();c.translate(x,y);c.scale(face*z,z)
 pts=[(-115+k*6,-11+8*math.sin(k*.47-t*4*min(1,v/20))) for k in range(20)]
 line(c,pts,'#35462b',15);line(c,pts,'#819357',11)
 for k in range(1,len(pts)-2,2):ell(c,*pts[k],4,3,'#52683c')
 shaded(c,9,-11,17,10,'#c4cf83','#8ca35e','#4f6940','#35462b')
 h.animals.eye(c,15,-14,t,size=3)
 if m>.1:line(c,[(24,-10),(33,-10)],'#ad665c',1.4)
 c.restore()

def elephant_reference(c,x,y,t,face,z,v,m=0):
 # Original procedural art, no raster images or AI inference.
 h.start(c,x,y,face,z)
 c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
 edge='#554941';mid='#9b8b7e';light='#cdbeb0';dark='#65594e'
 def skin(cmd,bounds,hi=light,base=mid,lo=dark):
  shape(c,cmd,None,edge,1.1)
  # shape() clears or strokes the path, so rebuild it explicitly for clipping.
  c.new_path()
  for op,*p in cmd:
   if op=='M':c.move_to(*p)
   elif op=='C':c.curve_to(*p)
   elif op=='L':c.line_to(*p)
   else:c.close_path()
  c.save();c.clip()
  ax,ay,bx,by=bounds
  g=cairo.LinearGradient(ax,ay,bx,by)
  for q,col in [(0,hi),(.48,base),(1,lo)]:g.add_color_stop_rgb(q,*[int(col[k:k+2],16)/255 for k in (1,3,5)])
  c.set_source(g);c.paint()
  rng=random.Random(71)
  for k in range(240):
   xx=rng.uniform(-115,185);yy=rng.uniform(-180,4)
   c.set_source_rgba(.24,.18,.14,.21);c.set_line_width(.42)
   c.move_to(xx,yy);c.curve_to(xx+3,yy-2,xx+6,yy+2,xx+9,yy);c.stroke()
   c.set_source_rgba(.94,.87,.75,.12);c.move_to(xx,yy+1);c.curve_to(xx+3,yy-1,xx+6,yy+3,xx+9,yy+1);c.stroke()
  c.restore()
 def leg(xx,phase,far):
  q=(t/1.05+phase)%1;strength=min(1,max(0,v)/55)
  dx=16*strength*math.sin(math.tau*q);lift=9*strength*max(0,math.sin(math.tau*q))
  foot=xx+dx;fy=-lift
  skin([('M',xx-16,-91),('C',xx-21,-66,foot-15,-32,foot-17,fy-12),('C',foot-22,fy-1,foot-9,fy+1,foot+14,fy),('C',foot+21,fy-2,foot+17,fy-13,foot+16,fy-24),('C',foot+11,-54,xx+24,-75,xx+19,-91),('Z',)],(xx-20,-80,xx+25,0), '#9c8d80' if far else light,'#786b60' if far else mid,dark)
  for k in range(3):ell(c,foot-10+k*9,fy-4,4,4,'#c8b7a4',edge,.65)
  for k in range(4):
   yy=fy-15-k*5;shape(c,[('M',foot-12,yy),('C',foot-5,yy+3,foot+7,yy+3,foot+12,yy)],None,'#77695d',.75)
 # Tail attaches behind the rump and follows the body.
 sway=8*math.sin(t*2)
 shape(c,[('M',-87,-112),('C',-116,-97,-109+sway,-61,-108+sway,-40)],None,dark,4)
 shaded(c,-108+sway,-36,5,12,'#8a7560','#54443a','#392e27',edge,.15)
 leg(-37,.5,True);leg(52,0,True)
 skin([('M',-92,-98),('C',-106,-133,-77,-167,-37,-164),('C',8,-174,53,-150,67,-118),('C',83,-75,37,-61,-12,-65),('C',-61,-58,-96,-67,-92,-98),('Z',)],(-50,-170,10,-59))
 leg(-68,0,False);leg(18,.5,False)
 # Far ear, head and near ear are individually attached.
 skin([('M',64,-160),('C',110,-184,141,-149,125,-111),('C',110,-91,88,-107,71,-132),('Z',)],(75,-168,125,-100),'#c0a095','#a77f72','#705950')
 skin([('M',34,-145),('C',36,-177,80,-186,104,-164),('C',127,-147,126,-111,103,-96),('C',80,-80,46,-96,34,-119),('Z',)],(55,-176,112,-92))
 c.save();c.translate(44,-145);c.rotate(.065*math.sin(t*2.1))
 skin([('M',12,-15),('C',-26,-45,-60,-34,-61,-4),('C',-66,29,-37,59,-9,55),('C',15,50,30,13,12,-15),('Z',)],(-50,-28,15,48),'#d6b6a5','#b58c7f','#7a6258')
 for k in range(7):
  yy=-17+k*8;shape(c,[('M',-45,yy),('C',-25,yy-7,-14,yy+4,-5,yy+12)],None,'#967267',.8)
 c.restore()
 # Expressive eye, brow, smile and ivory tusk.
 blink=abs((t%4.7)-4.45)
 opening=min(1,max(.07,blink/.12))
 ell(c,88,-145,11,9*opening,'#f6e7d2',edge,1.2)
 if opening>.25:
  ell(c,91,-145,5.8,7*opening,'#74492e');ell(c,92,-145,3,4.8*opening,'#29221e');ell(c,89,-148,2,2*opening,'#ffffff')
 shape(c,[('M',76,-157),('C',84,-163,93,-161,100,-156)],None,edge,2.4)
 if m>.06:ell(c,99,-112,12,2+5*m,'#68433e',edge,1)
 else:shape(c,[('M',89,-111),('C',94,-105,101,-105,108,-110)],None,edge,1.5)
 shape(c,[('M',96,-119),('C',101,-95,115,-86,129,-92),('C',115,-91,111,-107,107,-121),('Z',)],'#f5e7ca','#ad9880',1)
 lift=7*math.sin(t*1.8)
 skin([('M',105,-150),('C',127,-150,130,-119,126,-96),('C',122,-61,149,-51-lift,161,-70-lift),('C',165,-81-lift,164,-94-lift,177,-96-lift),('C',190,-96-lift,183,-77-lift,180,-64-lift),('C',169,-27-lift,119,-33,108,-65),('C',99,-93,106,-113,97,-129),('Z',)],(105,-148,155,-45))
 for k in range(10):
  yy=-136+k*7;xx=112+max(0,k-6)*2
  shape(c,[('M',xx-7,yy),('C',xx,yy+3,xx+8,yy+3,xx+13,yy)],None,'#77695d',.8)
 ell(c,177,-92-lift,4.5,3.5,'#504238')
 c.restore()

def elephant_depth(c,x,y,t,z,v,m,front=True):
 # Matching warm gray skin and pink ears; fixed anatomical attachment points.
 h.animals.shadow(c,x,y,65*z,9*z)
 c.save();c.translate(x,y);c.scale(z,z)
 edge='#554941';mid='#9b8b7e';light='#cdbeb0';dark='#65594e'
 strength=min(1,max(0,v)/55)
 def leg(xx,phase,far):
  q=t/1.05+phase
  lift=9*strength*max(0,math.sin(math.tau*q))
  fy=(-15 if far else 0)-lift
  coat='#807267' if far else mid
  shape(c,[('M',xx-15,-86),('C',xx-20,-60,xx-13,fy-25,xx-17,fy-9),('Q',xx-19,fy,xx,fy),('Q',xx+19,fy,xx+17,fy-9),('C',xx+13,fy-25,xx+20,-60,xx+15,-86),('Z',)],coat,edge,1.2)
  for k in range(3):ell(c,xx-9+k*9,fy-4,4,3.5,'#c8b7a4',edge,.6)
  for k in range(3):
   yy=fy-13-k*5;shape(c,[('M',xx-11,yy),('Q',xx,yy+4,xx+11,yy)],None,'#77695d',.8)
 for k,xx in enumerate((-38,38)):leg(xx,k*.5+.5,True)
 shaded(c,0,-93,60,73,light,mid,dark,edge)
 for k,xx in enumerate((-29,29)):leg(xx,k*.5,False)
 if front:
  for sg in (-1,1):
   c.save();c.translate(sg*35,-143);c.rotate(sg*(.10+.07*math.sin(t*2)))
   shaded(c,sg*22,7,35,51,light,mid,dark,edge,sg*.14)
   shaded(c,sg*24,9,25,40,'#d6b6a5','#b58c7f','#7a6258',edge,sg*.14)
   for k in range(6):
    yy=-20+k*10;shape(c,[('M',sg*9,yy),('Q',sg*24,yy-6,sg*39,yy+4)],None,'#967267',.8)
   c.restore()
  shaded(c,0,-139,44,49,light,mid,dark,edge)
  blink=min(1,max(.07,abs(t%4.7-4.45)/.12))
  for sg in (-1,1):
   xx=sg*23;ell(c,xx,-146,10,8*blink,'#f6e7d2',edge,1)
   if blink>.25:
    ell(c,xx,-146,5,6*blink,'#74492e');ell(c,xx,-146,2.8,4*blink,'#29221e');ell(c,xx-2,-148,1.6,1.6,'#ffffff')
   shape(c,[('M',xx-9,-157),('Q',xx,-164,xx+9,-157)],None,edge,2)
   shape(c,[('M',sg*22,-110),('Q',sg*34,-84,sg*43,-89),('Q',sg*31,-96,sg*31,-115),('Z',)],'#f5e7ca','#ad9880',1)
  if m>.06:ell(c,0,-109,20,3+7*m,'#68433e',edge,1)
  else:shape(c,[('M',-20,-111),('Q',0,-101,20,-111)],None,edge,1.5)
  sway=6*math.sin(t*1.8)
  shape(c,[('M',-15,-136),('C',-21,-104,-14,-69,-9+sway,-52),('C',-4+sway,-37,19+sway,-39,23+sway,-53),('C',26+sway,-66,12+sway,-69,10+sway,-57),('C',5+sway,-51,3,-78,11,-104),('Q',18,-122,15,-136),('Z',)],mid,edge,1.4)
  for k in range(8):
   yy=-130+k*9;shape(c,[('M',-10,yy),('Q',0,yy+4,10,yy)],None,'#77695d',.8)
 else:
  # Rear view: rump, ear backs and tail; never draw eyes or trunk.
  for sg in (-1,1):shaded(c,sg*42,-143,23,36,light,mid,dark,edge,sg*.15)
  shaded(c,0,-147,39,35,light,mid,dark,edge)
  shaded(c,0,-96,57,60,light,mid,dark,edge)
  sway=12*math.sin(t*2)
  shape(c,[('M',0,-107),('C',-4,-88,sway,-63,sway,-44)],None,dark,5)
  shaded(c,sway,-39,5,11,'#8a7560','#54443a','#392e27',edge)
 c.restore()
