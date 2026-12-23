"""Automatically render one validated, unused folklore or animal series episode."""
import asyncio,json,math,os,subprocess,hashlib,wave
from pathlib import Path
import numpy as np
import cairo
from PIL import Image,ImageDraw,ImageFont,features
import world_tumbling_hare as h
import sinhala_dub
import daily_comedy as daily
import andare_blocking
import cue_direction as direction
import canopy_camera
_original_plan=andare_blocking.plan
andare_blocking.plan=lambda *args:direction.human_plan(_original_plan,*args)
from jungle_animals import hop_travel,shape,line,ell
from painted_forest import jungle_world,rock_y
from animal_rigs import draw_animal
from rabbit_rig import rabbit
from wildlife_rigs import draw_rear
MODE=os.environ['FEATURE_KIND']
STORY=json.loads(Path(os.environ.get('FEATURE_STORY_PATH','feature_stories.json')).read_text(encoding='utf-8'))[MODE]
import cinematic_color as color
import series_branding as branding
import series_direction as series
series.validate(STORY,MODE)
series.configure(STORY,MODE)
if MODE=='andare':color.install_village_light()
OUT=Path('feature_output');OUT.mkdir(exist_ok=True)
a=h.a;a.OUT=OUT
FPS=30
scenes=STORY['scenes']
assert len(scenes)>=5
if MODE=='andare':
 import andare_direction
 for i,sc in enumerate(scenes):
  sc['_feature_scene']=i
  if 'route' not in sc:
   sc['facing']={n:('right' if x<sum(sc['positions'])/len(sc['positions']) else 'left') for n,x in zip(sc['cast'],sc['positions'])}
   if sc['rows'][0]['n']=='narrator' and sc['env'] in ('road_side','well','field','mud_house'):
    if 'andare' in sc['cast']:sc['entrance']='andare';sc['walk_distance']=125
 daily.validate(STORY);daily.OUT=OUT;daily.configure(STORY)
a.OUT=OUT
a.STORY=[(str(i),[(r['n'],r['en'],r['si']) for r in sc['rows']]) for i,sc in enumerate(scenes)]
a.LAUGH_BEATS={}
a.SI_ACTIONS={r['en']:r['act'] for sc in scenes for r in sc['rows']}
duration,cues,bounds=asyncio.run(sinhala_dub.audio(a))
assert len(bounds)==len(scenes) and duration>=90, ('Actual speech duration too short',duration)
assert [(q['speaker'],q['si']) for q in cues]==[(r['n'],r['si']) for sc in scenes for r in sc['rows']]
assert all(q['backend']=='voice-studio-v4-piper' and q['language']=='si-LK' and q['end']>q['start'] for q in cues)
local=[[dict(q,start=q['start']-lo,end=q['end']-lo) for q in cues if q['scene']==name] for name,lo,hi in bounds]
if MODE=='andare':
 motion_checks=series.verify_human(STORY,local)
else:
 motion_checks=direction.verify_jungle(scenes,local)
