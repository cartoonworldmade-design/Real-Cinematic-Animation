import math,subprocess
import cairocffi as cairo
from human_skeleton import solve,action
from human import limb,shade
W,H=960,540
names=['idle','walk','run','wave','sit','reach','grasp','jump','bend']
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pixel_format','bgr0','-video_size',f'{W}x{H}','-framerate','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','Human-Actions.mp4'],stdin=subprocess.PIPE)
def draw(c,b):
    def end(k):return b[k][1]
    def start(k):return b[k][0]
    skin=(.76,.48,.31);shirt=(.19,.49,.53);pants=(.19,.25,.34)
    for side in ('R','L'):
        limb(c,[start(side+'_thigh'),end(side+'_thigh'),end(side+'_shin')],(14,9,6),pants)
        limb(c,[start(side+'_foot'),end(side+'_foot'),end(side+'_toe')],(6,5,4),(.15,.10,.08))
    limb(c,[start('spine'),end('spine'),end('chest')],(18,23,20),shirt)
    for side in ('R','L'):
        limb(c,[start(side+'_upper_arm'),end(side+'_upper_arm'),end(side+'_forearm')],(9,6,4),skin)
        a=start(side+'_upper_arm');e=end(side+'_upper_arm')
        limb(c,[a,((a[0]+e[0])/2,(a[1]+e[1])/2)],(11,9),shirt)
        limb(c,[start(side+'_hand'),end(side+'_hand')],(5,4),skin)
        for finger in ('thumb','index','middle','ring','little'):
            k=side+'_'+finger
            limb(c,[start(k+'_0'),end(k+'_0'),end(k+'_1'),end(k+'_2')],(1.6,1.4,1.2,1),skin)
    limb(c,[start('neck'),end('neck')],(8,7),skin)
    x,y=end('head');c.save();c.translate(x,y)
    c.move_to(-17,0);c.curve_to(-23,-26,8,-32,17,-17);c.line_to(22,-4);c.line_to(16,0);c.curve_to(18,16,-10,22,-17,0);c.close_path();shade(c,skin,0,0,22);c.fill()
    c.move_to(-17,2);c.curve_to(-29,-29,5,-38,18,-20);c.line_to(10,-15);c.curve_to(-3,-25,-10,-12,-17,2);c.close_path();c.set_source_rgb(.10,.07,.05);c.fill()
    c.arc(11,-9,1.6,0,math.tau);c.set_source_rgb(.12,.08,.06);c.fill();c.restore()
for i in range(len(names)*72):
    idx=i//72;t=(i%72)/24;name=names[idx]
    a=action(name,t)
    # Blend in/out at scene boundaries.
    f=min(1,t/.35,(3-t)/.35);a={k:v*f for k,v in a.items()}
    b=solve((0,0),a)
    ground=max(b[s+'_toe'][1][1] for s in ('L','R'))
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
    g=cairo.LinearGradient(0,0,0,H);g.add_color_stop_rgb(0,.85,.90,.91);g.add_color_stop_rgb(1,.98,.94,.83);c.set_source(g);c.paint()
    c.set_source_rgb(.69,.73,.57);c.rectangle(0,420,W,120);c.fill()
    c.set_source_rgb(.15,.22,.23);c.select_font_face('sans-serif');c.set_font_size(26);c.move_to(35,45);c.show_text(name.upper())
    c.translate(480,420-ground*1.65-(35*math.sin(math.pi*t/3) if name=='jump' else 0));c.scale(1.65,1.65);draw(c,b)
    s.flush();p.stdin.write(bytes(s.get_data()))
p.stdin.close();assert p.wait()==0
