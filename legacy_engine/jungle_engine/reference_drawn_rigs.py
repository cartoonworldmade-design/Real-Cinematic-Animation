"""Hand-authored, reference-inspired character drawings. No image assets.
Coordinates are anatomical joint coordinates, with a separate depth projection.
"""
import math,random,cairo
from jungle_animals import h,shape,ell,line,shaded
def skin(c,path,hi,mid,lo,axis,seed=1,n=85):
 c.new_path()
 for op,*p in path:
  if op=='M':c.move_to(*p)
  elif op=='C':c.curve_to(*p)
  elif op=='L':c.line_to(*p)
  elif op=='Z':c.close_path()
 x0,y0,x1,y1=c.path_extents();c.save();c.clip()
 g=cairo.LinearGradient(*axis)
 for q,col in [(0,hi),(.52,mid),(1,lo)]:g.add_color_stop_rgb(q,*[int(col[i:i+2],16)/255 for i in (1,3,5)])
 c.set_source(g);c.paint()
 rng=random.Random(seed)
 for _ in range(n):
  x=rng.uniform(x0,x1);y=rng.uniform(y0,y1);dx=rng.uniform(2,7);dy=rng.uniform(2,5)
  c.set_source_rgba(.19,.11,.06,.13);c.set_line_width(.45);c.move_to(x,y);c.curve_to(x+dx*.2,y+dy*.2,x+dx*.7,y+dy*.7,x+dx,y+dy);c.stroke()
 c.restore()
def eye(c,x,y,t,r,iris='#8e5729'):
 blink=min(1,max(.04,abs(t%2.8-1.35)/.14))
 gaze=math.sin(t*2.4)*r*.22
 ell(c,x,y,r,r*.87*blink,'#fff3dc','#5d4031',.9)
 if blink>.25:
  ell(c,x+1+gaze,y,r*.57,r*.72*blink,iris);ell(c,x+1.5+gaze,y,r*.31,r*.49*blink,'#251d19');ell(c,x-1+gaze,y-2,r*.19,r*.19,'#ffffff')
def mouth(c,x,y,m,w=13):
 if m>.055:
  ell(c,x,y,w,2+7*m,'#593027','#704332',.9);ell(c,x,y+3*m,w*.52,1.7*m,'#d4867a')
 else:shape(c,[('M',x-w,y-2),('Q',x,y+5,x+w,y-2)],None,'#573b2c',1.4)
def pose(c,x,y,z,view):
 c.save();c.translate(x,y);c.scale(-z if view=='left' else z,z)
def fur(c,x,y,rx,ry,p,seed=0):
 hi,mid,lo=p;shaded(c,x,y,rx,ry,hi,mid,lo,lo)
 r=random.Random(seed);c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,.97,0,math.tau);c.restore();c.save();c.clip()
 for _ in range(85):
  xx=x+r.uniform(-rx,rx);yy=y+r.uniform(-ry,ry)
  c.set_source_rgba(.23,.12,.065,.15);c.set_line_width(.46);c.move_to(xx,yy);c.curve_to(xx+2,yy+2,xx+3,yy+5,xx+5,yy+7);c.stroke()
 c.restore()
def limb(c,x,top,foot,fy,w,p,seed=1,bend=0):
 hi,mid,lo=p
 kx=x+(foot-x)*.40+bend;ky=(top+fy)*.5;kw=w*.82
 skin(c,[('M',x-w,top),('C',x-w*1.15,top*.8,kx-kw,ky-8,kx-kw,ky),('C',kx-kw,ky+8,foot-w,fy-22,foot-w,fy-8),('C',foot-w*1.4,fy,foot+w,fy+2,foot+w*1.35,fy-4),('C',foot+w*1.3,fy-13,kx+kw,ky+8,kx+kw,ky),('C',kx+kw,ky-8,x+w,top*.8,x+w,top),('Z',)],hi,mid,lo,(x-w,top,foot+w,fy),seed,90)
 for k in (-1,0,1):shape(c,[('M',foot+k*w*.5,fy-7),('Q',foot+k*w*.5+1,fy-4,foot+k*w*.5,fy-1)],None,lo,.65)
def stride(t,v,p,depth=False,rate=1.25):
 q=(t*rate+p/math.tau)%1;k=min(1,max(0,v)/70)
 if q<.64:dx=19*(1-2*q/.64);dy=0
 else:
  u=(q-.64)/.36;dx=-19+38*u*u*(3-2*u);dy=-15*math.sin(math.pi*u)**2
 return (0 if depth else dx*k,dy*k)
