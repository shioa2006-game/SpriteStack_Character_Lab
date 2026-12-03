# ハラボーの3形態

同じ人物の「ハラボー」「ヅラ化」「キム化」を、メインギャラリーの「形態」で切り替えられる。3形態で骨格、足元、カメラ、歩行の位相を共有する。再生中に髪と服を切り替えても、向きとコマを保つ。[個別ギャラリー](../../docs/viewer.html?id=harabo)

![ハラボー、ヅラ化、キム化の順に、静止8方向を2倍で並べた比較](compass.png)

## 原画から立体へ

横一文字の口と短い鼻を全形態でそろえ、額の生え際、前を開けた上着、外側へ張る黒い靴を残した。原画の通常形態は頭頂が y=59、顎が109、腰が164、靴底が208。ほぼ3頭身の比率を取り、カメラの仰角を14°にした。体と袖の所属は住民ハンスの上着、短い脚の支持区間はリコ、手ぶらの腕振りはダンを参照した。

| 形態 | 正面の手掛かり | 側面・背面に補った形 |
| --- | --- | --- |
| ハラボー | 広い額と左右のこめかみ、青灰の上着と淡いシャツ | 側頭部の毛を襟足へつなぎ、後ろからも頭頂の肌が見える |
| ヅラ化 | 額に水平にそろった短い前髪、平らな栗色の天面 | 前縁より後ろを長くして、丸みのある角形のかつらにした |
| キム化 | 本人の右へ流れる前髪、一筋の明色、紺の上着と青いパンツ | 分け目から斜めに明色を回し、右こめかみに毛束を落とした |

原画は正面のみ。襟足、ジャケットの背、靴の奥行きは上記の解釈で作った。肌の基本色は `#f6bd91`、通常・ヅラ化の上着は `#79849b`、キム化の上着は `#303c55`。元の単色面から立体用の影と明色を調整し、襟の折り返しは上着から派生させた。採色領域は人物内に限定し、原画のパネルや文字を除いた。[座標とランドマーク](../../characters/harabo/reference_regions.json) · [採色値と原画のSHA-256](../../characters/harabo/reference_palette.json) · [モデル生成](../../characters/harabo/build_model.py)

## ゲームでの使い方

通常形態は [assets/harabo](../../docs/assets/harabo/)、ヅラ化は [wig](../../docs/assets/harabo/wig/)、キム化は [kim](../../docs/assets/harabo/kim/)。どれも64×64 pxセル、足元アンカー (32, 57)。静止は1行8列。待機・歩行では上から S / SW / W / NW / N / NE / E / SE、時間は左から右へ進む。

| 動き | PNGとJSON | 1方向のコマ数 | 再生 |
| --- | --- | ---: | --- |
| 静止 | `idle.png` と `metadata.json` | 1 | 方向を選択 |
| 待機 | `breathe.png` と `breathe.json` | 4 | 3 fps、両足を固定 |
| 歩行 | `walk.png` と `walk.json` | 6 | 8 fps、1周期750 ms |

## 造形と再生の検証

- 初稿ではキム化のSEで前髪の下に瞳が1 pxしか残らなかった。こめかみの毛束を外側へ寄せ、額の斜線を上げた。3形態ともS・SW・SEの静止と待機4コマで、瞳の位置と面積が安定した。WとEでは前髪と頬の重なる順が変わり、Nでは通常形態の頭頂に肌色が残る。
- 歩行2・5コマ目で首と胴に隙間ができたため、首の芯を襟の内側まで延長した。ズボンは腰と腿の境界を上げ、膝を布地の内側へ移した。最終の6コマでは全身が連結し、支持足の靴底は z=0、遊脚は床から離れる。Wの5・6コマ目とEの2・3コマ目では、手前の遊脚が奥の支持足より画面下に出る。接地を担う側の靴底と床の投影差は8方向すべてで1 px以内。
- 公開先との静止照合は通常28、ヅラ化29、キム化29項目合格。歩行は各14項目合格。静止・歩行とも警告・失敗は0。歩行の二次動作検査は各1件SKIP。髪型と短い上着は体に固定した。攻撃クリップは設定しておらず、全モード用の `research.verify_attack` は3形態とも設定の `attack` キーを要求して対象外となる。
- 待機・歩行をデコードしたRGBA、JSON、GIFの画素と累積時間が書き出しと一致した。最小透明余白は静止・待機4 px、歩行3 px。回転GIFは3形態とも8方向を各350 ms表示する。
- ローカルHTTPのChromeでキャラクター一覧からカードを開き、「未所属」で表示され「GUILDWARD」で除外されることを確認した。原寸・速度1で向きと形態を切り替えながら、静止24、待機96、歩行144セルのCanvasを配布PNGと画素照合した。待機・歩行は2周の継ぎ目までコマが順に進み、各形態のPNG・JSON・GIFのリンクが開いた。台帳検証は68素材・219シート構成で合格。

## 再生成と照合

リポジトリ直下で実行する。各形態のNPZは収録済み。モデルを編集した場合は、生成した `materials.npz` と `part_ids.npz` を対象形態のソースにコピーしてからベイクする。公開用に書き出すのは、各動作のPNG・JSON・GIFの9ファイル。

```powershell
$py = '.venv/Scripts/python.exe'
$work = Join-Path '.phase1' ('harabo-' + [guid]::NewGuid())
foreach ($form in 'normal','wig','kim') {
    $src = "characters/harabo/$form"
    $out = "$work/$form"
    & $py -m characters.harabo.build_model --form $form --out "$out/model"
    & $py -m spritestack --character "$src/character.json" --modes idle --out "$out/idle"
    & $py -m research.verify_character --character "$src/character.json" --out "$out/idle"
    & $py -m spritestack --character "$src/character.json" --out "$out/motion"
    & $py -m research.verify_walk --character "$src/character.json" --out "$out/motion"
    & $py -m research.export_loops --neutral "$out/idle" --animated "$out/motion" --out "$out/assets"
    & $py -m research.adventurers.turntable "$out/assets"
    & $py -m research.verify_loops --character "$src/character.json" --out "$out/motion" --published "$out/assets"
    & $py -m research.guildhall.staff.pose_check --character "$src/character.json" --out "$out/motion"
}
node research/verify_catalog.cjs
```

原画を再採色する場合は `python -m characters.harabo.sample_reference --image <原画のパス> --out <作業先のJSON>` を使う。
