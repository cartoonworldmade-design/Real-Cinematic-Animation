"""Art-directed tropical color palette for the original 2D cartoon engine.
Only replace explicitly listed scenic colors; do not alter the approved cast or motion."""
from pathlib import Path
import re
VERSION='tropical_cinematic_v2'
# Warm clay, sunlit jade, turquoise distant trees and clear golden earth.
VILLAGE={
 '#234E29':'#195F39','#32652E':'#287A3D','#3E7735':'#46933F','#4C8238':'#5EA34A',
 '#568B38':'#6BA943','#78A746':'#93C753','#A2BE5A':'#C0D875','#396D32':'#3A8442',
 '#326B32':'#24783C','#477D30':'#55A044','#72943B':'#8BB445','#94AE48':'#B4CC5A',
 '#85502D':'#915B36','#543C29':'#513B32','#B07841':'#D29957','#AA8051':'#BA925E',
 '#B48B5A':'#C99B63','#AA713F':'#BF854C','#AE6240':'#C2784E','#8F5137':'#9B5D40',
 '#C68A51':'#DA9D62','#D4A263':'#E5B77A','#BE814C':'#D0935A'
}
JUNGLE={
 '#c4d9b7':'#cde6ca','#547952':'#538b64','#334b32':'#294b3e',
 '#729779':'#7ba88d','#426b4a':'#32704c','#34543b':'#28563d',
 '#315c3b':'#286c43','#487b46':'#42924b','#658e50':'#75ac55','#789e5b':'#99c76a',
 '#88a362':'#9eb96e','#49653a':'#4c783e','#619b99':'#58a7a8','#365f60':'#326f78',
 '#a9d3bc':'#b9ebe0','#9f8a5d':'#ad8959','#c4ac77':'#d9b67d',
 '#527d3e':'#519844','#86a85a':'#a3c66a','#345b35':'#2f7340',
 '#254b35':'#1c503b','#376244':'#32784e','#4d7847':'#53944d','#62894c':'#80ac58',
 '#477c43':'#3e974c','#63964f':'#75b65a','#8bad61':'#a5ce73','#35643c':'#2c7545',
 '#31583c':'#215d3e','#487444':'#3c8549','#72924f':'#80ac58'
}
# Same calibrated grading for samples and long-form output. Mild saturation,
# clean midtones, controlled contrast, no exaggerated orange skin or neon foliage.
GRADE='eq=saturation=1.13:contrast=1.035:gamma=1.025,unsharp=5:5:0.24:5:5:0'
def replace_colors(source,palette):
    return re.sub(r'#[0-9a-fA-F]{6}\b',lambda m:palette.get(m.group(),m.group()),source)
def prepare(root):
    root=Path(root)
    p=root/'village_vector.py'
    s=p.read_text(encoding='utf-8');new=replace_colors(s,VILLAGE)
    assert new!=s,'Pinned village palette did not match'
    p.write_text(new,encoding='utf-8')
    # Recolor only the active house SVG function, preserving geometry and all other scenery.
    p=root/'village_scenery_v4.py'
    s=p.read_text(encoding='utf-8')
    a=s.index('def house(');b=s.index('def paddies(',a)
    muted={'#DCAB69':'#C5B49A','#D09B61':'#B7A48C','#E0B77B':'#D0BEA4',
           '#B26740':'#96765E','#9C603B':'#856C58','#BA7145':'#A1846B',
           '#B17A46':'#A08B72','#EAC187':'#D5C5AD','#B78149':'#A18B73',
           '#C48C55':'#B5A28A','#E5BA7B':'#CDBCA4','#BE8752':'#AE9B83',
           '#BA8C4E':'#9C876B','#D1A362':'#B5A087','#E0B779':'#C2AF94',
           '#CBA05F':'#B09B80','#DEBA78':'#C4B298','#DFC07D':'#C3AF8C',
           '#AE7D47':'#79634F','#B88C50':'#8D765D','#D1A16C':'#B5A38D',
           '#BC8B54':'#A39078','#AA7945':'#907D65','#DAA16B':'#B58E72'}
    house=replace_colors(s[a:b],muted)
    assert house!=s[a:b],'Pinned house palette did not match'
    new=s[:a]+house+s[b:]
    compile(new,str(p),'exec')
    p.write_text(new,encoding='utf-8')
    p=root/'jungle_animals.py'
    s=p.read_text(encoding='utf-8')
    a=s.index('def forest_detail(');b=s.index('def shaded(',a)
    c=s.index('def jungle_world(');d=s.index('def hop_paw(',c)
    new=s[:a]+replace_colors(s[a:b],JUNGLE)+s[b:c]+replace_colors(s[c:d],JUNGLE)+s[d:]
    assert new!=s,'Pinned jungle palette did not match'
    p.write_text(new,encoding='utf-8')
    print('Installed',VERSION,'for village and jungle scenic layers',flush=True)
def light(c,kind,t,jungle=False):
    import cairo,math
    c.save()
    # A broad soft warm light pool; forest shadows remain green/blue.
    g=cairo.RadialGradient(305,65,10,305,65,620)
    g.add_color_stop_rgba(0,1,.91,.62,.22 if jungle else .15)
    g.add_color_stop_rgba(.45,1,.91,.64,.075)
    g.add_color_stop_rgba(1,1,.92,.71,0)
    c.set_source(g);c.paint()
    # Dappled illumination on the ground, behind the characters.
    for j in range(7):
        x=100+j*175+12*math.sin(t*.55+j)
        y=650+11*math.sin(j*1.8)
        c.save();c.translate(x,y);c.scale(46+6*(j%3),9+2*(j%3))
        g=cairo.RadialGradient(0,0,0,0,0,1)
        g.add_color_stop_rgba(0,1,.92,.65,.12);g.add_color_stop_rgba(1,1,.92,.65,0)
        c.set_source(g);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
    c.restore()
def install_village_light():
    import village_vector
    original=village_vector.render
    def render(c,kind,variant,period,t,weather):
        original(c,kind,variant,period,t,weather)
        if period in ('day','morning','afternoon') and weather not in ('rain','storm'):
            light(c,kind,t)
    village_vector.render=render
if __name__=='__main__':
    import sys
    assert len(sys.argv)==2
    prepare(sys.argv[1])
