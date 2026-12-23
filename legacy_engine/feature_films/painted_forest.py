"""Original painted-style tropical forest. Cached procedural Cairo art, no image assets.
All five locations keep their existing dry walking lanes; no animation rig changes.
"""
import math,random
from functools import lru_cache
try:import cairo
except ImportError:import cairocffi as cairo
W,H=1280,720
VERSION='painted_tropical_forest_v3'
def rgb(h):
    return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def color(c,h,a=1):
    c.set_source_rgba(*rgb(h),a)
def grad(c,x,y,X,Y,stops):
    g=cairo.LinearGradient(x,y,X,Y)
    for at,col in stops:g.add_color_stop_rgb(at,*rgb(col))
    c.set_source(g)
def path(c,cmd):
    c.new_path()
    for op,*v in cmd:
        if op=='M':c.move_to(*v)
        elif op=='L':c.line_to(*v)
        elif op=='C':c.curve_to(*v)
        elif op=='Q':
            x,y=c.get_current_point();a,b,X,Y=v
            c.curve_to(x+2*(a-x)/3,y+2*(b-y)/3,X+2*(a-X)/3,Y+2*(b-Y)/3,X,Y)
        else:c.close_path()
def fill(c,cmd,col):
    path(c,cmd);color(c,col);c.fill()
def stroke(c,pts,col,w=1,a=1):
    c.new_path();c.move_to(*pts[0])
    for pt in pts[1:]:c.line_to(*pt)
    color(c,col,a);c.set_line_width(w);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);c.stroke()
def ellipse(c,x,y,rx,ry,col,a=1):
    c.save();c.translate(x,y);c.scale(max(.1,rx),max(.1,ry));c.arc(0,0,1,0,math.tau);color(c,col,a);c.fill();c.restore()
def leaf(c,x,y,length,width,angle,base,hi,vein=False):
    c.save();c.translate(x,y);c.rotate(angle)
    path(c,[('M',0,0),('C',-width,-length*.26,-width*.75,-length*.77,0,-length),('C',width*.85,-length*.79,width,-length*.25,0,0),('Z',)])
    grad(c,-width,-length, width,0,[(0,hi),(.48,base),(1,'#24583c')]);c.fill()
    if vein:
        stroke(c,[(0,-1),(0,-length*.87)],hi,.65,.68)
        for k in (.25,.46,.64):
            yy=-length*k
            for sign in (-1,1):stroke(c,[(0,yy),(sign*width*.51,yy-length*.12)],hi,.42,.48)
    c.restore()
def branch(c,x,y,X,Y,w,W,r,light,dark,texture=True):
    dx=X-x;dy=Y-y;span=max(1,math.hypot(dx,dy));nx=-dy/span;ny=dx/span
    mx=(x+X)/2+r.uniform(-span*.12,span*.12);my=(y+Y)/2
    cmd=[('M',x+nx*w,y+ny*w),('Q',mx+nx*w*.65,my+ny*w*.65,X+nx*W,Y+ny*W),('L',X-nx*W,Y-ny*W),('Q',mx-nx*w*.65,my-ny*w*.65,x-nx*w,y-ny*w),('Z',)]
    path(c,cmd);grad(c,x+nx*w,y+ny*w,x-nx*w,y-ny*w,[(0,dark),(.45,light),(.73,light),(1,dark)]);c.fill()
    if texture and w>8:
        for k in range(max(4,int(w*.7))):
            p=r.uniform(-.75,.75);u=r.uniform(0,.25);v=r.uniform(.55,.95)
            path(c,[('M',x+dx*u+nx*w*p,y+dy*u+ny*w*p),('Q',mx+nx*w*p*.65,my+ny*w*p*.65,x+dx*v+nx*W*p,y+dy*v+ny*W*p)])
            color(c,dark,r.uniform(.22,.57));c.set_line_width(r.uniform(.5,2));c.stroke()
def crown(c,x,y,rx,ry,r,far=False):
    # Irregular small leaf masses instead of rows of large repeated ovals.
    palette=['#397c69','#589c80','#80b6a0'] if far else ['#174f35','#24683a','#347e3b','#4b983e','#6bab44','#92c653','#b9d66b']
    for j in range(14 if far else 25):
        a=r.uniform(0,math.tau);u=math.sqrt(r.random());xx=x+math.cos(a)*rx*u;yy=y+math.sin(a)*ry*u
        rad=r.uniform(10,27)*(1.2 if far else 1)
        ellipse(c,xx,yy,rad,rad*r.uniform(.65,1.1),r.choice(palette[:3]),.87)
        for k in range(3 if far else 12):
            lx=xx+r.uniform(-rad,rad);ly=yy+r.uniform(-rad*.75,rad*.75)
            col=r.choice(palette)
            leaf(c,lx,ly,r.uniform(5,14) if far else r.uniform(7,20),r.uniform(2,5),r.uniform(-2.7,2.7),col,palette[-1],not far and k%5==0)
