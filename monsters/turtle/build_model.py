"""One articulated rock turtle. Solids are authored in shell, skull and paw coordinates."""
from copy import copy
from functools import lru_cache
from itertools import product
from pathlib import Path

import numpy as np

from monsters.biped import read
from monsters.lake_shapes import Skin
from spritestack.character import Grid
from spritestack.rig import rotate

HERE = Path(__file__).parent
SPEC = read(HERE/"model.json")
RIG = SPEC["rig"]
IDENTITY = np.eye(3)


def space(canvas, rotation, origin, low, high):
    """A clipped, inverse-transformed view of the same working volume."""
    corners = np.array(list(product(*zip(low, high)))) @ rotation.T + origin
    grid = canvas.grid
    start = np.floor((corners.min(0)-grid.origin)/grid.spacing).astype(int)-1
    stop = np.ceil((corners.max(0)-grid.origin)/grid.spacing).astype(int)+1
    if (start<0).any() or (stop>grid.size_xyz).any():
        raise ValueError(f"solid exceeds working grid: {corners.min(0)}, {corners.max(0)}")
    box = tuple(slice(a,b) for a,b in zip(start[::-1],stop[::-1]))
    v = copy(canvas)
    v.materials, v.parts = canvas.materials[box], canvas.parts[box]
    xyz = np.stack([(axis[box]-c) for axis,c in zip((canvas.x,canvas.y,canvas.z),origin)],axis=-1) @ rotation
    v.x,v.y,v.z = xyz.transpose(3,0,1,2)
    return v


def shell(v):
    rx,ry,rz = RIG["shell_radii"]
    x,y,z = v.x/rx,v.y/ry,v.z/rz
    r = np.hypot(x,y)
    radius = np.sqrt(x*x+y*y+z*z)
    normal = np.stack((x,y,z),axis=-1)/np.maximum(radius[...,None],.01)
    # Two staggered rings and three crown stones meet along angular bisectors.
    seeds = [[0,-.46,.89],[-.11,.02,1],[.04,.51,.86]]
    for count,lat,offset in ((8,49,.26),(13,77,.07)):
        for j in range(count):
            a = 2*np.pi*j/count+offset+.035*np.sin(j*5)
            h = np.radians(lat+4*np.sin(2.4*j))
            seeds.append([np.cos(a)*np.sin(h),np.sin(a)*np.sin(h),np.cos(h)])
    best = np.full(r.shape,-2.)
    runner = best.copy()
    index = np.zeros(r.shape,dtype=int)
    for i,s in enumerate(seeds):
        dot = normal @ (s/np.linalg.norm(s))
        ahead = dot > best
        runner = np.where(ahead,best,np.maximum(runner,dot))
        best = np.maximum(best,dot)
        index[ahead] = i
    bevel = np.clip((best-runner)*15,0,1)
    relief = .931+.084*bevel+.016*np.sin(index*2.7)
    # The notch cuts the lip and the same leading stone throughout the roll.
    nx,ny,nz = RIG["front_notch"]
    notch = np.maximum(0,1-abs(v.x-nx)/2.1-abs(v.z-nz)/3.0)*np.clip((v.y-ny+3)/3,0,1)
    dome = (v.z>=-.65) & (radius<=relief-.14*notch)
    v.paint(dome,"cleft","carapace")
    plate = dome & (best-runner>.015)
    for i,material in enumerate(("granite","shale","basalt","shale","granite")):
        v.paint(plate & (index%5==i),material,"carapace")
    v.paint(plate & (bevel>.32) & (bevel<.54) & (z>.19) & ((index%3)==0),"chip","carapace")
    v.paint(dome & (notch>.16),"fracture","carapace")
    rim = (r <= 1.016-.11*notch) & (v.z>=-1.75) & (v.z<.65)
    v.paint(rim,"cleft","carapace")
    v.paint(rim & (r>.89) & (v.z>-.95) & (best-runner>.017),"shale","carapace")
    # Plastron has its own thickness and bevel. The central suture continues over the dome.
    pr = (v.x/12.65)**2+(v.y/13.8)**2
    mid = np.abs(v.x-.25*np.sin(v.y*.32))
    bands = np.minimum.reduce([abs(v.y-y0-.105*abs(v.x)-.025*v.x)
                               for y0 in (-8.4,-3.25,2.25,7.75)])
    seam = np.minimum(mid,bands)
    bottom = -1.15 - 4.65*np.maximum(0,1-pr)**.62 + .52*np.clip(1-seam/.65,0,1)
    belly = (pr<1) & (v.z>=bottom) & (v.z<-.2)
    v.paint(belly,"hinge","plastron")
    field = belly & (seam>.42) & (pr<.94)
    v.paint(field,"sand","plastron")
    v.paint(field & (((v.y>2.3) & (v.x<0)) | ((v.y<-3)&(v.x>0))),"honey","plastron")


