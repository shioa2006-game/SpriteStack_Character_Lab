"""Shallow stepped trophy cabinet; all display pieces lift out with their part IDs."""
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x,y,z = v.x,v.y,v.z
    b = v.box
    for cx in (-7,0,7):
        b(cx-1,cx+1,-4.5,-3.5,.5,37,"walnut","cabinet")
    for cx in (-10.5,10.5):
        b(cx-1,cx+1,-4.5,4,0,36.5,"oak","cabinet")
    for level in (2,11,20,29,37):
        depth = 4.5 if level==2 else 2.5
        b(-12,12,-5,depth,level,level+1.5,"walnut","cabinet")
        b(-12,12,depth-.5,depth,level+.5,level+1.5,"honey","cabinet")
    # The farm pumpkin, old book and a blue rune tablet from the trophy register.
    pumpkin = ((x+5)/3.8)**2+((y-1.1)/2.8)**2+((z-24.7)/3.3)**2 < 1
    v.paint(pumpkin,"gourd","pumpkin")
    v.finish(pumpkin & (abs(x+4.2)<.55),"russet")
    b(-5.6,-4.4,0,1.5,27,28.5,"moss","pumpkin")
    b(2,7,.5,3,12.5,19,"seal","book")
    b(2.5,6.5,1,2.5,19,19.5,"vellum","book")
    b(3,4,3,3.5,13,18.5,"brass","book")
    stone = (abs(x-5)<3) & (abs(y-1)<1.65) & (z>=30.5) & (z<36-abs(x-5)*.38)
    v.paint(stone,"steel","tablet")
    v.finish(stone & (y>2) & (abs(z-33.2)<.55) & (abs(x-5)<1.7),"rune")
    return v


if __name__ == "__main__":
    model_cli(__file__,build)
