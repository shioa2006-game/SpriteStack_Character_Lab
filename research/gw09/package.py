"""Build the formal handoff after an independent RGBA/JSON rebuild and pinned reference comparison."""
import argparse
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

from exporters.guildward.__main__ import revision, write
from exporters.guildward.profile import ROOT
from exporters.guildward.v1.order import ASSETS, BATCHES, ORDER, clips
from exporters.guildward.v1.objects import layout
from spritestack.character import read_json
from .verify import checksums, inventory, sha, verify
from .attack_points import measure

HERE=Path(__file__).resolve().parent
SIZES=("sheets","motions","cells","png","json","rgba")


def note(path,content):
    path.write_bytes(content.encode("utf8"))


def seal(root):
    note(root/"SHA256SUMS","".join(f"{v}  {k}\n" for k,v in inventory(root).items()))
    checksums(root)


def preview(root):
    code="""const vm=require('vm'),fs=require('fs');const catalog=vm.runInNewContext(fs.readFileSync('docs/catalog.js','utf8')+';AssetCatalog');process.stdout.write(JSON.stringify(Object.fromEntries(catalog.assets.map(a=>[a.id,a.displayName]))))"""
    titles=json.loads(subprocess.check_output(["node","-e",code],cwd=ROOT))
    titles["boarbare"]=titles["boar"]+"（霜なし）"
    items={}
    for b,folder in enumerate(BATCHES,1):
        for name,a in read_json(root/folder/"manifest.json")["assets"].items():
            item=items[name]=dict(title=titles[name],batch=b,scale=a["bake_scale"],clips={})
            for mode,(png,metadata) in a["sheets"].items():
                m=read_json(root/folder/metadata)
                d=layout(m,mode)
                moving=mode in m.get("animations",{})
                times=d.get("durations_ms") or [1000/d.get("fps",1)]*d.get("columns",1)
                place=m.get("placement",{})
                pts=place.get("points_xyz",{})
                points=[p for n,p in pts.items() if not n.startswith("slots")]
                points.extend(place.get("support_centers_xyz",[]))
                if "support_center_xyz" in place:points.append(place["support_center_xyz"])
                info=dict(png=folder+"/"+png,moving=moving,cell=d["cell"],anchor=d["anchor"],times=times,
                          loop=d.get("loop",False),next=d.get("next"),g=a["source_z_to_model"],points=points,
                          events=d.get("events",[]))
                if name=="display_shelf":info["slots"]=pts
                item["clips"][mode]=info
    groups={"冒険者5人":[n for n,a in ASSETS.items() if a["batch"]==1],
            "冒険者と住民・護衛":["rico",*[n for n,a in ASSETS.items() if a["batch"]==4]],
            "通常敵とボス":[n for n,a in ASSETS.items() if a["batch"] in (2,5)],
            "足場と人物":["rico","wooden_crate","stone_block","rock_rubble","stone_pillar","ice_pillar","drawbridge"],
            "大岩と宝箱":["rico","boulder","treasure_chest"],"新規11原型":[n for n,a in ASSETS.items() if "D" in a["work"]],
            "大猪の霜鎧":["boar","boarbare"],"ボスの特殊状態":["turtle","boar","boarbare"]}
    data=dict(batches=[f"第{i}便 {n}" for i,n in enumerate(ORDER["batches"],1)],assets=items,groups=groups)
    note(root/"preview-data.js","window.GuildwardPreview="+json.dumps(data,ensure_ascii=False,separators=(",",":"))+";\n")
    for filename in ("preview.js","preview.html"):
        note(root/filename,(HERE/filename).read_text(encoding="utf8"))