def skull(v):
    v=copy(v)
    v.x,v.y,v.z=v.x/1.13,v.y/1.12,v.z/1.10
    v.oval((0,0,0),(3.9,4.1,2.9),"hide","head",lean=-.22)
    v.oval((0,1.45,-1.1),(3.55,3.5,1.66),"scale","head")
    v.oval((0,3.05,-.56),(3.22,2.42,.73),"joint","head")
    v.oval((0,2.5,.42),(3.1,2.85,1.48),"beak","head",lean=-.32)
    v.segment([0,4.7,.45],[0,5.12,-.75],.97,.28,"beak","head")
    for s in (-1,1):
        v.oval((s*2.68,2.1,.86),(1.03,1.25,.88),"joint","head")
        v.oval((s*2.94,2.32,.91),(1.01,1.02,.79),"eye","head")
        v.oval((s*3.13,2.68,.95),(.43,.44,.48),"pupil","head")
        v.segment([s*1.65,2.85,1.45],[s*3.33,.45,2.02],.74,.67,"scale","head")
        v.segment([s*2.68,-.75,-.5],[s*3.26,.9,-.65],.76,.68,"scale","head")
    v.oval((-.25,-.55,2.13),(2.7,2.5,.9),"scale","head")


@lru_cache(maxsize=1)
def skull_surface():
    # Used to bring the cheek down to the same supporting plane as the curved back.
    cfg = dict(SPEC,source_grid=dict(origin_xyz=[-6,-6,-5],limit_xyz=[6,7,5],voxel_size=.5))
    v = Skin(cfg)
    skull(v)
    return v.grid.origin+(np.argwhere(v.parts>0)[:,::-1]+.5)*v.grid.spacing


def paw(v, part):
    z0=-1.3
    v.oval((0,0,.15),(2.56,2.65,1.88),"hide",part,lean=.12)
    # A broad, flat pad contrasts with the toes when the turtle shows its underside.
    foot = (v.x/2.14)**2+(v.y/2.38)**2+(v.z/1.65)**2<=1
    v.paint(foot & (v.z>=z0),"pad",part)
    v.paint((v.parts==v.owners[part]) & (v.z>-.1),"hide",part)
    v.paint((v.parts==v.owners[part]) & (v.z<-1.02),"pad",part)
    v.materials[v.z<z0]=np.where(v.parts[v.z<z0]==v.owners[part],0,v.materials[v.z<z0])
    v.parts[(v.z<z0)&(v.parts==v.owners[part])]=0
    for x in (-1.62,0,1.62):
        y=1.54+.38*(x==0)
        v.segment([x,y,-.10],[x*1.13,y+1.91,-.72],.82,.23,"claw",part)
        v.oval((x*.9,.72,1.04),(.84,1.02,.57),"scale",part)
        toe_pad=((v.x-x*.77)/.55)**2 + ((v.y-.81)/.78)**2 < 1
        v.paint(toe_pad & (v.z<-.87) & (v.parts==v.owners[part]),"hide",part)


