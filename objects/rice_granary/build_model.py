import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x,y,z=v.x,v.y,v.z
    b=v.box
    for cx in (-5.5,5.5):
        for cy in (-5.5,5.5):
            b(cx-1.5,cx+1.5,cy-1.5,cy+1.5,0,3,"stone","store")
            b(cx-1,cx+1,cy-1,cy+1,3,7,"beam","store")
            b(cx-1.75,cx+1.75,cy-1.75,cy+1.75,4.5,5.5,"stone","store")
    b(-9,9,-7.5,9,6.5,8.5,"beam","store")
    wall=b(-8.5,8.5,-7,5,8.5,34,"oak","store")
    v.finish(wall & ((z-9)%4<.55),"beam")
    for cx in (-8,8):
        b(cx-.75,cx+.75,-7,5.75,8,34,"trim","store")
    v.finish(wall & (abs(x)>8)&(abs(z-21-1.5*y)<.9),"beam")
    b(-7,1.5,5,6,8.5,32.5,"beam","store")
    for cx in (-5.5,-2):
        b(cx,cx+3,6,6.5,9,31.5,"thatch","store")
    b(-6,1,6.5,7,13,14,"iron","store")
    # Low hipped straw roof with binding courses and a short ridge.
    top=50.5-1.45*np.maximum(abs(y),abs(x)-6)
    roof=(abs(x)<14)&(abs(y)<11.5)&(z>=32.5)&(z<top)
    v.paint(roof,"thatch","roof")
    v.finish(roof & ((top-23)%3.6<.8),"straw")
    b(-6.5,6.5,-1,1,49.5,51,"oak","roof")
    # The third bale rests across the pair on the front apron.
    for i,(cx,cy,cz) in enumerate([(2.5,7,10.5),(7.5,7,10.5),(5,7,14)],1):
        part="bale"+str(i)
        bale=((x-cx)/2.4)**2+((y-cy)/3.1)**2+((z-cz)/2.2)**2<1
        v.paint(bale,"straw",part)
        v.finish(bale & (abs(abs(y-cy)-1.25)<.5),"thatch")
    for level in range(3):
        b(-5,-1,6,8.5-level*.7,level*2,level*2+2,"oak","store")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
