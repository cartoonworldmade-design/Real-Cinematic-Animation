"""Preserve the existing 2D artwork and fix joint shape, safe poses and painter order."""
import math,copy,inspect,textwrap
import cairo
import andare_adult as adult
import cast_vector_v3 as cast
from motion import ik
from vivid_theme import shade

def unit(a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];n=max(.0001,math.hypot(dx,dy))
 return dx/n,dy/n
def at(a,b,u):return tuple(x+(y-x)*u for x,y in zip(a,b))
def off(a,n,d):return (a[0]+n[0]*d,a[1]+n[1]*d)
def limb(c,r,k,e,widths,col):
 # Rounded deltoid, tapered muscle, rounded elbow and narrow wrist.
 u=unit(r,k);v=unit(k,e);n=(-u[1],u[0]);m=(-v[1],v[0])
 j=(n[0]+m[0],n[1]+m[1]);length=max(.1,math.hypot(*j));j=(j[0]/length,j[1]/length)
 w0,w1,w2=widths
 w0*=1.08;w1*=.82;w2*=.82
 a=off(r,n,w0*.78);b=off(at(r,k,.32),n,w0*1.02);d=off(k,j,w1)
 f=off(at(k,e,.38),m,w1*.96);g=off(e,m,w2)
 aa=off(r,n,-w0*.78);bb=off(at(r,k,.35),n,-w0*.96);dd=off(k,j,-w1);ff=off(at(k,e,.40),m,-w1*.86);gg=off(e,m,-w2)
 ops=[('M',*a),('Q',*b,*off(at(r,k,.57),n,w0*.83)),('Q',*d,*f),('Q',*off(at(k,e,.76),m,w2*1.15),*g),('L',*gg),('Q',*off(at(k,e,.74),m,-w2*1.15),*ff),('Q',*dd,*off(at(r,k,.56),n,-w0*.78)),('Q',*bb,*aa),('Q',*off(r,u,-w0*.22),*a),('Z',)]
 adult.sh(c,ops,col,adult.INK,.90)
 c.save();adult.path(c,ops);c.clip()
 # Soft inner muscle shadow follows the bent limb, never a straight stick.
 adult.sh(c,[('M',*aa),('Q',*bb,*dd),('Q',*ff,*gg),('L',*e),('Q',*off(at(k,e,.4),m,-w1*.35),*off(k,j,-w1*.40)),('Q',*off(at(r,k,.4),n,-w0*.35),*r),('Z',)],shade(col,.82),None)
 adult.sh(c,[('M',*off(at(r,k,.18),n,w0*.38)),('Q',*off(at(r,k,.45),n,w0*.52),*off(at(r,k,.75),n,w1*.33))],None,shade(col,1.10),1.25)
 c.restore()

def clearance(a,b,head,rx=35,ry=29):
 # Minimum elliptical clearance along the bone, allowing no forehead/eye crossing.
 return min(((x-head[0])/rx)**2+((y-head[1])/ry)**2 for x,y in (at(a,b,i/20) for i in range(21)))
def safe_pose(p):
 p=copy.deepcopy(p);hx,hy=p['head'];view=p['view'];side=view in ('left','right')
 for i,arm in enumerate(p['arms']):
  r,k,e=arm['root'],arm['joint'],arm['end']
  # No change to relaxed or walking arms, except if they truly intersect head.
  if min(clearance(r,k,(hx,hy)),clearance(k,e,(hx,hy)))>=1:continue
  sign=-1 if (e[0]<hx or (abs(e[0]-hx)<4 and i==0)) else 1
  # Route raised hand around the temple; never drive a wrist through the head.
  best=None
  for dx in (44,50,58,66):
   for dy in (0,8,-8,16,25,34):
    target=(hx+sign*dx,hy+dy)
    for prefer in ((sign,.4),(sign,1),(sign,-1),(-sign,1)):
     elbow,end,err=ik(r,target,38,38,prefer)
     score=min(clearance(r,elbow,(hx,hy)),clearance(elbow,end,(hx,hy)))
     cost=math.dist(e,end)+max(0,1.03-score)*350
     if best is None or cost<best[0]:best=(cost,score,elbow,end)
  if best and best[1]>=1:
   _,_,k,e=best
  else:
   k,e,_=ik(r,(r[0]+sign*24,r[1]+48),38,38,(sign,.35))
  arm.update(joint=k,end=e);p['hands'][i]=e
 return p

def rebuild(fn,module,kind):
 src=textwrap.dedent(inspect.getsource(fn))
 if kind=='andare':
  old="if side or back:arm(far)\n    else:arm(0);arm(1)"
  new="if side or back:arm(far)\n    else:\n        for i in (0,1):\n            if i not in foreground:arm(i)"
  tail="""if side or back:arm(near)
    else:
        # Hands are redrawn over clothing when the gesture overlaps the torso.
        for i in (0,1):
            a=p['arms'][i];hand(c,a['end'],a['joint'],1 if i==0 else -1,p.get('hand_poses',{}).get(i,'relaxed'),SKIN)"""
  end="""if side or back:arm(near)
    else:
        for i in foreground:arm(i)"""
  src=src.replace("w=26 if side else 35","w=29 if side else 38")
 else:
  old="if side or back:arm(far)\n    else:arm(0);arm(1)"
  new="if side or back:arm(far)\n    else:\n        for i in (0,1):\n            if i not in foreground:arm(i)"
  tail="if side or back:arm(near)\n    else:arm(0,True);arm(1,True)"
  end="if side or back:arm(near)\n    else:\n        for i in foreground:arm(i)"
  src=src.replace("w=(25 if side else 35)*build","w=(27 if side else 37)*build")
 assert old in src and tail in src,kind
 src=src.replace(old,"foreground=[i for i,a in enumerate(p['arms']) if abs(a['end'][0]-p['shoulder'][0])<36 and a['end'][1]<p['shoulder'][1]+70]\n    "+new).replace(tail,end)
 # Original face is preserved. Slightly reduce oversized adult heads around their own anchor.
 if kind=='andare':
  src=src.replace("reference_face(c,p);c.restore()","c.save();c.translate(*p['head']);c.scale(.92,.92);c.translate(-p['head'][0],-p['head'][1]);reference_face(c,p);c.restore();c.restore()")
 else:
  src=src.replace("head(c,p,role,S,D,H,age,female);c.restore()","c.save();c.translate(*p['head']);q=.94 if age!='child' else 1.;c.scale(q,q);c.translate(-p['head'][0],-p['head'][1]);head(c,p,role,S,D,H,age,female);c.restore();c.restore()")
 ns=module.__dict__;exec(compile(src, '<2d-body-repair-'+kind+'>','exec'),ns)
 return ns['draw']
_installed=False
def install():
 global _installed
 if _installed:return
 adult.limb=cast.limb=limb
 a=rebuild(adult.draw,adult,'andare');b=rebuild(cast.draw,cast,'cast')
 adult.draw=lambda c,p:a(c,safe_pose(p))
 cast.draw=lambda c,p,role:b(c,safe_pose(p),role)
 _installed=True
