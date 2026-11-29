"""One field goblin body, gait and club swing for all three material sets."""
import numpy as np

from characters.goblin_brute.build_model import sculpt_head
from characters.voxel_shapes import Volume
from monsters.biped import feature, generate

def configure(c, q):
    c["model"]["shape_zyx"] = [50,48,72]
    c["model"]["origin_xyz"] = [-18,-10,0]
    c["model"]["palette"] = [m for m in c["model"]["palette"] if m["name"] != "iron"]
    rest = c["rig"]["rest"]
    for joint, pos in rest.items():
        rest[joint] = [round(v*.84,3) for v in pos]
    rest.update(hand_R=[-5.95,2.25,8.65], club_end=[-10.85,6.75,4.75])
    c["posed_volume"] = dict(origin_xyz=[-21,-15,-3],limit_xyz=[21,25,33],voxel_size=.5)
    walk = c["walk"]
    walk["fps"] = 9
    walk["tuning"].update(stride_scale=.74, stance_start_y=2.109, root_bob_scale=1.08,
                          root_level_offset=.38, root_sway_scale=.75, swing_lift_scale=1.08,
                          wrist_pitch={"R":-14,"L":0},
                          hand_outward={"R":2.30,"L":.12}, hand_lift={"R":.67,"L":.42},
                          knee_pole=[3.8,6,.1], arm_swing_scale={"R":-.70,"L":.96})
    walk["head"] = dict(follow=[.20,.35,.65],snap=.5)
    walk["secondary"][0].update(top_z=9.1, hem_z=6.15, follow=.42)
    c["attack"]["clip"] = "../goblin/strike.json"
    c["attack"]["cell"] = 72
    c["attack"]["tuning"]["weapon_axis"] = list(np.subtract(rest["club_end"],rest["hand_R"]))
    c["measurements"] = {"lowest_z": {"club floor": [i for i,m in enumerate(c["model"]["palette"],1)
                                                     if m["name"] in ("heartwood","bark","hoop")]}}
    q["items"] = {"main":{"part":"club","hand":"hand_R","marker":"club_end"}}
    q["continuous"] = [{"part":"club","through":["hand_R"]}]
    q["visibility"] = [feature("club","club",["heartwood","bark","hoop"],4),
                       feature("tunic","chest",["rag","rag fold"],5),
                       feature("ears","head",["ear lining"],1,["S","SW","SE"]),
                       feature("eyes","head",["eyes"],1,["S","SW","SE"])]
    q["loop_visibility"] = [dict(feature="eyes",rows=["S"],min_px=2,stable_mask=True)]
    q["walk"] = dict(arm_swing="contralateral", lowest_z_at_least={"club floor":.5},
                     visibility_min_px={"club":3,"tunic":3})
    q["attack"] = dict(feature="club", phase="strike",minimum_visible_px=6,
                       visibility=[dict(feature="club", phases=["pull back","strike","follow through"],
                                        rows=["NW","NE"],min_px=8),
                                   dict(feature="club",phases=["strike"],rows=["NW","NE"],min_px=20)])

def build(config):
    v = Volume(config)
    oval, rod, paint = v.oval, v.rod, v.paint
    x,y,z = v.x,v.y,v.z
    for side,s in (("R",-1),("L",1)):
        hip,knee,ankle = (v.joints[n+"_"+side] for n in ("hip","knee","ankle"))
        paint(rod(hip,knee,1.43,1.04),"skin","thigh_"+side)
        lower = rod(knee,ankle,.99,.76)
        paint(lower,"skin","shin_"+side)
        paint(lower & (z>1.7) & (z<3.28),"leather","shin_"+side)
        foot = oval((ankle[0],ankle[1]+.60,1.02),(1.21,1.81,1.12),2.5)
        for digit in (-1,0,1):
            foot |= oval((ankle[0]+s*(.35+.72*digit),ankle[1]+2.18-.26*abs(digit),.54),
                         (.56,.92,.61))
        paint(foot,"skin","boot_"+side)
        paint(foot & (z<.5),"sole","boot_"+side)
    paint(oval((0,-.38,8.3),(2.37,1.84,1.68)),"skin","pelvis")
    chest = oval((0,.08,11.66),(3.11,2.06,3.81),2.3)
    paint(chest,"rag","chest")
    paint(chest & (x+.60*(z-11.9)>.92),"rag fold","chest")
    paint(chest & (abs(x+.63*(z-12.12))<.46),"leather","chest")
    paint(rod((0,.32,13.07),(0,1.62,16.22),2.12,1.66),"skin","chest")
    drop = np.clip((9.04-z)/3.1,0,1)
    waist = oval((0,-.36,8.1),(2.91,2.14,2.42),3)
    hem = 6.46+.59*np.cos(np.arctan2(x,y+.36)*4+.3)
    paint(waist & (z>hem),"rag","pelvis")
    paint(waist & (z>hem) & (x>1.1+.32*drop),"rag fold","pelvis")
    paint(waist & (z>8.48) & (z<9.45),"leather","pelvis")
    paint(oval((-.64,1.64,8.94),(.67,.45,.53),4),"stud","pelvis")
    for side,s in (("R",-1),("L",1)):
        sh,el,ha = (v.joints[n+"_"+side] for n in ("shoulder","elbow","hand"))
        paint(rod(sh,el,1.37,.99),"skin","upper_"+side)
        paint(rod(sh,sh+.4*(el-sh),1.45,1.20),"rag","upper_"+side)
        fore = rod(el,ha,1.09,.82)
        paint(fore,"skin","fore_"+side)
        paint(rod(el+.43*(ha-el),el+.80*(ha-el),1.02,.87),"rawhide","fore_"+side)
        paint(oval(ha,(1.01,1.03,1.32)),"skin","hand_"+side)
    sculpt_head((v.xyz-v.joints["head"])/[.78,.85,.84],paint)
    hand,end = v.joints["hand_R"],v.joints["club_end"]
    axis = end-hand
    def point(t): return hand+t*axis
    paint(rod(point(-.20),point(.45),.55,.73),"grip","club")
    log = rod(point(.30),point(.87),.79,1.56) | rod(point(.87),end,1.56,1.10)
    paint(log,"heartwood","club")
    paint(log & (np.sin(.98*x+1.26*y+.41*z)>.42),"bark","club")
    paint(rod(point(.68),point(.76),1.48,1.52),"hoop","club")
    paint(oval(hand,(1.05,1.03,1.10),2.5),"skin","hand_R")
    return v.material, v.part

if __name__ == "__main__":
    generate(__file__, "goblin_brute", build, configure)
