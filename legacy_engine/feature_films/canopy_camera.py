"""Aerial flight and landing using the detailed procedural landscape."""
import math
from aerial_landscape import panorama,perch
from animal_rigs import draw_animal
def canopy(t,progress,view='right',landing=False,mouth=0,pov=False):
 q=max(0,min(1,progress));s,c=panorama(t,q,view)
 if pov:s.flush();return s
 sign=1 if view=='right' else -1
 # Fly above the nearest crowns. Start and land in the actual direction of travel.
 if landing:
  u=q*q*(3-2*q);x0=150 if sign==1 else 1130;dest=920 if sign==1 else 360
  x=x0+(dest-x0)*u;y=180+235*u-75*math.sin(math.pi*q)
  perch(c,dest,415,1.25,t)
  v=75*min(1,max(0,(1-q)*10))
 else:
  x=150+980*q if sign==1 else 1130-980*q;y=135+15*math.sin(t*3);v=75
 draw_animal(c,'parrot',x,y,t,1.25,v,mouth,view)
 s.flush();return s
