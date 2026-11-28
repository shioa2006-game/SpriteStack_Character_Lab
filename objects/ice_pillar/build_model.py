import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    foot=(abs(x)<6.5)&(abs(y)<6.5)&(abs(x)+abs(y)<10)&(z>=0)&(z<8)
    v.paint(foot,"azure","block")
    v.finish(foot & (z>=7),"frost")
    width=5.8-.035*z
    shaft=(abs(x+.03*z)<width)&(abs(y)<width)&(abs(x)+abs(y)<width*1.6)&(z>=8)&(z<24)
    v.paint(shaft,"ice","shaft")
    v.finish(shaft & (x+y>5),"azure")
    v.finish(shaft & (abs(x+2.4-.075*z)<.65),"frost")
    v.finish(shaft & (abs(z-13-.46*x+.16*y)<.48),"azure")
    v.finish(shaft & (z>=23),"snow")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
