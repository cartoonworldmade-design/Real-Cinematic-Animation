import math,subprocess
import cairocffi as cairo
from human_skeleton import solve,action
from human import limb,shade
from human_direction import State,advance,blend_pose,view_weights
from motion import ik
W,H=960,540
names=['walk','turn','walk','run','stop','wave','sit','stand','reach','grasp','jump','bend','walk']
state=State(x=-155)
previous={}
heading=0
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pixel_format','bgr0','-video_size',f'{W}x{H}','-framerate','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','Human-Actions.mp4'],stdin=subprocess.PIPE)
def draw(c,b,heading):
    def end(k):return b[k][1]
    def start(k):return b[k][0]
    skin=(.76,.48,.31);shirt=(.19,.49,.53);pants=(.19,.25,.34)
    for side in ('R','L'):
        limb(c,[start(side+'_thigh'),end(side+'_thigh'),end(side+'_shin')],(14,9,6),pants)
        limb(c,[start(side+'_foot'),end(side+'_foot'),end(side+'_toe')],(6,5,4),(.15,.10,.08))
    limb(c,[(start('spine')[0],start('spine')[1]+13),start('spine'),end('spine'),end('chest')],(17,19,23,20),shirt)
    for side in ('R','L'):
        limb(c,[start(side+'_upper_arm'),end(side+'_upper_arm'),end(side+'_forearm')],(9,6,4),skin)
        a=start(side+'_upper_arm');e=end(side+'_upper_arm')
        limb(c,[a,((a[0]+e[0])/2,(a[1]+e[1])/2)],(11,9),shirt)
        limb(c,[start(side+'_hand'),end(side+'_hand')],(5,4),skin)
        for finger in ('thumb','index','middle','ring','little'):
            k=side+'_'+finger
            limb(c,[start(k+'_0'),end(k+'_0'),end(k+'_1'),end(k+'_2')],(1.6,1.4,1.2,1),skin)
    limb(c,[start('neck'),end('neck'),end('head')],(9,8,10),skin)
    x,y=end('head');c.save();c.translate(x,y)
    front=math.sin(heading)
    profile=abs(math.cos(heading))
    if abs(front)>.55:
        c.move_to(-19,-5);c.curve_to(-22,-34,22,-34,19,-5);c.curve_to(18,22,-18,22,-19,-5);c.close_path();shade(c,skin,0,0,22);c.fill()
        c.move_to(-19,-3);c.curve_to(-28,-37,28,-37,19,-3);c.curve_to(8,-20,-8,-20,-19,-3);c.close_path();c.set_source_rgb(.10,.07,.05);c.fill()
        if front>0:
            for ex in (-7,7):
                c.arc(ex,-7,2,0,math.tau);c.set_source_rgb(.12,.08,.06);c.fill()
            c.move_to(0,-5);c.line_to(-2,2);c.line_to(2,2);c.set_line_width(1);c.stroke()
            c.move_to(-5,8);c.curve_to(-2,11,2,11,5,8);c.stroke()
        else:
            c.move_to(-18,-9);c.curve_to(-23,20,23,20,18,-9);c.close_path();c.set_source_rgb(.10,.07,.05);c.fill()
        c.restore();return
    c.move_to(-17,0);c.curve_to(-23,-26,8,-32,17,-17);c.line_to(22,-4);c.line_to(16,0);c.curve_to(18,16,-10,22,-17,0);c.close_path();shade(c,skin,0,0,22);c.fill()
    c.move_to(-17,2);c.curve_to(-29,-29,5,-38,18,-20);c.line_to(10,-15);c.curve_to(-3,-25,-10,-12,-17,2);c.close_path();c.set_source_rgb(.10,.07,.05);c.fill()
    c.arc(11,-9,1.6,0,math.tau);c.set_source_rgb(.12,.08,.06);c.fill();c.restore()
for i in range(len(names)*72):
    idx=i//72;t=(i%72)/24;name=names[idx]
    if name=='turn': heading=math.pi/2
    if idx==2: heading=math.pi/2
    if idx==3: heading=math.pi
    if idx==12: heading=0
    speed=42 if name=='walk' else 75 if name=='run' else 0
    state=advance(state,1/24,heading,speed)
    actual={'turn':'idle','stop':'idle','stand':'idle'}.get(name,name)
    a=action(actual,state.phase if name in ('walk','run') else t)
    # Blend in/out at scene boundaries.
    f=min(1,t/.35,(3-t)/.35);a=blend_pose(previous,a,.20)
    previous=a
    b=solve((0,0),a)
    if name in ('walk','run'):
        from motion import ik
        # Local stance and swing, synchronized with actual travel.
        for j,side in enumerate(('L','R')):
            phase=(state.phase+j*.5)%1
            root=b[side+'_thigh'][0]
            stride=75 if name=='walk' else 90
            if phase<.6:
                fx=(.3-phase)*stride;lift=0
            else:
                u=(phase-.6)/.4;fx=(-.3-.4*u+u*u*(3-2*u))*stride;lift=20*math.sin(math.pi*u)**2
            ankle=(root[0]+fx,root[1]+99-lift)
            a,k,e=ik(root,ankle,55,52,-1)
            b[side+'_thigh']=(a,k,0);b[side+'_shin']=(k,e,0)
            toe=(e[0]+15,e[1]+3);b[side+'_foot']=(e,toe,0);b[side+'_toe']=(toe,(toe[0]+5,toe[1]),0)
    ground=max(b[s+'_toe'][1][1] for s in ('L','R'))
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
    g=cairo.LinearGradient(0,0,0,H);g.add_color_stop_rgb(0,.85,.90,.91);g.add_color_stop_rgb(1,.98,.94,.83);c.set_source(g);c.paint()
    c.set_source_rgb(.69,.73,.57);c.rectangle(0,420,W,120);c.fill()
    c.set_source_rgb(.15,.22,.23);c.select_font_face('sans-serif');c.set_font_size(26);c.move_to(35,45);c.show_text(name.upper())
    c.translate(480+max(-300,min(300,state.x)),420+max(-100,min(30,state.z*.25))-ground*1.45-(35*math.sin(math.pi*t/3) if name=='jump' else 0));c.scale(1.45*(1 if math.cos(state.heading)>=0 else -1),1.45);draw(c,b,state.heading)
    s.flush();p.stdin.write(bytes(s.get_data()))
p.stdin.close();assert p.wait()==0