assert motion_checks>0
ENV={'clearing':0,'burrow':2,'river':1,'ridge':3,'grove':4}
def jungle(i,t,span,qs):
 sc=scenes[i];env=ENV[sc['env']]
 # Fit dialogue shots to the group, leaving travel and river scenes wide.
 active=next((q for q in qs if q['start']<=t<q['end']),None)
 rows=sc['actors'];entries=[]
 # A slow push-in keeps feet and perches in frame. Subtitles are drawn afterwards.
 xs=[a[2] for a in rows]+[a[0] for a in sc.get('starts',{}).values()]+[a[2] for a in sc.get('motion',[])]
 safe=env!=1 and all(130<=x<=1150 for x in xs)
 zcam=1.
 if safe:
  phase=min(1.,max(0.,t/max(.01,span)))
  zcam=1+.05*phase*phase*(3-2*phase)
 s,c=jungle_world(env,t,zcam)
 color.light(c,sc['env'],t,jungle=True)
 # Perches belong to the scene, never appear below a flying bird.
 for px,py in sc.get('perches',[]):
  bird=next((r for r in rows if r[1]=='parrot'),None)
  if bird:canopy_camera.perch(c,px,py,bird[4]*.76,t)
 poses={r[0]:direction.animal_pose(i,r,t,qs) for r in rows}
 for actor in rows:
  role,species,x,y,z=actor
  xx,yy,v,q,face,moving=poses[role]
  other=[r for r in rows if r[0]!=role]
  target=next((poses[r[0]][0] for r in other if active and r[0]==active['speaker']),sum(poses[r[0]][0] for r in other)/len(other))
  if not moving:
   # Keep body direction stable throughout a conversation; eyes and mouth act in place.
   if species=='parrot':
    ground=[r for r in other if r[1]!='parrot']
    target=sum(poses[r[0]][0] for r in ground)/max(1,len(ground))
   else:
    ground=[r for r in other if r[1]!='parrot'] or other
    target=sum(poses[r[0]][0] for r in ground)/max(1,len(ground))
   face='right' if target>xx else 'left'
  if env==1 and species!='parrot':yy=rock_y(xx)
  # Preserve relative animal sizes: hare smaller than deer; elephant visibly largest.
  z*=.76*({'hare':.83,'elephant':1.42,'deer':1.02,'parrot':1.0}.get(species,1.0))
  if species=='parrot' and (xx<-110 or xx>1390):continue
  m=h.say(qs,role,t)
  assert m==0 or (active and active['speaker']==role)
  entries.append((yy,role,species,xx,z,v,m,face,q))
 for yy,role,species,xx,z,v,m,face,q in sorted(entries,key=lambda u:u[0]):
  if species=='hare':
   listener=active and active['speaker']!=role and active['speaker'] in poses
   dy=poses[active['speaker']][1]-yy if listener else 0
   weight=min(1.,(t-active['start'])*5,(active['end']-t)*5) if listener else 0.
   tilt=max(-.22,min(.12,dy/1550))*weight if not v else 0
   rabbit(c,xx,yy,t,z,v,m,face,q=q,focus=(.68+.11*math.sin(t*3),tilt))
  else:draw_animal(c,species,xx,yy,t,z,v,m,face)
 s.flush()
 return h.sub.compose(s,t,qs)
def render(i,t):
 _,lo,hi=bounds[i]
 if MODE=='andare':surface=series.human_frame(scenes[i],t,local[i],STORY['genre'])
 else:surface=jungle(i,t,hi-lo,local[i])
 # Burn ownership into every story frame, away from subtitles and upper-right CTA.
 c=cairo.Context(surface)
 c.select_font_face('Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
 c.set_font_size(21)
 mark='REAL CARTOON'
 ext=c.text_extents(mark)
 x=28 if int((lo+t)//24)%2==0 else 1280-ext[2]-28
 y=34 if x==28 else 112
 c.move_to(x-ext[0],y)
 c.text_path(mark)
 c.set_source_rgba(0,0,0,.36);c.set_line_width(2);c.stroke_preserve()
 c.set_source_rgba(1,1,1,.48);c.fill()
 surface.flush()
 return surface
if os.environ.get('FEATURE_MOTION_SAMPLE')=='1':
 picks=[]
 for i,sc in enumerate(scenes):
  js={min(1,len(sc['rows'])-1)}
  if MODE=='andare':
   js.update(j for v in sc.get('motion',{}).values() for j,_ in v[1])
   if sc.get('sugar',{}).get('eat'):js.update(sc['sugar']['eat'])
  else:js.update(e[0] for e in sc['motion'])
  picks.extend((i,j) for j in sorted(js))
 if os.environ.get('SERIES_SHORT_SAMPLE')=='1':
  # Complete spoken lines: opening motion, a dialogue shot, then a second location.
  picks=[(0,0),(0,1),(1,0)]
 parts=[]
 for k,(i,j) in enumerate(picks):
  cue=local[i][j];lo=cue['start'];span=cue['end']-lo;frames=math.ceil(span*24)
  silent=OUT/f'motion_{k}.mp4'
  proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate','24','-i','-','-vf','scale=1280:720,setsar=1,'+color.GRADE,'-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
  for f in range(frames):
   surface=render(i,lo+f/24);surface.flush();data=bytes(surface.get_data());assert proc.stdin.write(data)==len(data)
  proc.stdin.close();assert proc.wait()==0
  clip=OUT/f'sample_{k}.mp4'
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(silent),'-ss',str(bounds[i][1]+lo),'-i',str(OUT/'dialogue.wav'),'-map','0:v','-map','1:a','-t',str(frames/24),'-c:v','copy','-c:a','aac','-b:a','64k',str(clip)],check=True)
  parts.append(clip)
 parts=branding.preview(OUT,parts,color.GRADE)
 (OUT/'sample_concat.txt').write_text(''.join("file '"+p.name+"'\n" for p in parts))
 dst=OUT/'series-review.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'sample_concat.txt'),'-c','copy','-movflags','+faststart',str(dst)],check=True)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dst),'-f','null','-'],check=True)
 from finalize_series import thumbnail
 thumbnail(OUT,STORY,MODE,scenes,local)
 raise SystemExit(0)

