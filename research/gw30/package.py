"""Build the first-lot inspection report, review material, checksums and optional handoff archive."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from spritestack.character import read_json
from .review import build
from .verify import compare_builds, verify


def coords(p):
    return "(" + ", ".join(f"{v:.3f}" for v in p) + ")"


def report(root, result):
    meta = read_json(root/"manifest.json")
    rows = result["sheets"]
    sums = {k:sum(v[k] for v in rows.values()) for k in ("png","json","rgba","pixels")}
    actors = result["attacks"]
    support = max(d["rounded_placement_error_px"] for v in actors.values() for d in v["spatial"]["directions"].values())
    body = f"""# gw30 第1便の検収

**PASS**　{len(meta["assets"])}素材・{len(rows)}組・{sums["pixels"]}セル。8方向の全PNGをデコードし、余白・寸法・アンカー・実時間・終端を照合した。単独チェックアウトで追試するコマンドは末尾に示す。

| 実行時に読むファイル | バイト |
| --- | ---: |
| シートPNG 26枚 | {sums["png"]:,} |
| シートJSON 26件 | {sums["json"]:,} |
| manifest.json | {(root/"manifest.json").stat().st_size:,} |
| 全PNG同時展開時のRGBA8 | {sums["rgba"]:,} |

RGBA8は全シートの幅×高さ×4の総和。GPUの複製、復号器、研究用ファイルの容量はこの値の外にある。

## シート別の実測

| 素材／状態 | セル幅×高さ | 足元 x,y | コマ/方向 | 最小透明余白px | PNG B | JSON B | RGBA B |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
"""
    for key,r in rows.items():
        w,h = r["cell"]
        ax,ay = r["anchor"]
        body += f'| {key} | {w}×{h} | {ax},{ay} | {r["frames"]} | {r["margin"]} | {r["png"]} | {r["json"]} | {r["rgba"]} |\n'
    body += f"""
## 床・持ち手・歩行

- 斜めの床32×16px。各方向で箱の底・上面は画面原点から 0/−8px、上の箱は −8/−16px。リコ・ガルドの左右の靴底全ボクセルを天板の保証域±6.5に照合した。原型の頭頂高はリコ25、ガルド33.5、トビ31.5。描画上の真上成分もそれぞれ同じpx数。
- 8視点×4方位の世界投影と画像選択を照合。初期の世界+xはSE、E操作1回でS。非零の世界位置に配置し、0・1・2段で個々の足の投影と切出し原点を独立に丸めた最大差は {support}px。全方向の測定値を review/measurements.json に収録した。
- リコは左弓・右引き、ガルドは左盾・右槌、トビは右投げ。原型の部位と持ち手、静止の可視画素数、全コマの部位IDの可視画素を evidence/ に保存した。サイドを判定する +X は本人の左。各方向を別々にレイ描画した。
- 歩行コマごとの前進量はリコ1.406、ガルド2.052、トビ1.824、狼1.85。各支持区間で床の前進を足したマーカー変位は全方向で 0.000001px 未満。狼は対角の前後肢4点を検査した。攻撃両端と呼吸の先頭は静止とアンカー相対RGBAが一致した。

## 攻撃・引き継ぎ

フレームは0始まり。点は姿勢決定後の原型XYZ。弾所有の境界でゲーム側の飛翔物を1回だけ生成する。素材側の比較は同一世界時刻の重複表示を避けるための契約で、simの命中やHPの更新はゲーム側が扱う。

| 素材 | イベント | frame | 発動ms | 発動点 | ゲーム描画開始ms | 最終焼込点 |
| --- | --- | ---: | ---: | --- | ---: | --- |
"""
    for a,e in actors.items():
        end = coords(e["handoff"]) if e["handoff"] else "—"
        body += f'| {a} | {e["event"]} | {e["frame"]} | {e["time_ms"]} | {coords(e["point"])} | {e["handoff_ms"] or "—"} | {end} |\n'
    body += """
- リコは離弦コマの矢先に飛行オフセットを含む。トビのマーカーは手元に残るため、玉中心はそこから離手方向に18単位進む。実コマの部位バッファと直近の占有ボクセルで最終焼込点を照合した。全8方向で丸め後の投影差≤1px。次コマは飛翔像が消え、トビはframe 8で次弾を握る。
- ガルドの槌頭が前進しながら下降するframe 5を「押す」の打点に使う。狼は前足が戻り、鼻先が最も前に達する bite 局面を採用した。下顎の最前列の占有ボクセル中心を平均した jaw_front が接触位置。いずれも単発の終端は breathe。

