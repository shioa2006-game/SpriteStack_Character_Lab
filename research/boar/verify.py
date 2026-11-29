"""Check the exported pixels, common joints, planted hooves, event clock and coat geometry."""
import argparse
import filecmp
from pathlib import Path

import numpy as np
from PIL import Image

from monsters.biped import ROOT, read
from monsters.boar.build_model import HERE, SPEC, pose
from objects.bake import DIRECTIONS
from research.boar.build import digest, keyframes, token
from spritestack.bake import require_margin

Q=read(HERE/"quality.json")
TABLE=read(HERE/"motions.json")
CLIPS=TABLE["clips"]
DIRS=list(DIRECTIONS)


def sheets(work, variant, dest):
    data=work/variant
    metadata=read(dest/"metadata.json")
    assert metadata["camera"]==dict(pitch_deg=24,pixels_per_unit=1.5,base_pivot=[32,57])
    tracks=read(data/"all/joints.json")
    baked=read(data/"all/metadata.json")["animations"]
    result={}
    margin=Q["cell"][0]
    for mode in ["idle",*CLIPS]:
        idle=mode=="idle"
        layout=metadata["neutral"] if idle else read(dest/(mode+".json"))["animations"][mode]
        rows=layout["directions" if idle else "rows"]
        assert rows==DIRS and layout["anchor"]==Q["anchor"] and layout["cell"]==Q["cell"]
        cols=1 if idle else layout["columns"]
        if not idle:
            assert cols==len(CLIPS[mode]["keys"]) and layout==baked[mode]
        w,h=layout["cell"]
        with Image.open(dest/(mode+".png")) as im:
            assert im.mode=="RGBA" and digest(im)==layout["rgba_sha256"]
            assert im.size==((8*w,h) if idle else (cols*w,8*h))
            tiles=[]
            for i,d in enumerate(rows):
                row=[]
                for f in range(cols):
                    x,y=(i,0) if idle else (f,i)
                    tile=im.crop((w*x,h*y,w*(x+1),h*(y+1)))
                    require_margin(tile,f"{variant}/{mode}/{d}/{f}")
                    a,b,r,s=tile.getbbox()
                    margin=min(margin,a,b,w-r,h-s)
                    row.append(tile)
                tiles.append(row)
                if not idle and layout["loop"]:
                    mask=np.array([np.asarray(t)[:,:,3]>0 for t in row])
                    diffs=np.count_nonzero(mask!=np.roll(mask,1,axis=0),axis=(1,2))
                    assert diffs[0] <= max(diffs[1:])*1.6+5,(variant,mode,d,diffs)
            result[mode]=tiles
        with Image.open(dest/(mode+".gif")) as gif:
            assert gif.n_frames==(8 if idle else cols)
            ms=0
            for f in range(gif.n_frames):
                gif.seek(f)
                ms+=gif.info["duration"]
            assert abs(ms-(2800 if idle else layout["duration_ms"]))<=5
        if not idle and "event" in CLIPS[mode]:
            event,=layout["events"]
            frame=event["frame"]
            assert event["time_ms"]==sum(layout["durations_ms"][:frame])
            assert event["position_model_xyz"]==tracks[mode][frame][event["marker"]]
            assert np.isclose(np.linalg.norm(event["direction_model_xyz"]),1)
            assert list(event["direction_by_row"])==DIRS
    for first,f,second,g in Q["matching_endpoints"]:
        for row in range(8):
            assert result[first][row][f].tobytes()==result[second][row][g].tobytes()
    assert margin>=Q["minimum_margin_px"]
    stats=read(data/"idle/measurements.json")["seen"]
    for d in Q["front_directions"]:
        assert min(stats[d][t] for t in ("tusk_R","tusk_L"))>=Q["front_tusk_pixels_each"]
        assert stats[d]["eyes"]>=Q["front_eye_pixels"]
    if variant=="boar":
        for d in ("NW","NE"):
            assert stats[d]["shoulder_ice"]+stats[d]["flank_ice"]>=Q["rear_diagonal_ice_pixels"]
    count=sum(len(row) for mode in result.values() for row in mode)
    print(f"PASS {variant}: {count} cells, minimum margin {margin}px.",flush=True)
    return result["idle"],tracks


def gait(tracks, mode, baked, keys):
    clip=baked[mode]
    contact=clip.get("contact") or clip["gallop_contact"]
    advance=clip["suggested_forward_per_frame_model_units"]
    max_drift=max_raster=0.
    for side,feet in contact["diagonal_pairs"].items():
        support=contact["inclusive_stance_cyclic"][side]
        for foot in feet:
            for f,frame in enumerate(tracks[mode]):
                assert (frame[foot][2]==0)==(f in support)
            for f,g in zip(support,support[1:]):
                delta=np.subtract(tracks[mode][g][foot],tracks[mode][f][foot])+[0,advance,0]
                max_drift=max(max_drift,float(abs(delta).max()))
                centers=[keys[token(keyframes(CLIPS[mode],TABLE["poses"])[i])][foot] for i in (f,g)]
                displacement=np.subtract(centers[1],centers[0])+[0,advance]
                max_raster=max(max_raster,float(abs(displacement).max()))
    assert max_drift<1e-8 and max_raster<.5,(mode,max_drift,max_raster)
    print(f"PASS {mode} supported hooves: marker {max_drift:.3g}, voxel sole centroid {max_raster:.3g} units.")