def batch_report(folder,rows):
    lines=["# "+folder+" の素材検収","",
           "発注との照合、透過余白、方向、セル・アンカー、全コマの復号、独立再生成を実施した。容量はバイト。","",
           "| ID | 組 | 動作 | セル | PNG | シートJSON | 展開RGBA | 最小余白px | 投影最大差px |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for n,r in rows.items():
        lines.append("| "+" | ".join(map(str,[n,*[r[k] for k in SIZES],r["min_margin_px"],r["max_projection_error_px"]]))+" |")
    heads=[(n,r) for n,r in rows.items() if "head_z" in r]
    if heads:
        lines+=["","| ID | 頭頂Z | 胴半幅 | 胴高 | 影半径XY | HP高さ | 被弾FX高さ | 歩幅/コマ | 支持足の最大滑り |",
                "|---|---:|---:|---:|---|---:|---:|---:|---:|"]
        for n,r in heads:
            lines.append(f'| {n} | {r["head_z"]:g} | {r["body_half_width"]:g} | {r["body_height"]:g} | {r["shadow_radii_xy"]} | {r["hp_xyz"][2]:g} | {r["hit_fx_xyz"][2]:g} | {r.get("stride","—")} | {r.get("stance_drift_model","—")} |')
    events=[(n,e) for n,r in rows.items() for e in r["events"]]
    if events:
        lines+=["","| ID | イベント | コマ (0始まり) | 発動ms | 引継ぎms |","|---|---|---:|---:|---:|"]
        for n,(ev,f,t,h) in events:lines.append(f'| {n} | {ev} | {f} | {t} | {h if h is not None else "—"} |')
    lines+=["","各コマの作用点と方向はシートJSONを参照。原寸の8方向・時間・切替は [検収室](../preview.html) に収録。", ""]
    return "\n".join(lines)


def package(root,other,game,archive):
    root=root.resolve()
    if other.resolve()==root:raise ValueError("An independent rebuild directory is required")
    report=verify(root,range(1,8),game,other)
    for key,result in measure(root).items():
        if result["max_axis_px"]>1:
            raise ValueError(f"{key} posed surface exceeds 1 px: {result}")
        name=key.split("/")[0]
        rows=report[BATCHES[ASSETS[name]["batch"]-1]]
        rows[name].setdefault("action_point_measurements",{})[key]=result
    write(root/"acceptance.json",report)
    package_inputs=("package.py","verify.py","attack_points.py","preview.html","preview.js","HANDOFF.md","REVIEW.md")
    packager=revision(["research/gw09/"+name for name in package_inputs])
    index=dict(spec=ORDER["spec"],projection="gw30",packager_commit=packager,batches=[])
    table=[]
    for folder,rows in report.items():
        base=root/folder
        stats={k:sum(v.get(k,0) for v in rows.values()) for k in SIZES}
        index["batches"].append(dict(manifest=folder+"/manifest.json",sha256=sha(base/"manifest.json"),
                                     assets=len(rows),**stats))
        table.append("| "+" | ".join(map(str,[folder,len(rows),stats["sheets"]-stats["motions"],*[stats[k] for k in SIZES]]))+" |")
        note(base/"VALIDATION.md",batch_report(folder,rows))
        seal(base)
    index["totals"]={k:sum(b[k] for b in index["batches"]) for k in ("assets",*SIZES)}
    t=index["totals"]
    work={k:sum(len(a["work"].get(k,[])) for a in ASSETS.values()) for k in "ABCD"}
    if (t["assets"],t["sheets"],t["motions"],list(work.values()))!=(72,203,104,[53,123,14,13]):
        raise ValueError("Order totals differ")
    write(root/"index.json",index)
    preview(root)
    first=read_json(root/BATCHES[0]/"manifest.json")
    report_text=f"""# 第一・第二章の素材検収

7便・72 ID。静止・状態99組、動作104組。203枚のPNGと203件のシートJSONを各々新規に生成した二つの出力先で比較し、全シートの復号RGBAと正規化JSONが一致した。

| 便 | ID | 静止 | 組 | 動作 | セル | PNG bytes | JSON bytes | RGBA bytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(table)}

PNGは {t["png"]:,} bytes、シートJSONは {t["json"]:,} bytes、非圧縮RGBAは {t["rgba"]:,} bytes。全 {t["cells"]:,} セル。容量にmanifest・確認資料・ZIPのサイズを含めない。素材単位の実測は各便の VALIDATION.md と acceptance.json に記録した。

## 発注と原型

確定発注 `{first["order_commit"]}`、Rendering Lab基準 `{first["game_commit"]}`、SpriteStackの開始版 `{ORDER["spritestack_commit"]}`。原型を含む入力ツリー `{first["source_commit"]}`、エクスポーター {first["exporter_version"]} `{first["exporter_commit"]}`。明細の A=53、B=123、C=14、D=13。Cは近接5体の作用点、輪・門・橋・棚の拡張。Dは11原型で、ひび岩とがれきが各2状態。Aの9組は実証便、44組は研究アトラス。全方向・全コマで元のクロップのRGBAと原点相対offsetを照合した。

## 幾何と演出

- 頭頂／靴底のモデル寸法は冒険者5人・人型NPCで原型の85%。装備、関節、歩幅、発動点にも同じ線倍率を一度適用し、全姿勢を包むセルを再計測した。リコの頭頂21.25、歩幅1.1951。歩行の支持足は床を同距離だけ動かして測った。各人物の実測値は便別検収表を参照。
- 通常敵は原型100%。飛行するコウモリと水霊の高さを画像に含めた。大亀は31×44×21.5、霜鎧の大猪は19×38×26、素体は18×38×24。転覆時は大亀の甲羅が接地。猪は四足・突進固有姿勢の指示を採用し、2外観のセル・原点・関節・発動と時計を一致させた。
- 大岩・宝箱は元の軸で動かし、Z格子倍率1で投影。5シート・184セルが受入見本とRGBA・アンカー一致。大岩半径8.5、12位相の下端0。宝箱の軸(0,−5,6)、104°・500ms。木箱の支持Z=8、石柱は転倒後に8/14換算、梁の支持Z=8。がれきは8・16。
- 実装で4方位×8視点を独立な世界座標式と照合した。支持・作用・引継ぎ・取付点の各軸差は丸め後1論理px以内。発動は0始まりの実姿勢およびコマ先頭の時刻。リコ360→400ms、トビ470→530ms。ガルドの押しは540msの槌打ち。近距離の射撃では焼込先端が目標を越える場合がある。
- 門は4段／3段、0.55秒。灯なしの格子をガイド内で引き上げる。4灯・6灯はソケット、3段は無灯。跳ね橋は0.6秒で近岸の軸から下降し、両端が既存姿勢と一致する。風鳴り石は発注の「鳴動後rung保持」に合わせて既存8コマを一巡する。時刻・原型の角度を保持した。
- 展示棚は2列6点・3列9点・4列17点。最後の品は実在する最上段の中央。空棚の画素を使用し、検収室の点表示だけで配置を確認できる。旧原型の3列目の予備2点を正式選択肢から外した。

## 引き渡し

[確認用プレビュー](preview.html) は直開きとHTTPに対応する。各便manifestがシートへの正本、[統合インデックス](index.json)がその一覧。[取り込み手順](HANDOFF.md)に本編で検収する項目を記した。
"""
    report_text+=f'\n検収・文書・ZIPの再構築には梱包版 `{packager}` を使用する。[美術・回帰検収の記録](REVIEW.md) を同梱した。\n'
    note(root/"VALIDATION.md",report_text)
    for filename in ("HANDOFF.md","REVIEW.md"):
        note(root/filename,(HERE/filename).read_text(encoding="utf8"))
    seal(root)
    if archive:
        archive=archive.resolve()
        if archive.is_relative_to(root):raise ValueError("ZIP must sit outside the delivery")
        with ZipFile(archive,"x",compression=ZIP_DEFLATED,compresslevel=9) as z:
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    entry=ZipInfo("guildward-v09/gw30/"+path.relative_to(root).as_posix(),(2026,12,5,0,0,0))
                    z.writestr(entry,path.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
        with ZipFile(archive) as z:
            expected={"guildward-v09/gw30/"+p.relative_to(root).as_posix():sha(p) for p in root.rglob("*") if p.is_file()}
            import hashlib
            if set(z.namelist())!=set(expected) or any(hashlib.sha256(z.read(n)).hexdigest()!=h for n,h in expected.items()):
                raise ValueError("archive member mismatch")
        print("ZIP",archive,archive.stat().st_size,sha(archive))
    print(t,work)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--compare",required=True,type=Path)
    p.add_argument("--game",required=True,type=Path)
    p.add_argument("--zip",type=Path)
    a=p.parse_args()
    package(a.root,a.compare,a.game,a.zip)
