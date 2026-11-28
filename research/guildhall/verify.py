"""Compare a fresh furniture delivery to published geometry, projections and sockets."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from objects.bake import DIRECTIONS, ROOT, load
from research.verify_objects import centers, check_art, compare_files, read_frames, same
from spritestack.character import read_json
from .export import IDS, build


def verify(out):
    build(out)
    docs = ROOT.parent/"docs"
    cells = 0
    for id in IDS:
        folder = ROOT/id
        model = load(folder)
        quality = read_json(folder/"quality.json")
        with np.load(out/"models"/(id+".npz")) as data:
            same(data["slices"],model.model,id+" materials")
            same(data["parts"],model.part_ids,id+" parts")
        published = docs/"assets"/id
        compare_files(out/"assets"/id,published)
        frames,count,margin = read_frames(published,model,quality)
        check_art(model,quality,frames)
        p = centers(model.source_grid, model.model!=0)
        same(np.ptp(p,axis=0)+model.source_grid.spacing,model.spec["geometry"]["rest_dimensions_xyz"],id+" bounds")
        assert p[:,2].min()-model.source_grid.spacing[2]/2 == 0, id+" floor"
        for state in model.spec["views"]:
            sheet = frames[state][0]
            for img in sheet:
                alpha=img[:,:,3]
                assert set(np.unique(alpha))=={0,255}
                assert not (alpha[0].any() or alpha[-1].any() or alpha[:,0].any() or alpha[:,-1].any())
        print(f"{id}: {count} cells, {margin}px min margin")
        cells += count
    study = docs/"studies/guildhall"
    for path in (out/"study").iterdir():
        public=study/path.name
        if path.suffix==".json":
            assert read_json(path)==read_json(public),path.name
        else:
            same(Image.open(path).convert("RGBA"),Image.open(public).convert("RGBA"),path.name)
    atlas, points = read_json(study/"game.json"),read_json(study/"placement.json")
    for key, rows in atlas.items():
        assert list(rows)==list(DIRECTIONS)
        for d,entries in rows.items():
            assert len(entries)==1 and all(n>0 for n in entries[0]["rect"][2:])
            assert points[key]["offsets_px_from_anchor"]["game"][d]["origin"]==[0,0]
    counter = read_json(ROOT/"reception_counter/object.json")["views"]["idle"]["placement"]
    assert counter["occupied_tiles"]==[[0,0],[1,0]]
    assert counter["points_xyz"]["staff"][1]<0<counter["points_xyz"]["visitor"][1]
    print(f"PASS 7 × 8 base cells; {cells} including variants. Both projections, fire and sockets matched.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    verify(parser.parse_args().out)
