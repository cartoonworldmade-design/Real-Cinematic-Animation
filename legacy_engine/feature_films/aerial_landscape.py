"""Original 2D aerial forest scene, procedural artwork, no image assets."""
import math,random
from functools import lru_cache
import cairo
W,H=1280,720
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def fill(c,h):c.set_source_rgb(*rgb(h))
def path(c,ops,col):
 c.new_path()
 for k,*p in ops:
  if k=='M':c.move_to(*p)
  elif k=='L':c.line_to(*p)
  elif k=='C':c.curve_to(*p)
  else:c.close_path()
 fill(c,col);c.fill()
def poly(c,pts,col):path(c,[('M',*pts[0])]+[('L',*p) for p in pts[1:]]+[('Z',)],col)
def stroke(c,pts,col,w):
 c.new_path();c.move_to(*pts[0])
 for p in pts[1:]:c.line_to(*p)
 fill(c,col);c.set_line_width(w);c.set_line_cap(cairo.LINE_CAP_ROUND);c.stroke()
def oval(c,x,y,rx,ry,col):
 c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,math.tau);fill(c,col);c.fill();c.restore()
def crown(c,x,y,r,seed,palette):
 rng=random.Random(seed);dark,mid,light=palette
 for i in range(8):
  a=i*math.tau/8;xx=x+math.cos(a)*r*.53;yy=y+math.sin(a)*r*.30
  oval(c,xx,yy,r*rng.uniform(.46,.68),r*rng.uniform(.28,.43),dark)
 for i in range(13):
  a=rng.uniform(0,math.tau);d=rng.uniform(.1,.75);xx=x+math.cos(a)*r*d;yy=y+math.sin(a)*r*d*.56-r*.11
  s=r*rng.uniform(.25,.47);oval(c,xx,yy,s,s*.64,mid);oval(c,xx-s*.18,yy-s*.28,s*.63,s*.35,light)
 if r>25:
  for i in range(9):
   xx=x+rng.uniform(-.65,.65)*r;yy=y+rng.uniform(-.4,.1)*r
   stroke(c,[(xx,yy),(xx-r*.10,yy-r*.08),(xx+r*.04,yy-r*.12)],light,max(.6,r*.018))
@lru_cache(maxsize=2)
def landscape(face):
 s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
 g=cairo.LinearGradient(0,0,0,H);g.add_color_stop_rgb(0,.38,.66,.78);g.add_color_stop_rgb(.43,.87,.91,.76);g.add_color_stop_rgb(1,.38,.58,.43);c.set_source(g);c.paint()
 ridges=[([(0,240),(95,179),(185,210),(284,110),(364,148),(454,92),(548,186),(637,136),(760,207),(866,101),(946,138),(1076,79),(1175,145),(1280,116)],'#b1c8bf'), ([(0,268),(104,203),(225,258),(335,171),(420,221),(529,133),(636,219),(735,254),(841,173),(926,246),(1039,169),(1159,236),(1280,184)],'#86aba1'), ([(0,329),(137,240),(238,285),(347,204),(468,293),(582,253),(697,320),(786,264),(907,218),(1034,271),(1143,211),(1280,276)],'#628f7e')]
 for j,(pts,col) in enumerate(ridges):
  poly(c,[(-100,pts[0][1])]+pts+[(1380,pts[-1][1]),(1380,720),(-100,720)],col)
  for k in range(1,len(pts)-1):
   x,y=pts[k]
   if y<pts[k-1][1] and y<pts[k+1][1]:poly(c,[(x,y),(x+48,y+95),(x+17,y+122),(x-12,y+60)],['#a0bbb4','#789f96','#527e70'][j])
 path(c,[('M',0,326),('C',220,259,300,302,469,369),('C',580,414,644,398,715,347),('C',875,257,1100,289,1280,348),('L',1280,720),('L',0,720),('Z',)],'#416f50')
 x=948
 # A continuous wooded escarpment supports the waterfall; no isolated floating rock slab.
 path(c,[('M',660,365),('C',704,303,756,283,824,290),('C',868,247,938,249,987,272),('C',1050,267,1112,292,1172,367),('L',1172,449),('L',660,449),('Z',)],'#547b53')
 path(c,[('M',810,313),('C',856,283,889,274,920,277),('C',967,269,1007,286,1032,307),('L',1009,327),('L',835,335),('Z',)],'#8d9270')
 poly(c,[(x-133,297),(x-65,275),(x+30,288),(x+99,315),(x+77,354),(x+62,437),(x-75,454),(x-107,400)],'#655e50')
 rng=random.Random(56)
 for j in range(18):
  xx=x-110+j*10;yy=310+rng.randrange(0,45);h=rng.randrange(55,135)
  poly(c,[(xx,yy),(xx+14,yy-7),(xx+19,yy+h*.6),(xx+9,yy+h),(xx-4,yy+h*.68)],rng.choice(['#857b65','#77715d','#514f47','#918671']))
 path(c,[('M',x-39,282),('C',x-15,291,x+6,291,x+19,293),('C',x+9,343,x+12,361,x-8,384),('C',x-17,405,x-5,433,x-28,453),('L',x-58,453),('C',x-38,410,x-48,392,x-25,370),('C',x-20,345,x-36,309,x-39,282),('Z',)],'#c8e9e5')
 path(c,[('M',x-59,451),('C',x-137,465,753,476,714,511),('C',657,562,831,599,728,650),('C',683,680,647,692,604,720),('L',824,720),('C',880,677,904,641,859,606),('C',810,565,749,550,765,519),('C',798,480,x-3,473,x+8,448),('Z',)],'#729f9c')
 path(c,[('M',x-40,454),('C',x-102,465,777,483,742,516),('C',706,551,818,596,797,627),('C',775,666,727,691,688,720),('L',757,720),('C',823,670,869,635,829,603),('C',780,564,733,541,759,516),('C',795,478,x-3,469,x-12,450),('Z',)],'#a5cbc0')
 for j in range(12):oval(c,x-30+math.sin(j*2)*23,449+j%4*3,15,3,'#d7ebe1')
 pals=[('#416b51','#60896a','#82a37a'),('#285a42','#407c4e','#6b9b57'),('#184c39','#326b43','#5e924e'),('#123d30','#245c3b','#4c8449')]
 for layer,(y0,spacing,r0) in enumerate([(315,21,20),(385,27,27),(480,35,37),(598,45,53)]):
  rng=random.Random(811+layer)
  for row in range(5):
   for j in range(-4,int(1280/spacing)+5):
    xx=j*spacing+rng.uniform(-12,12);yy=y0+row*r0*.47+rng.uniform(-r0*.42,r0*.42);r=r0*rng.uniform(.75,1.2)
    river=x-45 if yy<465 else 744 if yy<550 else 800 if yy<650 else 720
    gap=55 if yy<550 else 76 if yy<650 else 98
    if 285<yy<455 and x-120<xx<x+93:continue
    if yy>=450 and abs(xx-river)<gap:continue
    crown(c,xx,yy,r,layer*9000+row*1000+j,pals[layer])
 s.flush();return s