# Before expensive render, test every scene and every dialogue speaker at actual cue midpoint.
checks=0
for i,qs in enumerate(local):
 for q in qs:
  t=(q['start']+q['end'])/2
  s=render(i,t);s.flush()
  assert (s.get_width(),s.get_height())==(1280,720)
  assert len(s.get_data())==1280*720*4
  checks+=1
 s=render(i,min(2,bounds[i][2]-bounds[i][1]));s.write_to_png(str(OUT/f'scene_{i+1:02}.png'))
 # Save start/mid/end of a narrated departure for visible motion review.
 for j in (0,len(qs)-1):
  q=qs[j]
  for k,f in enumerate((.12,.50,.88)):
   render(i,q['start']+(q['end']-q['start'])*f).write_to_png(str(OUT/f'action_{i+1:02}_{j}_{k}.png'))
 print('Scene checks',i+1,len(qs),flush=True)
# Render individual scene chunks with exact integer frame boundaries; no lost dialogue.
clips=[]
for i,(_,lo,hi) in enumerate(bounds):
 first=round(lo*FPS);last=round(hi*FPS) if i+1<len(bounds) else round(duration*FPS)
 if i==0:first=0
 if i+1<len(bounds):last=round(bounds[i+1][1]*FPS)
 dst=OUT/f'chunk_{i:02}.mp4'
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(dst)],stdin=subprocess.PIPE)
 try:
  for j in range(first,last):
   s=render(i,max(0,j/FPS-lo));s.flush()
   data=bytes(s.get_data());assert len(data)==1280*720*4
   assert proc.stdin.write(data)==len(data)
  proc.stdin.close();assert proc.wait()==0
 except BaseException:
  proc.kill();proc.wait();raise
 clips.append(dst)
 print('Rendered scene',i+1,'/',len(bounds),'frames',last-first,flush=True)
clips,branded_audio=branding.full(OUT,clips,bounds,cues,FPS)
duration+=branding.TOTAL
(OUT/'concat.txt').write_text(''.join("file '"+p.name+"'\n" for p in clips))
# Existing drawing engine is 720p. Encode an explicitly labelled 2160p upscale.
video=OUT/(STORY['id']+'.mp4')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'concat.txt'),'-i',str(branded_audio),'-vf',color.GRADE+',scale=3840:2160:flags=lanczos,setsar=1,setdar=16/9','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-maxrate','13M','-bufsize','26M','-pix_fmt','yuv420p','-aspect','16:9','-c:a','aac','-b:a','192k','-map','0:v','-map','1:a','-movflags','+faststart',str(video)],check=True)
from finalize_series import finish
finish(OUT,STORY,MODE,motion_checks,checks,scenes,local)
# Separate small mobile MP4, same full story and explicit square pixels.
mobile=OUT/(MODE+'-mobile.mp4')
kbps=max(90,min(400,int(19_000_000*8/duration/1000)-52))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(video),'-vf','scale=640:360:flags=lanczos,setsar=1,setdar=16/9','-r','24','-c:v','libx264','-preset','fast','-b:v',str(kbps)+'k','-maxrate',str(kbps)+'k','-bufsize',str(kbps*2)+'k','-pix_fmt','yuv420p','-aspect','16:9','-c:a','aac','-b:a','48k','-ac','1','-movflags','+faststart',str(mobile)],check=True)
import av
with av.open(str(mobile)) as media:
 assert media.streams.video[0].width==640 and media.streams.video[0].height==360
 assert abs(media.duration/av.time_base-duration)<1 and len(media.streams.audio)>0
 assert media.streams.video[0].sample_aspect_ratio==1
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(mobile),'-f','null','-'],check=True)
