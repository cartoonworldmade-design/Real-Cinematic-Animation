"""Reusable timeline, independent of character and environment artwork."""
import json, math
from dataclasses import dataclass
@dataclass
class Pose:
    x: float
    y: float
    joints: dict
    expression: str
    speech: str
def load(path):
    with open(path,encoding="utf-8") as f: story=json.load(f)
    assert story["scenes"], "At least one scene required"
    for s in story["scenes"]:
        assert s["duration"]>0 and s["background"]
        for a in s["actors"]:
            assert a["artwork"] and a["motion"] in ("idle","walk","run","wave","talk","sit","reach")
    return story
def pose(actor,t):
    action=actor["motion"]
    speed={"walk":85,"run":180}.get(action,0)
    p=t*math.tau*({"run":2.4,"walk":1.25}.get(action,0.6))
    s=math.sin(p)
    joints={"hip":0,"head":2*math.sin(p*.5),"left_shoulder":0,"right_shoulder":0,"left_elbow":0,"right_elbow":0,"left_hip":0,"right_hip":0,"left_knee":0,"right_knee":0}
    if speed:
        joints.update(left_shoulder=-24*s,right_shoulder=24*s,left_hip=30*s,right_hip=-30*s,left_knee=45*max(0,-s),right_knee=45*max(0,s))
    elif action=="wave":
        joints.update(right_shoulder=-110,right_elbow=35+25*s)
    elif action=="reach":
        joints.update(right_shoulder=-75,right_elbow=15)
    elif action=="sit":
        joints.update(left_hip=85,right_hip=85,left_knee=90,right_knee=90)
    elif action=="talk":
        joints.update(right_shoulder=-12+8*s,right_elbow=20+10*s)
    return Pose(actor.get("x",200)+speed*t,actor.get("y",200)+(3*math.cos(2*p) if speed else 0),joints,actor.get("expression","neutral"),actor.get("speech",""))
