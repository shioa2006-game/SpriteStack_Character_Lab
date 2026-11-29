"""Two-stage model review, export and publication of the quarry monsters."""
import argparse
import shutil
from pathlib import Path

from monsters.bat.build_model import HERE as BAT
from research.adventurers.turntable import export as turntable
from research.export_loops import export
from research.guildward_monsters.build import stage as biped_stage
from research.quarry_monsters.flight import bake
from research.quarry_monsters.verify_flight import verify

def flying_stage(name,step,work):
    folder=work/name
    assets=folder/"assets"
    if step=="still":
        bake(folder/"idle")
        shutil.copyfile(folder/"idle/model.npz",BAT/"model.npz")
    elif step=="motion":
        bake(folder/"all",animated=True)
        export(folder/"idle",folder/"all",assets)
        turntable(assets)
        verify(folder,assets)
    elif step=="publish":
        verify(folder,assets)
        public=Path("docs/assets")/name
        shutil.copytree(assets,public,dirs_exist_ok=True)
        verify(folder,public)

STAGES={"golem":biped_stage,"icegolem":biped_stage,"bat":flying_stage}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("still","motion","publish"))
    p.add_argument("work",type=Path)
    p.add_argument("--ids",nargs="+",choices=STAGES,default=list(STAGES))
    args=p.parse_args()
    for name in args.ids:
        STAGES[name](name,args.stage,args.work)
