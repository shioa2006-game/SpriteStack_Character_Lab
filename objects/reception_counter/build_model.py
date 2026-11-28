"""A continuous two-bay counter. Visitors face framed panels, staff face cubbies."""
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    b = v.box
    b(-6,20,-4.5,5,0,2,"walnut","case")
    b(-6,20,3,5.5,1,16,"oak","case")
    for x in (-6,6,18):
        b(x,x+2,-4.5,5.5,1,16,"walnut","case")
        b(x,x+2,5,6,1,15.5,"honey","case")
    for x in (-3.5,8.5):
        b(x,x+9,5.5,6,3,13.5,"walnut","case")
        b(x+.8,x+8.2,6,6.5,4,12.5,"oak","case")
    b(-6,20,-4,3,7,8.5,"oak","case")
    b(-6,20,-4.5,5.5,15.5,17,"oak","case")
    b(-7,21,-6,7,17,18.5,"walnut","top")
    for y0,y1,color in [(-6,-1,"honey"),(-1,3,"oak"),(3,7,"honey")]:
        b(-7,21,y0,y1,18.5,20,color,"top")
    # Open ledger with a dark binding, and a small brass service bell.
    b(-4,3,-1,4,20,20.5,"seal","desk_set")
    b(-3.5,-.8,-.5,3.5,20.5,21,"cream","desk_set")
    b(-.3,2.5,-.5,3.5,20.5,21,"vellum","desk_set")
    r = (v.x-6.5)**2+(v.y-1.5)**2
    v.paint((r<2.3)&(v.z>=20)&(v.z<20.5),"iron","desk_set")
    v.paint((r+(v.z-20.5)**2<2)&(v.z>=20.5),"brass","desk_set")
    return v


if __name__ == "__main__":
    model_cli(__file__,build)
