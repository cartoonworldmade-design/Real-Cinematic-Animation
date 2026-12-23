import cairocffi as cairo
import math,subprocess
from human import draw
W,H=960,540
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pixel_format','bgr0','-video_size',f'{W}x{H}','-framerate','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','Human-Walk-Review.mp4'],stdin=subprocess.PIPE)
for i in range(144):
    t=i/24
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
    g=cairo.LinearGradient(0,0,0,H);g.add_color_stop_rgb(0,.78,.86,.91);g.add_color_stop_rgb(1,.98,.95,.83);c.set_source(g);c.paint()
    c.set_source_rgb(.62,.71,.47);c.rectangle(0,410,W,130);c.fill()
    c.set_source_rgb(.78,.72,.57);c.rectangle(0,430,W,75);c.fill()
    c.save();c.translate(100+65*t*1.5,450);c.scale(1,.18);c.arc(0,0,28,0,math.tau);c.set_source_rgba(.1,.12,.08,.22);c.fill();c.restore()
    c.translate(100,450);c.scale(1.5,1.5);draw(c,t)
    s.flush();p.stdin.write(bytes(s.get_data()))
p.stdin.close();assert p.wait()==0