def lion(c,x,y,t,z,v,m,view):
 depth=view in ('front','rear');rear=view=='rear';p=('#edc482','#be853f','#875325')
 h.animals.shadow(c,x,y,76*z,7*z);pose(c,x,y,z,view)
 if not depth:
  tail=8*math.sin(t*2.5)
  shape(c,[('M',-62,-69),('C',-100,-52,-112,-40-tail,-131,-62-tail)],None,'#a96f35',8)
  fur(c,-133,-65-tail,10,15,('#b47738','#845023','#59361f'),8)
 for k,xx in enumerate((-38,36) if not depth else (-32,32)):
  dx,dy=stride(t,v,k*math.pi+math.pi,depth);limb(c,xx,-70,xx+dx,dy-(11 if depth else 0),10,('#b88e59','#94632e','#65401f'),k,(-9 if k==0 else 4) if not depth else 0)
 if depth:fur(c,0,-75,43,52,p,3)
 else:
  skin(c,[('M',-74,-82),('C',-73,-113,-38,-116,-4,-107),('C',32,-100,65,-111,76,-88),('C',90,-58,44,-48,6,-49),('C',-35,-46,-82,-53,-74,-82),('Z',)],*p,(-27,-116,10,-45),9,180)
  fur(c,-48,-77,28,31,p,11)
 for k,xx in enumerate((-53,47) if not depth else (-22,22)):
  dx,dy=stride(t,v,k*math.pi,depth);limb(c,xx,-70,xx+dx,dy,12,p,k+4,(-9 if k==0 else 4) if not depth else 0)
 hx=0 if depth else 58;hy=-111+2*math.sin(t*2.5)+2*m
 mane=('#b97b3d','#8c5026','#4a291a')
 if rear:
  fur(c,0,-79,42,46,p,2);fur(c,0,-114,43,48,mane,5)
  shape(c,[('M',0,-80),('C',8,-63,12*math.sin(t*3),-43,8*math.sin(t*3),-27)],None,'#9a632e',6);fur(c,8*math.sin(t*3),-25,8,11,mane,4)
 else:
  for k in range(15):
   a=k*math.tau/15;fur(c,hx+math.cos(a)*32+1.6*math.sin(t*4+a),hy+math.sin(a)*38,17,25,mane,k+20)
  skin(c,[('M',hx-39,hy-23),('C',hx-55,hy-53,hx-9,hy-58,hx,hy-38),('C',hx+35,hy-65,hx+51,hy-25,hx+43,hy+1),('C',hx+35,hy+52,hx+9,hy+58,hx-2,hy+64),('C',hx-27,hy+48,hx-54,hy+15,hx-39,hy-23),('Z',)],*mane,(hx-25,hy-50,hx+25,hy+60),7,180)
  for sg in (-1,1):
   fur(c,hx+sg*30,hy-24,11,13,p,sg+2);ell(c,hx+sg*30,hy-24,6,7,'#c28a66')
  if depth:fur(c,hx,hy-3,29,34,p,4)
  else:skin(c,[('M',hx-24,hy-19),('C',hx-17,hy-38,hx+12,hy-35,hx+22,hy-17),('C',hx+30,hy-5,hx+42,hy-2,hx+45,hy+12),('C',hx+46,hy+27,hx+20,hy+32,hx+2,hy+30),('C',hx-16,hy+26,hx-30,hy+7,hx-24,hy-19),('Z',)],*p,(hx-20,hy-32,hx+45,hy+28),4,140)
  mx=hx+(0 if depth else 32)
  if depth:fur(c,mx-9,hy+14,14,13,('#fff1cf','#e7c697','#b58a58'),9)
  fur(c,mx+(9 if depth else 0),hy+14,14,13,('#fff1cf','#e7c697','#b58a58'),8)
  ell(c,mx+(0 if depth else 9),hy+7,8,5,'#764232')
  for ex in ([hx-14,hx+14] if depth else [hx+12]):
   eye(c,ex,hy-10,t,6.7)
   shape(c,[('M',ex-7,hy-20),('Q',ex,hy-24,ex+7,hy-20)],None,'#684022',1.8)
  if depth:mouth(c,mx,hy+26,m,12)
  else:shape(c,[('M',hx+9,hy+21),('Q',mx+2,hy+26+7*m,mx+12,hy+20)],None,'#573b2c',1.7)
 c.restore()
