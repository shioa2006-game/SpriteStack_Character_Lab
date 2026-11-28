"""Notice board on two oak uprights. Each pinned sheet is a removable solid."""
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    for cx in (-9, 9):
        v.box(cx-1.5,cx+1.5,-2.5,.5,0,34,"oak","frame")
        v.box(cx-2,cx+2,-3,2,0,2,"iron","frame")
    for i, wood in enumerate(("walnut","oak","walnut","oak","walnut","oak")):
        v.box(-12+i*4,-8+i*4,-1,1,10,32,wood,"frame")
    for h in (9.5,31.5):
        v.box(-13,13,-2,2.5,h,h+2,"honey","frame")
    for cx in (-11.5,11.5):
        v.box(cx-1,cx+1,-1.5,2,10,32,"honey","frame")
    # Lower edge and lateral shear vary with the paper cut and hanging angle.
    sheets = [(-6.2,24,5.5,9,.12,"vellum"), (-1.2,19.5,6.5,10.5,-.09,"cream"),
              (6.5,25,4.5,7,.08,"sage"), (-6.5,14.5,5,5,-.06,"cream"),
              (.5,27.5,4.5,4,.09,"vellum"), (7,17,4,6,-.13,"blush")]
    for i,(cx,cz,width,height,slant,color) in enumerate(sheets,1):
        local = x-cx-(z-cz)*slant
        face = 2.5 if i==2 else 2
        sheet = ((abs(local)<width/2) & (abs(z-cz)<height/2) &
                 (z>cz-height/2+(local>width/2-1)*1.2) & (y>=1) & (y<face))
        part = "note"+str(i)
        v.paint(sheet,color,part)
        v.box(cx-.8,cx+.8,face,face+.5,cz+height/2-1.5,cz+height/2-.5,"seal",part)
    return v


if __name__ == "__main__":
    model_cli(__file__,build)
