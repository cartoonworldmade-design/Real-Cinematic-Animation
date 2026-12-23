"""Polish the original renderer's artwork, not unrelated AI imagery."""
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter,ImageChops
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def polish(src,dest):
    im=Image.open(src).convert('RGB')
    assert im.size==(1280,720)
    im=ImageEnhance.Color(im).enhance(1.13)
    im=ImageEnhance.Contrast(im).enhance(1.08)
    im=im.filter(ImageFilter.UnsharpMask(radius=1.4,percent=82,threshold=3))
    # Soft edge falloff with bright central subject, preserving actual artwork.
    mask=Image.radial_gradient('L').resize(im.size).point(lambda n:max(0,int((n-85)*.22)))
    im=Image.composite(Image.new('RGB',im.size,(13,29,24)),im,mask)
    d=ImageDraw.Draw(im)
    x,y=1044,616
    d.rounded_rectangle((x+3,y+5,1255,699),radius=12,fill='#10221e')
    d.rounded_rectangle((x,y,1252,694),radius=12,fill='#172d26',outline='#f4d468',width=3)
    d.text((1148,646),'4K UHD',font=ImageFont.truetype(FONT,31),anchor='mm',fill='#ffdf6a')
    d.text((1148,676),'UPSCALED',font=ImageFont.truetype(FONT,14),anchor='mm',fill='#ffffff')
    im.save(dest,quality=94,optimize=True)
    assert Path(dest).stat().st_size<2*1024*1024
    with Image.open(dest) as checked:assert checked.size==(1280,720);checked.verify()
if __name__=='__main__':polish(sys.argv[1],sys.argv[2])