def geometry(work):
    poses={token(k):k for c in CLIPS.values() for k in keyframes(c,TABLE["poses"])}
    centers={}
    for t,k in poses.items():
        bare,joints=pose(k,False)
        frost,other=pose(k,True)
        assert joints==other
        # Ice adds to the animal; all differences have an ice owner.
        ice=np.isin(frost.parts,[frost.owners[p] for p in ("brow_ice","shoulder_ice","flank_ice")])
        assert np.array_equal(frost.materials[~ice],bare.materials[~ice])
        assert not np.any((bare.parts!=0)&(frost.parts==0))
        protected=np.isin(bare.materials,[bare.colors[m] for m in Q["protected_materials"]])
        assert not np.any(protected & ice),("protected solid",k)
        if not k:
            for v,model in (("boar",frost),("boarbare",bare)):
                with np.load(work/v/"idle/model.npz") as archive:
                    assert np.array_equal(archive["slices"],model.materials)
                    assert np.array_equal(archive["parts"],model.parts)
        plane=int(round(-bare.grid.origin[2]/bare.grid.spacing[2]))
        ground=bare.parts[plane]
        centers[t]={}
        for foot in Q["feet"]:
            y,x=np.where(ground==bare.owners[foot.removesuffix("_sole")])
            assert bool(len(x))==(joints[foot][2]==0),(foot,k)
            if len(x):
                centers[t][foot]=[x.mean()*bare.grid.spacing[0],y.mean()*bare.grid.spacing[1]]
        assert bare.parts[:plane].max()==0 and frost.parts[:plane].max()==0
    return centers


def verify_delivery(work):
    for variant in SPEC["appearances"]:
        base=work/variant
        public=ROOT/"docs/assets"/variant
        comparison=filecmp.dircmp(base/"assets",public)
        assert not comparison.left_only and not comparison.right_only
        assert all(filecmp.cmp(base/"assets"/name,public/name,shallow=False)
                   for name in comparison.common_files)
        assert filecmp.cmp(base/"idle/model.npz",HERE/(variant+".npz"),shallow=False)
    print("PASS both published directories and both source volumes match the verified bake.")


def verify(work, published=False):
    if published:
        verify_delivery(work)
    poses=geometry(work)
    runs=[]
    for v in ("boarbare","boar"):
        dest=ROOT/"docs/assets"/v if published else work/v/"assets"
        runs.append(sheets(work,v,dest))
    (bare,tracks),(frost,other)=runs
    assert tracks==other
    extras=[]
    for row in range(8):
        base=np.asarray(bare[row][0])[:,:,3]>0
        armor=np.asarray(frost[row][0])[:,:,3]>0
        extras.append(int(np.sum(armor & ~base)))
    assert min(extras)>=Q["minimum_extra_silhouette_px"]
    baked=read(work/"boar/all/metadata.json")["animations"]
    other_layouts=read(work/"boarbare/all/metadata.json")["animations"]
    for mode,clip in baked.items():
        assert {k:v for k,v in clip.items() if k!="rgba_sha256"}=={
            k:v for k,v in other_layouts[mode].items() if k!="rgba_sha256"}
    for mode in ("walk","sprint"):
        gait(tracks,mode,baked,poses)
    for mode in ("breathe","attack","dizzy"):
        for j in tracks[mode]:
            assert all(j[f]==tracks[mode][0][f] and j[f][2]==0 for f in Q["feet"])
    rest,aim=tracks["rest"][0],tracks["aim"][-1]
    assert rest["nose"][2]-aim["nose"][2]>=Q["minimum_aim_drop"]
    def width(j):
        return j["fore_L_sole"][0]-j["fore_R_sole"][0]
    assert width(aim)-width(rest)>=Q["minimum_aim_widening"]
    assert np.ptp([j["nose"][0] for j in tracks["dizzy"]])>=Q["minimum_dizzy_nose_excursion"]
    assert np.ptp([j["tusk_R"][0] for j in tracks["attack"]])>=Q["minimum_swipe_tusk_excursion"]
    assert baked["aim"]["hold_last"] and baked["sprint"]["loop_range"]==[0,5]
    assert baked["launch"]["events"][0]["direction_model_xyz"]==[0,1,0]
    print("PASS coat-invariant joints, clock, endpoints and collision recovery; extra silhouette pixels",extras)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("--published",action="store_true")
    a=p.parse_args()
    verify(a.work,a.published)