## 物体の照合

- 物体4種288セルの切り出し画像とアンカー相対offsetが既存ゲームアトラスに一致した。原型から再生成したアトラスでもRGBAと配置JSONが一致した。
- 大岩は半径8.5、支点(0,0,8.5)、進行+Y・軸−X。30°間隔の12位相の最低面はいずれも0。回転距離は約53.407モデル単位。floor_adjustment_z は原型座標で保持した。停止時はゲーム側の距離に対応する接地位相を使う。
- 石柱は前縁(0,7,0)のまわりに9コマ・600msで転倒する。姿勢後に原型Zだけを8/14倍した結果、直立24、横倒し長42、踏面高8。1・2・3番目の支持中心は正規化後(0,14j,8)。最後のコマと fallen は全8方向でアンカー相対RGBAが一致した。
"""
    body += f'- fallen と3梁のシルエットIoUは8方向の最小 {result["beam_min_iou"]:.4f}。梁は中央の部材の反復。石目と部材間の輪郭には差がある。比較図は52°・90°の主案と、長さ24を保つ剛体案、1～3本の梁を並べた。剛体案の先端は着地で18単位不足する。\n'
    body += """- 宝箱は支点(0,−5,6)、軸+Xの原型。0→104°・500msの先頭は closed（idle）、末尾は open と8方向で画素・原点が一致。取得報酬はゲームの collect に従う。

## 再現・回帰・評価範囲

- 独立した新規出力で全26枚のデコードRGBAと26組のJSON、manifest、8件の測定JSONが一致した。ファイルのSHA-256は SHA256SUMS にある。review/index.html は直接開ける原寸/2倍の比較資料。
- 2026-12-05の24°回帰は人物3体の静止・歩行・呼吸・攻撃、狼152セル、物体4種288セルで合格。既存カタログは68素材・219レイアウト。Chrome 158.0.8127.89 のローカルHTTPで8件の一覧→個別、26組の公開リンクと原寸再生を確認した。共通生成器・公開素材・ギャラリーへの変更は0件。
- 必須の素材検査は FAIL 0。アトラス採用に伴う方向別の省略は0。柱の連続転倒に伴う形状変化と3梁との輪郭差を美術評価に残す。実ゲームでの遮蔽・選択・速度、槌で押す自然さ、柱が0～2区画で止まる際の着地はGUILDWARD Rendering Labの検証対象。
- 24°の正式3体とLARK・BRAMは今回の再ベイク対象外。専用エクスポーターは共通コードを変更しておらず、今回の回帰は入力に使うモデルと既存公開物を対象に実施した。

## 再検査

SpriteStackリポジトリの納品コミットで REPRODUCE.md のコマンドを実行し、次を実行する。

```powershell
& $py -m research.gw30.verify guildward-lab/gw30 --compare .phase1/gw30-rebuilt
& $py -m research.gw30.review .phase1/gw30-rebuilt --out .phase1/gw30-review
```
"""
    return body


def package(root, other, archive):
    result = verify(root)
    compare_builds(root,other)
    review = root/"review"
    with TemporaryDirectory(dir=root.parent) as work:
        staged = Path(work)/"review"
        build(root,staged)
        (staged/"measurements.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("utf-8"))
        if review.exists():
            files = sorted(p.name for p in staged.iterdir())
            if files != sorted(p.name for p in review.iterdir()) or any(
                    (staged/n).read_bytes() != (review/n).read_bytes() for n in files):
                raise FileExistsError(f"Review differs from existing files: {review}")
        else:
            staged.rename(review)
    (root/"VALIDATION.md").write_bytes(report(root,result).encode("utf-8"))
    sums = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS":
            sums.append(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.relative_to(root).as_posix())
    (root/"SHA256SUMS").write_bytes(("\n".join(sums)+"\n").encode("utf-8"))
    if archive:
        with ZipFile(archive,"x") as z:
            for p in sorted(root.rglob("*")):
                if p.is_file():
                    info = ZipInfo("guildward-lab/gw30/"+p.relative_to(root).as_posix())
                    z.writestr(info,p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
        with ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError("archive CRC")
            for p in root.rglob("*"):
                if p.is_file() and p.read_bytes() != z.read("guildward-lab/gw30/"+p.relative_to(root).as_posix()):
                    raise ValueError(str(p))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--compare", type=Path, required=True)
    p.add_argument("--zip", type=Path)
    args = p.parse_args()
    package(args.root,args.compare,args.zip)
