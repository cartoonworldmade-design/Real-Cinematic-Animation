"""Check every encoded stream and produce original cast thumbnail and publishing metadata."""
import os,json,hashlib,subprocess,math
from pathlib import Path
import av
from PIL import Image,ImageDraw,ImageFont
import daily_comedy as daily
from painted_forest import jungle_world
from animal_rigs import draw_animal
from rabbit_rig import rabbit
def save(root,name,value):
    (root/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def title_fit(d,label,fontfile,start,maxwidth,language=None):
    for size in range(start,18,-2):
        f=ImageFont.truetype(fontfile,size,layout_engine=ImageFont.Layout.RAQM)
        if d.textlength(label,font=f,language=language)<=maxwidth:return f
    return ImageFont.truetype(fontfile,18,layout_engine=ImageFont.Layout.RAQM)
def thumbnail(root,story,kind,scenes,local):
    i=story['thumbnail_scene'];assert 0<=i<len(scenes);sc=scenes[i]
    if kind=='andare':
        surface=daily.poster_scene(sc,1,local[i])
        assert surface is not None,'Poster requires actual story characters'
    else:
        env={'clearing':0,'burrow':2,'river':1,'ridge':3,'grove':4}[sc['env']]
        surface,c=jungle_world(env,2.8)
        from cinematic_color import light
        light(c,sc['env'],2.8,jungle=True)
        actors=sc['actors'];xs=[260,640,1020] if len(actors)==3 else [350,930]
        assert len(actors) in (2,3)
        for j,(role,species,x,y,z) in enumerate(actors):
            xx=xs[j];face='right' if xx<640 else 'left'
            if species=='hare':rabbit(c,xx,655,2.8,1.9,0,.2,face,q=0)
            elif species=='parrot':draw_animal(c,species,xx,290,2.8,1.7,60,0,face)
            else:draw_animal(c,species,xx,660,2.8,1.65,0,.2,face)
    surface.flush();surface.write_to_png(str(root/'thumbnail_source.png'))
    im=Image.open(root/'thumbnail_source.png').convert('RGB');d=ImageDraw.Draw(im,'RGBA')
    for y in range(186):d.line((0,y,1280,y),fill=(12,25,20,int(225*(1-y/186)**.9)))
    eng=story['english_title']
    f=title_fit(d,eng,'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',67,1180)
    d.text((640,58),eng,font=f,anchor='mm',fill='#ffe578',stroke_width=3,stroke_fill='#102217')
    si=story['title']
    f=title_fit(d,si,os.environ['CARTOON_SINHALA_FONT'],42,1180,'si')
    d.text((640,130),si,font=f,anchor='mm',fill='#ffffff',stroke_width=2,stroke_fill='#142b20',language='si')
    im.save(root/'thumbnail.jpg',quality=93,optimize=True)
    from thumbnail_polish import polish
    polish(root/'thumbnail.jpg',root/'thumbnail.jpg')
    assert (root/'thumbnail.jpg').stat().st_size<=2*1024*1024
def finish(root,story,kind,motion_checks,checks,scenes,local):
    root=Path(root);video=root/(story['id']+'.mp4')
    cues=json.loads((root/'cues.json').read_text(encoding='utf-8'))
    rows=[r for sc in story['scenes'] for r in sc['rows']]
    assert [(q['speaker'],q['si']) for q in cues]==[(r['n'],r['si']) for r in rows]
    assert all(q['backend']=='voice-studio-v4-piper' and q['language']=='si-LK' and q['end']>q['start'] for q in cues)
    assert checks==len(cues) and motion_checks>0
    with av.open(str(video)) as media:
        stream=media.streams.video[0];audio=media.streams.audio[0]
        assert (stream.width,stream.height)==(3840,2160) and stream.average_rate==30 and stream.sample_aspect_ratio==1
        duration=stream.frames/30
        assert duration>=90 and audio.duration is not None
        assert abs(float(audio.duration*audio.time_base)-duration)<1.
        assert abs(max(q['end'] for q in cues)-duration)<3.
        frames=stream.frames
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True,timeout=1200)
    thumbnail(root,story,kind,scenes,local)
    # Canonical text-only digest for channel-wide script duplicate checks.
    import unicodedata
    canonical=[(r['n'],unicodedata.normalize('NFC',r['si']).strip()) for r in rows]
    digest=hashlib.sha256(json.dumps(canonical,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    desc=story['title']+' — '+('ප්‍රචලිත ශ්‍රී ලාංකික ජනකතාවක් ඇසුරෙන් අලුතින් ලියූ සිංහල දෙබස් සහිත කාටූන් නිර්මාණයක්.' if kind=='andare' else 'මුල් සිංහල සත්ත්ව කාටූන් කතාවක්.')
    desc+='\n\n🎬 Real Cartoon\n\nදිනපතා අලුත් සිංහල කාටූන් සඳහා අපේ නාලිකාව Subscribe කරන්න.\n\n#RealCartoon #SinhalaCartoon #CartoonWorld'
    if kind=='andare':
        desc+='\n\nRealCartoonFolk:'+story['folk_key']+'\nජනකතා මූලාශ්‍ර:\n'+'\n'.join(story['sources'])
    save(root,'thumbnail_manifest.json',dict(story_id=story['id'],style='original_cast_poster',version='story_frame_title_v3',sha256=hashlib.sha256((root/'thumbnail.jpg').read_bytes()).hexdigest()))
    save(root,'youtube_metadata.json',dict(story_id=story['id'],title=story['title']+' | 4K Cartoon | Real Cartoon',description=desc,tags=['Sinhala cartoon','Real Cartoon','සිංහල කාටූන්','Andare' if kind=='andare' else 'Animal cartoon'],audience='kids',script_sha256=digest,genre_kind='andare' if kind=='andare' else 'animal'))
    save(root,'verification.json',dict(id=story['id'],duration=duration,scenes=len(scenes),lines=len(cues),video=video.name,dialogue_language='si-LK',subtitle_style='verified_sinhala_unicode_v3',character_renderer='heritage_v2' if kind=='andare' else 'original_articulated_animals',speaker_acting_checks=checks,motion_checks=motion_checks,stream_verification=dict(audio=True,frames=frames,width=3840,height=2160),resolution='2160p upscale from 720p',automatic_technical_review=True,color_theme='painted_tropical_forest_v3' if kind=='jungle' else 'tropical_cinematic_v2',visual_quality_not_guaranteed=True,script_sha256=digest,story_type=story['story_type'],sources=story.get('sources',[]),folk_key=story.get('folk_key')))
    print('Verified complete video, thumbnail, audio and scene cues',story['id'],duration,flush=True)