def tree(c,x,y,h,w,r,far=False):
    lean=r.uniform(-.2,.2)*h;X=x+lean;Y=y-h*.78
    light='#7c9e88' if far else r.choice(['#b18a53','#9b7145','#b69a5d'])
    dark='#476e66' if far else '#3b4630'
    branch(c,x,y,X,Y,w,w*.28,r,light,dark,not far)
    for k in range(5):
        u=.37+k*.11;bx=x+lean*u;by=y-h*u;sign=(-1)**k
        ex=bx+sign*h*r.uniform(.18,.35);ey=by-h*r.uniform(.14,.34)
        branch(c,bx,by,ex,ey,w*(.43-.045*k),max(1,w*.065),r,light,dark,not far)
        for j in range(2):
            tx=ex+sign*h*r.uniform(.025,.13);ty=ey-h*r.uniform(.045,.15)
            branch(c,ex,ey,tx,ty,max(1,w*.12),.7,r,light,dark,False)
            crown(c,tx,ty,h*.11,h*.065,r,far)
        crown(c,ex,ey,h*.15,h*.08,r,far)
    crown(c,X,Y-h*.08,h*.18,h*.1,r,far)
    if not far:
        for sign in (-1,1):
            fill(c,[('M',x-sign*w*.55,y-w*1.3),('Q',x+sign*w*.9,y-w*.35,x+sign*w*2.65,y+8),('Q',x+sign*w*.35,y+1,x-sign*w*.55,y+12),('Z',)],dark)
        # climbing vines and individual glossy leaves
        pts=[(x+w*.55+math.sin(k*.67)*w*.42,y-h*.76+k*h*.76/22) for k in range(23)]
        stroke(c,pts,'#446c37',2.4)
        for k,(xx,yy) in enumerate(pts):
            if k%2==0:leaf(c,xx,yy,r.uniform(13,27),r.uniform(5,11),(-1)**k*.8,'#408f42','#a8cf5b',True)
def plant(c,x,y,size,r,flowers=False):
    for j in range(r.randint(5,10)):
        a=(j-4)*.23+r.uniform(-.28,.28);l=size*r.uniform(.55,1.25)
        leaf(c,x+r.uniform(-4,4),y,l,l*r.uniform(.12,.23),a,r.choice(['#23653b','#358643','#589b3e','#77b94c']),'#b7d768',True)
    if flowers:
        for j in range(3):
            xx=x+r.uniform(-size*.4,size*.4);yy=y-r.uniform(size*.3,size*.8)
            stroke(c,[(x,y),(xx,yy)],'#407438',1.3)
            rad=r.uniform(3,7);col=r.choice(['#ef7551','#df4c58','#eac64d','#b379da','#faf0be'])
            for k in range(5):
                a=k*math.tau/5
                ellipse(c,xx+math.cos(a)*rad,yy+math.sin(a)*rad,rad*.72,rad*.68,col)
            ellipse(c,xx,yy,rad*.48,rad*.48,'#f7d764')
def stone(c,x,y,w,h,r):
    p=[('M',x-w,y),('Q',x-w*1.1,y-h*.65,x-w*.55,y-h*.82),('Q',x-w*.1,y-h*1.1,x+w*.45,y-h*.86),('Q',x+w*1.02,y-h*.6,x+w,y),('Z',)]
    path(c,p);grad(c,x,y-h,x,y,[(0,'#b5b99a'),(.5,'#778772'),(1,'#3f5c4d')]);c.fill()
    for k in range(7):
        xx=x+r.uniform(-w*.7,w*.7);yy=y-h*r.uniform(.3,.8)
        ellipse(c,xx,yy,r.uniform(1,4),r.uniform(.6,2),'#a3b763',.8)
