import math, os, argparse
from PIL import Image
from rig import walk
def segment(canvas,texture,a,b,width):
    length=math.dist(a,b)
    sprite=texture.resize((max(1,round(length)),width),Image.Resampling.LANCZOS)
    angle=-math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
    sprite=sprite.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
    center=((a[0]+b[0])/2,(a[1]+b[1])/2)
    canvas.alpha_composite(sprite,(round(center[0]-sprite.width/2),round(center[1]-sprite.height/2)))
def render(assetdir,out):
    os.makedirs(out,exist_ok=True)
    bg=Image.open(assetdir+'/background.png').convert('RGBA').resize((1280,720))
    assets={k:Image.open(assetdir+'/'+k+'.png').convert('RGBA') for k in ('head','torso','arm','leg','sarong')}
    for f in range(120):
        t=f/24; pose=walk(t, speed=70); canvas=bg.copy()
        def pt(p): return (p[0]+300,p[1]+590)
        def chain(c,kind,width):
            for a,b in zip(c,c[1:]): segment(canvas,assets[kind],pt(a),pt(b),width)
        def paste(kind,x,y,w,h):
            sprite=assets[kind].resize((w,h),Image.Resampling.LANCZOS)
            canvas.alpha_composite(sprite,(round(x-w/2),round(y-h/2)))
        hx,hy=pt(pose['hip'])
        chain(pose['arms'][0],'arm',17)
        for leg in pose['legs']: chain(leg,'leg',20)
        paste('sarong',hx,hy+22,64,78)
        paste('torso',hx,hy-32,65,76)
        chain(pose['arms'][1],'arm',17)
        paste('head',hx,hy-91,48,58)
        canvas.convert('RGB').save(f'{out}/frame_{f:04d}.png')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets',required=True);p.add_argument('--out',default='cutout_frames');a=p.parse_args();render(a.assets,a.out)
