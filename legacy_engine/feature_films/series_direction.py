"""Cue-directed series episodes: keep the proven V6 animal and original human rigs."""
import math
import daily_comedy as daily
import cue_direction as direction
import andare_direction as ad
from motion import ease,pose
from stage import reach
from animate import ell,shape,line
from pathlib import Path
def configure(story,kind):
    if kind=='jungle':
        direction.JUNGLE={i:[tuple(e) for e in sc['motion']] for i,sc in enumerate(story['scenes'])}
        direction.JUNGLE_START={i:sc.get('starts',{}) for i,sc in enumerate(story['scenes'])}
        return
    direction.HUMAN={i:{n:(tuple(v[0]),[(j,tuple(pt)) for j,pt in v[1]]) for n,v in sc.get('motion',{}).items()} for i,sc in enumerate(story['scenes'])}
    ad.BEATS={}
    ad.install()
    original=daily.fact_visual
    original_people=daily.people
    original_draw=daily.heritage.draw
    def sugar_state(sc,t,cues):
        cfg=sc.get('sugar')
        if not cfg:return None
        x,y=cfg['at'];amount=cfg.get('amount',1.)
        eat=cfg.get('eat')
        if eat:
            lo,hi=cues[eat[0]]['start'],cues[eat[1]]['end']
            amount*=1-.92*max(0,min(1,(t-lo)/max(.1,hi-lo)))
        return x,y,amount
    def visual(c,sc,t,cues):
        a=original(c,sc,t,cues)
        data=sugar_state(sc,t,cues)
        if data:
            x,y,n=data
            shape(c,[('M',x-160,y-30),('L',x+145,y-30),('L',x+185,y+27),('L',x-190,y+27),('Z',)],'#b18a4f','#805c37',2)
            for j in range(9):line(c,[(x-165-j*3,y-24+j*6),(x+149+j*4,y-24+j*6)],'#e5c88c',1.3)
            for j in range(int(240*n)):
                ell(c,x+((j*73)%250-125),y+((j*31)%34-19),3.8,1.9,['#fff5d8','#f2e1b7','#fffaf0'][j%3])
        return a
    def people(sc,t,cues):
        ps=original_people(sc,t,cues)
        cfg=sc.get('sugar',{})
        if not cfg.get('eat'):return ps
        start,end=cfg['eat'];lo,hi=cues[start]['start'],cues[end]['end']
        if not lo<=t<hi:return ps
        for role,phase_shift in [('andare',0),('son',.4)]:
            p=ps.get(role)
            if not p or p.get('motion') in ('walk','turn','pivot','depth_walk'):continue
            u=t-lo;w=ease(t,lo,lo+.45)*(1-ease(t,hi-.45,hi));phase=(u*.85+phase_shift)%1
            # Bend over the actual mat. Preserve anatomy and feet; animate hands from scoop to mouth.
            q=pose(p['x'],p['y'],p['yaw'],p['look'],t,bend=.95*w)
            for key in ('hip','shoulder','neck','head','arms','legs','feet','hands','lean','bend','tilt','ik_error'):
                p[key]=q[key]
            sign=1 if p['view']=='right' else -1
            hx,hy=p['head'];sx,sy=p['shoulder'];hand=1 if sign==1 else 0
            mix=.5-.5*math.cos(phase*math.tau)
            goal=(sx+sign*30*(1-mix)+(hx-sx+sign*12)*mix,sy+65*(1-mix)+(hy-sy+22)*mix)
            reach(p,hand,goal,w);p['hand_poses']={hand:'grip' if mix<.8 else 'open'}
            p['sugar_hand']=hand if .2<phase<.7 else None
            if not any(c['speaker']==role and c['start']<=t<c['end'] for c in cues):
                p['mouth']=.25*w*mix
        return ps
    def draw(c,p,role):
        original_draw(c,p,role)
        hand=p.get('sugar_hand')
        if hand is not None:
            x,y=p['hands'][hand]
            for j in range(5):ell(c,x+(j%3-1)*3,y-3-j%2*3,1.6,1.5,'#fff5dc')
    daily.fact_visual=visual
    daily.people=people
    daily.heritage.draw=draw
def human_frame(sc,t,cues,genre):
    # Props and shared actions must remain in view.
    if sc.get('sugar') or sc.get('visual'):return daily.draw(sc,t,cues,genre)
    return ad.frame(sc,t,cues,genre)
def validate(story,kind):
    assert story.get('series_approved') is True
    assert 5<=len(story['scenes'])<=12
    assert len({r['en'] for s in story['scenes'] for r in s['rows']})==sum(len(s['rows']) for s in story['scenes'])
    assert all(r['si'].strip() and any('\u0d80'<=c<='\u0dff' for c in r['si']) for s in story['scenes'] for r in s['rows'])
    if kind=='andare':
        assert story['story_type']=='traditional_folktale' and story.get('sources') and story.get('folk_key')
        for s in story['scenes']:
            assert all(role in s['cast'] for role in s.get('motion',{}))
            assert all(j<len(s['rows']) and j>=0 for v in s.get('motion',{}).values() for j,_ in v[1])
            if s.get('sugar',{}).get('eat'):
                a,b=s['sugar']['eat'];assert 0<=a<b<len(s['rows'])
    else:
        assert story['category']=='animal'
        for s in story['scenes']:
            roles={a[0] for a in s['actors']}
            assert set(s.get('starts',{}))<=roles
            assert all(0<=e[0]<len(s['rows']) and e[1] in roles for e in s['motion'])
            assert all(a[1] in ('hare','parrot','deer','lion','boar','monkey','elephant','snake','tiger','bear','crocodile','peacock') for a in s['actors'])
def verify_human(story,local):
    count=0
    for i,sc in enumerate(story['scenes']):
        qs=local[i]
        for role,(_,events) in direction.HUMAN[i].items():
            for j,point in events:
                lo,hi=direction.window(qs[j])
                p=daily.people(sc,lo,qs)[role];q=daily.people(sc,hi+.01,qs)[role]
                assert math.dist((p['x'],p['y']),(q['x'],q['y']))>12,(i,role,j,'missing movement')
                count+=1
        if sc.get('sugar',{}).get('eat'):
            a,b=sc['sugar']['eat'];t=(qs[a]['start']+qs[b]['end'])/2
            poses=daily.people(sc,t,qs)
            assert all(role in poses and 'sugar_hand' in poses[role] for role in ('andare','son'))
            count+=2
    assert count>0
    print('Verified human blocking and prop actions:',count,flush=True)
    return count