def panorama(t=0,progress=0,face='right'):
 s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
 # Cache painted geometry for video speed. Pan smoothly, with overscan so no black edges.
 shift=(1 if face=='right' else -1)*progress*38
 c.save();c.translate(-32-shift*.45,-12);c.scale(1.07,1.045)
 c.set_source_surface(landscape(face));c.paint()
 for j in range(9):
  yy=303+(j*18+t*44)%140;xx=931-(yy-303)*.17
  stroke(c,[(xx+j%3*8,yy),(xx-5+j%3*8,yy+18)],'#f0f7df',2.2)
 for j in range(8):
  c.save();c.translate(916+j*7,455+j%3*6+math.sin(t+j)*1.7);c.scale(31,9);c.set_source_rgba(.9,.96,.9,.12);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
 c.restore();s.flush();return s,c
def perch(c,x,y,z,t=0):
 # Rooted trunk and a branch with exact toe contact (parrot rig toes y=41).
 foot=y+41*z;side=1 if x>640 else -1;root=x+side*125;base=626
 path(c,[('M',root-62,base+5),('C',root-35,base-13,root-26,base-27,root-29,base-76),('C',root-20,foot+65,root-26,foot-18,root-20,foot-190),('L',root+15,foot-193),('C',root+21,foot-70,root+25,base-60,root+37,base-16),('L',root+67,base+5),('Q',root+7,base+12,root-62,base+5),('Z',)],'#654b33')
 path(c,[('M',root-29,base+3),('C',root-9,foot+80,root-17,foot-80,root-12,foot-185),('L',root-2,foot-190),('C',root-3,foot-90,root+3,foot+110,root+9,base+5),('Z',)],'#99744a')
 path(c,[('M',root,foot+19),('C',root-side*44,foot+12,x+side*22,foot+10,x-side*42,foot+4),('Q',x-side*50,foot+1,x-side*43,foot-2),('C',x+side*28,foot-4,root-side*28,foot-8,root,foot-5),('Z',)],'#80603c')
 stroke(c,[(root,foot-12),(root-side*49,foot-60),(root-side*83,foot-122)],'#6c4e35',14)
 stroke(c,[(root+side*8,foot-75),(root+side*65,foot-137),(root+side*92,foot-172)],'#6c4e35',13)
 for k in range(6):stroke(c,[(root-14+k*5,foot-110),(root-11+k*5,foot+80),(root-16+k*6,base)],'#573f30',1.5)
 for j in range(15):
  xx=root+(j%5-2)*43;yy=foot-170-(j//5)*28
  crown(c,xx,yy,59+(j%3)*5,890+j,('#234f39','#3f7848','#75a45b'))