def rock_y(x):return 641-.047*x+8*math.sin(x/210)
@lru_cache(maxsize=5)
def background(i):
    r=random.Random(7019+i*331)
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
    grad(c,0,0,0,560,[(0,'#b4d7ba'),(.32,'#c5e6d2'),(.72,'#7baea3'),(1,'#538b79')]);c.paint()
    # Atmospheric perspective: fine blue-green distant trunks, no flat wall.
    for layer in range(2):
        for k in range(11):
            x=k*130+r.uniform(-60,60);y=380+layer*48+r.uniform(-15,20)
            tree(c,x,y,r.uniform(180,310),r.uniform(4,11),r,True)
        g=cairo.LinearGradient(0,30,0,480);g.add_color_stop_rgba(0,.73,.9,.81,.12);g.add_color_stop_rgba(1,.61,.83,.79,.36 if layer==0 else .17);c.set_source(g);c.paint()
    # Middle canopy. Deliberate gaps admit sunlight.
    for x,h,w in [(-15,440,30),(170,415,23),(405,470,24),(665,455,29),(920,425,22),(1190,470,30)]:
        tree(c,x+r.uniform(-32,32),485+r.uniform(-25,22),h,w,r)
    # Forest floor and winding, dry, continuous actor lane.
    path(c,[('M',0,450),('Q',640,425,1280,465),('L',1280,720),('L',0,720),('Z',)])
    grad(c,0,450,0,720,[(0,'#68964f'),(.35,'#86a950'),(1,'#315d35')]);c.fill()
    if i in (1,4):
        # Water is strictly behind the walkable foreground, never under actor feet.
        fill(c,[('M',1280,391),('C',1085,398,910,396,756,456),('C',690,489,895,504,1280,510),('Z',)],'#326d77')
        fill(c,[('M',1280,407),('C',1090,412,950,412,804,458),('C',730,480,942,490,1280,492),('Z',)],'#69b9b5')
        if i==4:
            for x,y,w,h in [(1090,432,92,49),(1000,450,78,35),(1190,441,97,53)]:stone(c,x,y,w,h,r)
            fill(c,[('M',1040,412),('Q',1092,416,1127,413),('L',1135,448),('Q',1092,456,1032,450),('Z',)],'#d4f1e5')
            for k in range(16):
                x=1042+k*5.4;stroke(c,[(x,415),(x-4,434),(x-8,450)],'#9bd8d5',r.uniform(.7,2),.9)
    path(c,[('M',0,575),('C',380,557,800,569,1280,540),('L',1280,702),('C',790,725,350,698,0,720),('Z',)])
    grad(c,0,550,0,720,[(0,'#b68c55'),(.38,'#e3bb7d'),(.75,'#d7a66c'),(1,'#b88958')]);c.fill()
    for k in range(1000):
        x=r.uniform(0,W);y=r.uniform(579,700)
        ellipse(c,x,y,r.uniform(.4,3.7),r.uniform(.35,1.2),r.choice(['#c29963','#f3d09b','#ac8155']),.50)
    if i==1:
        for k in range(33):
            x=k*40
            for row in (-1,0,1):stone(c,x+r.uniform(-6,6),rock_y(x)+row*19,r.uniform(14,23),r.uniform(7,13),r)
    if i==2:
        stone(c,1030,554,122,130,r)
        ellipse(c,1030,532,44,37,'#29372b')
        for k in range(5):branch(c,945+k*38,448,913+k*45,558,8,2,r,'#917044','#4e4c31')
    # Dense vegetation on the far bank only, keep foreground lane clear.
    for k in range(91):
        x=r.uniform(0,W);y=r.uniform(486,559)
        if i==2 and 980<x<1085:continue
        plant(c,x,y,r.uniform(13,51),r,k%7==0)
    # Two naturally shaped large trees frame the view. No repetitive straight pillars.
    tree(c,-8,567,650,53,r);tree(c,1280,555,680,48,r)
    for k in range(42):
        x=r.uniform(0,W);y=r.uniform(700,742);plant(c,x,y,r.uniform(12,43),r,k%6==0)
    for x,y in [(55,556),(180,545),(1160,548),(1235,554)]:
        stone(c,x,y,r.uniform(25,55),r.uniform(20,35),r)
        plant(c,x-15,y,r.uniform(34,64),r,True)
    # Sunlight through canopy gaps, translucent soft shafts.
    for k in range(4):
        x=220+k*142
        path(c,[('M',x,-30),('L',x+26,-30),('L',x+320,530),('L',x+210,530),('Z',)])
        g=cairo.LinearGradient(x,0,x+260,530);g.add_color_stop_rgba(0,1,.97,.67,.20);g.add_color_stop_rgba(1,1,.94,.64,0);c.set_source(g);c.fill()
    s.flush();return s
def jungle_world(i,t,zoom=1.):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
    c.translate(640*(1-zoom),440*(1-zoom));c.scale(zoom,zoom)
    c.set_source_surface(background(i),0,0);c.get_source().set_extend(cairo.EXTEND_PAD);c.paint()
    if i in (1,4):
        for k in range(16):
            x=865+(k*73+t*13)%405;y=459+((k*11)%26)
            stroke(c,[(x,y),(x+9,y-.7),(x+19,y)],'#d0f3db',.9,.38)
    # Subtle animated motes and moving foliage along far edges, not over actors.
    for k in range(12):
        x=80+k*101+9*math.sin(t*.75+k);y=190+80*math.sin(k*2.1+t*.24)
        ellipse(c,x,y,1.2,1.1,'#fff3b4',.2+.22*math.sin(t+k)**2)
    for k in range(8):
        x=45+k*168;plant(c,x,724,16+3*math.sin(t*1.6+k),random.Random(200+k),False)
    return s,c
if __name__=='__main__':
    import sys
    from pathlib import Path
    root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
    for i in range(5):
        s,c=jungle_world(i,2.4);s.write_to_png(str(root/f'forest-{i}.png'))
        assert s.get_width()==1280 and s.get_height()==720
    print('All five procedural forest locations rendered:',VERSION)