def pose(key):
    k = lambda name: key.get(name,0.)
    e = k("expose")
    roll,pitch=k("roll")+k("rock"),k("pitch")
    body=rotate([0,1,0],roll) @ rotate([1,0,0],pitch)
    hinge=np.array([0,-7.7,-8.])
    origin=hinge-rotate([1,0,0],pitch)@hinge+np.array([k("shift"),k("advance"),0.])
    world=lambda p: body@np.array(p)+origin
    v=Skin(SPEC)
    car=space(v,body,origin,[-15,-16,-5.5],[15,16,13])
    shell(car)
    shell_floor=float(v.z[v.parts==v.owners["carapace"]].min()-.25)
    shell_mask=v.parts!=0
    shell_m,vp=v.materials[shell_mask].copy(),v.parts[shell_mask].copy()
    joints={"shell_origin":world([0,0,0]),"notch":world(RIG["front_notch"])}
    # Tail tapers along the same fore/aft axis even at ninety degrees of roll.
    tail_lift=max(pitch,0)*.18
    tail_end=[.85,-21.1,-3.1+.65*e+tail_lift]
    tail=space(v,body,origin,[-4,-22,-6],[4,-9,max(2,tail_lift-2)])
    tail.ribbon([[*RIG["tail_root"],2.6],[.1,-15.2,-2.55+tail_lift*.27,2.0],[.5,-18.3,-3+tail_lift*.68,1.22],
                 [*tail_end,.28]],"hide","tail",width=.94,depth=.9)
    joints["tail_tip"]=world(tail_end)
    # The skull inherits body roll. Local yaw and twist turn the cheek toward the floor.
    stretch=k("reach")
    head=np.array(RIG["head_center"])+[5.5*e+1.0*k("strain"),2.4*e+stretch,7.0*e+k("breath")]
    headR=body @ rotate([0,0,1],-56*e-7*k("strain")) @ rotate([0,1,0],55*e+12*k("strain")) @ rotate([1,0,0],-5+5*e)
    center=world(head)
    press=np.clip((e-.64)/.36,0,1)
    local_floor=(skull_surface() @ headR[2]).min()-.25*abs(headR[2]).sum()
    center[2]+=press*((shell_floor+.25-local_floor)-center[2])
    head_box=([-5,-5,-3.5],[5,6.5,3.7])
    if e==1:
        # Close the residual half-voxel gap on the cheek after sampling the rotated skull.
        probe=space(v,headR,center,*head_box)
        probe.materials=np.zeros_like(probe.materials)
        probe.parts=np.zeros_like(probe.parts)
        skull(probe)
        occupied=probe.parts!=0
        z=probe.x[occupied]*headR[2,0]+probe.y[occupied]*headR[2,1]+probe.z[occupied]*headR[2,2]
        head_floor=round((center[2]+z.min()-.25)*2)/2
        center[2]+=shell_floor-head_floor
    root=world(RIG["neck_root"])
    mid=world([1.45*e,13.5+stretch*.55,-1+.6*k("breath")+2.4*e])
    connector=center-headR[:,1]*1.65
    neck_points=[[*root,2.9],[*mid,2.68],[*connector,2.36]]
    v.ribbon(neck_points,"hide","neck")
    headspace=space(v,headR,center,*head_box)
    skull(headspace)
    joints.update(neck_root=root,neck_bend=mid,skull=center,beak=center+headR@[0,5.72,-.66],
                  jaw_normal=headR[:,2])
    tuck=np.sin(np.radians(k("roll")))**2
    for front in (True,False):
        region="fore" if front else "hind"
        for side,sign in (("R",-1),("L",1)):
            part=f"{region}_{side}"
            sided=np.array([sign,1,1])
            socket=np.array(RIG[region+"_socket"])*sided
            sole=np.array(RIG[region+"_sole"])*sided
            pair=1 if front==(side=="L") else -1
            wave=k("kick")*pair
            toe=sole+[sign*(e*(2.5+wave*2.25)-tuck*4),
                      e*(1.8 if front else -.65)+wave*1.15,4.3*tuck+e*(1.5-wave*2)]
            footR=body@rotate([0,1,0],sign*(e*26+wave*11))@rotate([0,0,1],-sign*(23 if front else 31))
            if not k("roll") and not e:
                toe=sole.copy()
                phase=key.get("gait")
                if phase is not None:
                    f=(phase+(0 if pair==1 else 3))%6
                    toe[1]+=(1.5,.5,-.5,-1.5,-.9,.9)[f]*RIG["stride"]
                    toe[2]+=(0,0,0,0,1.45,1.65)[f]
                if front:
                    toe[1]+=k("step")
                    toe[2]+=k("lift")
                # Compensate the carapace's tilt at the hip, keeping the pad flat.
                toe=body.T@(toe-origin)
                footR=rotate([0,0,1],-sign*(23 if front else 31))@rotate([1,0,0],k("toe_pitch") if front else 0)
            base=world(toe)
            ankle=base+footR[:,2]*1.25
            elbow=world((socket+toe)*.5+[sign*(2.0-2.4*tuck),-1.7,1.25])
            v.segment(world(socket),elbow,2.95 if front else 2.65,2.30,"hide",part)
            v.segment(elbow,ankle,2.32,1.83,"hide",part)
            v.oval(elbow,(2.26,2.1,2.12),"scale",part)
            paw(space(v,footR,ankle,[-3,-3,-2],[3,4.1,2.5]),part)
            joints[part+"_root"]=world(socket)
            joints[part+"_sole"]=base
    v.materials[shell_mask],v.parts[shell_mask]=shell_m,vp
    # Settle the final solid on its actual lowest occupied voxel face, once per pose.
    occupied=np.argwhere(v.parts!=0)
    floor=float(v.grid.origin[2]+occupied[:,0].min()*v.grid.spacing[2])
    v.grid=Grid(v.grid.origin-[0,0,floor],v.grid.spacing,v.grid.shape)
    for name,pt in joints.items():
        if name!="jaw_normal":
            joints[name]=pt-[0,0,floor]
    joints["impact"]=(joints["fore_L_sole"]+joints["fore_R_sole"])*.5
    return v,{n:p.tolist() for n,p in joints.items()}