def rabbit(c,x,y,t,z,v,m,view):
 depth=view in ('front','rear');rear=view=='rear';p=('#edc9a3','#b88a62','#795439');cream=('#fff2da','#e6cbb0','#b18e70')
 q=t*math.tau*1.9;strength=min(1,max(0,v)/75);hop=26*strength*max(0,math.sin(q*.5))**2
 h.animals.shadow(c,x,y,44*z,5*z);pose(c,x,y-hop*z,z,view)
 if not depth or rear:fur(c,-42 if not depth else 0,-22,12,12,cream,2)
 for sg in (-1,1):
  xx=sg*18 if depth else -24+sg*13
  fur(c,xx,-18,20,22,p,sg+2);fur(c,xx+9*strength*math.sin(q),-5,20,7,cream,3)
 fur(c,0,-42,33,39,p,6)
 if not rear:fur(c,7 if not depth else 0,-39,23,31,cream,7)
 for sg in (-1,1):
  xx=sg*10 if depth else 18+sg*9
  limb(c,xx,-44,xx+6*strength*math.cos(q),-3,6,p,sg+8)
 hx=0 if depth else 22;hy=-84
 for sg in (-1,1):
  ex=hx+sg*15;tilt=sg*.17+.10*strength*math.sin(q+sg)
  c.save();c.translate(ex,hy-19);c.rotate(tilt)
  skin(c,[('M',-7,5),('C',-17,-19,-16,-63,-3,-74),('C',12,-80,17,-43,10,-10),('L',7,5),('Z',)],*p,(-12,-65,12,5),sg+13,90)
  if not rear:shaded(c,0,-36,7,30,'#f4c3b9','#cd8e91','#9d6268','#b08073')
  c.restore()
 fur(c,hx,hy,32,30,p,11)
 if not rear:
  for ex in ([hx-13,hx+13] if depth else [hx+12,hx-10]):eye(c,ex,hy-6,t,8,'#2164b5')
  mx=hx+(0 if depth else 9)
  fur(c,mx-9,hy+11,14,12,cream,12);fur(c,mx+9,hy+11,14,12,cream,13)
  ell(c,mx,hy+5,6,4,'#b86f78');mouth(c,mx,hy+21,m,9)
  for sg in (-1,1):
   for k in range(3):line(c,[(mx+sg*9,hy+10+k*3),(mx+sg*40,hy+5+k*8)],'#ad967b',.65)
 c.restore()
def monkey(c,x,y,t,z,v,m,view):
 depth=view in ('front','rear');rear=view=='rear';p=('#a67750','#795034','#4a3022');facep=('#f3c49a','#d59a73','#9c664c')
 h.animals.shadow(c,x,y,43*z,6*z);pose(c,x,y,z,view)
 tail=12*math.sin(t*2.4)
 shape(c,[('M',-19 if not depth else 0,-30),('C',-70,-12,-83,-35-tail,-99,-23-tail)],None,'#65442e',7)
 for sg in (-1,1):
  xx=sg*16 if depth else -8+sg*15;dx,dy=stride(t,v,sg*math.pi*.5,depth)
  limb(c,xx,-55,xx+dx,dy,10,p,sg+2,-7 if not depth else 0);fur(c,xx+dx+4,dy-3,13,5,facep,3)
 fur(c,0,-67,30,47,p,7)
 if not rear:fur(c,5,-65,22,38,facep,8)
 for sg in (-1,1):
  xx=sg*27 if depth else 15+sg*13;dx,dy=stride(t,v,-sg*math.pi*.5,depth)
  lift=(12+9*math.sin(t*4))*m if not rear else 0
  limb(c,xx,-97,xx+dx,dy-13-lift,8,p,sg+9,7 if not depth else sg*3);fur(c,xx+dx,dy-14-lift,9,8,facep,sg+4)
  for k in range(4):ell(c,xx+dx-6+k*4,dy-7-lift,2.6,6,facep[1])
 hx=0 if depth else 13;hy=-122+2.5*math.sin(t*2.3)+2*m
 for sg in (-1,1):
  fur(c,hx+sg*29,hy,13,17,facep,sg+7);ell(c,hx+sg*29,hy,7,10,'#b87d59')
 fur(c,hx,hy,30,35,p,10)
 if not rear:
  for sg in (-1,1):fur(c,hx+sg*11,hy-8,16,21,facep,sg+9)
  mx=hx+(0 if depth else 8)
  fur(c,mx,hy+13,23,18,facep,5)
  for ex in ([hx-12,hx+12] if depth else [hx-7,hx+15]):eye(c,ex,hy-8,t,7.2)
  for sg in (-1,1):ell(c,mx+sg*4,hy+3,2.6,3,'#925d42')
  mouth(c,mx,hy+21,m,15)
 c.restore()
RIGS={'lion':lion,'hare':rabbit,'monkey':monkey}
