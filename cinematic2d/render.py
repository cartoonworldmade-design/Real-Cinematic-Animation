import math, random, os
from PIL import Image, ImageDraw, ImageFilter
W,H=1280,720
random.seed(18)
os.makedirs('output2d',exist_ok=True)
def poly(d,p,c): d.polygon(p,fill=c)
def line(d,p,c,w): d.line(p,fill=c,width=w,joint='curve')
bg=Image.new('RGB',(W,H)); d=ImageDraw.Draw(bg)
for y in range(H):
 t=min(1,y/470); d.line((0,y,W,y),fill=tuple(int(a+(b-a)*t) for a,b in zip((105,173,190),(250,224,164))))
for k in range(4):
 pts=[(0,H)]+[(x,310+k*39+28*math.sin(x/160+k)+13*math.sin(x/51+k)) for x in range(0,W+20,20)]+[(W,H)]
 poly(d,pts,[(125,164,150),(95,145,121),(68,123,90),(52,105,65)][k])
for y in range(425,H):
 t=(y-425)/295; d.line((0,y,W,y),fill=(int(92+36*t),int(137+24*t),int(58+12*t)))
poly(d,[(565,420),(635,420),(1080,720),(220,720)],(178,145,99))
for i in range(17000):
 x=random.randrange(W); y=random.randrange(425,H); t=(y-420)/300
 left=565-345*t; right=635+445*t
 if left<x<right: continue
 h=int(3+22*t*random.random()); c=random.choice([(53,106,43),(117,161,55),(161,185,70),(75,132,46)])
 line(d,[(x,y),(x-3,y-h)],c,max(1,int(t*2)))
def tree(x,y,h):
 line(d,[(x,y),(x-8,y-h*.65),(x+5,y-h)],(75,64,43),max(3,int(h*.055)))
 for j in range(90):
  a=random.random()*6.28; r=random.random()**.5*h*.36; cx=x+math.cos(a)*r; cy=y-h+math.sin(a)*r*.65; s=random.uniform(h*.035,h*.1)
  d.ellipse((cx-s,cy-s,cx+s,cy+s),fill=random.choice([(42,91,58),(55,111,65),(80,132,70),(111,151,78)]))
for x,y,h in [(90,470,185),(1100,465,170),(1180,485,215),(240,445,115)]: tree(x,y,h)
poly(d,[(820,410),(820,335),(960,335),(960,410)],(226,195,146))
poly(d,[(790,340),(878,278),(985,340)],(122,65,48))
for i in range(10): line(d,[(802+i*17,337),(878+i*2,287)],(161,88,57),2)
d.rectangle((866,365,900,410),fill=(81,66,49))
grass=[(random.randrange(W),random.randrange(510,H),random.randrange(8,32),random.random()*6.28) for _ in range(1700)]
def actor(im,x,y,s,t):
 d=ImageDraw.Draw(im,'RGBA')
 def P(p): return (int(x+p[0]*s),int(y+p[1]*s))
 def L(p,c,w): line(d,[P(v) for v in p],c,max(1,int(w*s)))
 def Q(p,c): poly(d,[P(v) for v in p],c)
 def E(b,c): d.ellipse((*P(b[:2]),*P(b[2:])),fill=c)
 phase=t*math.tau*1.45; bob=2*math.cos(phase*2); y+=bob*s
 E((-35,-5,38,7),(32,39,25,65))
 skin=(159,96,59,255); shade=(112,65,43,255)
 for sign in [-1,1]:
  a=math.sin(phase)*sign; knee=(a*17,-32); foot=(a*32,-max(0,math.cos(phase)*sign)*12)
  L([(sign*9,-66),knee,foot],shade if sign==-1 else skin,12)
  L([foot,(foot[0]+12,foot[1])],(64,48,34),7)
 L([(-17,-119),(-27+math.sin(phase)*12,-91),(-20+math.sin(phase)*22,-73)],shade,10)
 Q([(-20,-124),(12,-126),(23,-108),(15,-65),(-18,-65),(-25,-105)],(224,204,158))
 Q([(-20,-82),(16,-82),(23,-30),(-22,-30)],(53,91,105))
 for j in range(5): L([(-17+j*8,-80),(-18+j*9,-32)],(92,133,139),2)
 L([(17,-116),(25-math.sin(phase)*12,-94),(21-math.sin(phase)*22,-75)],skin,11)
 E((12-math.sin(phase)*22,-80,28-math.sin(phase)*22,-68),skin)
 L([(0,-128),(0,-139)],skin,14)
 E((-19,-169,19,-128),skin); E((-20,-173,18,-149),(37,32,27))
 E((8,-153,20,-141),skin); E((10,-151,14,-148),(35,30,26))
 L([(17,-140),(12,-138)],shade,2)
 L([(-18,-124),(-10,-114),(5,-117)],(177,156,112),2)
for f in range(120):
 t=f/24; im=bg.copy(); d=ImageDraw.Draw(im)
 for x,y,h,p in grass:
  if 565-345*(y-420)/300<x<635+445*(y-420)/300: continue
  line(d,[(x,y),(x+int(5*math.sin(t*2+p)),y-h)],(83,135,48),2)
 actor(im,610+28*t,480+25*t,.62+.13*t,t)
 im.save('output2d/frame_%04d.png'%f)
