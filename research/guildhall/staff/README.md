# 風見鶏ギルドの受付・広間・鍛冶場

入口から見て、受付のミモザは両手を腰の前に重ねて微笑む。広間のドーラは片眉を上げ、左脇に帳面を抱えて報告を待つ。金床の奥では、トンボが右の槌を下げてこちらに顔を向ける。下は名前表示を消したブラウザのCanvas。1画素をそのまま1画素で保存した。[入口の静止画・420×258 px](guildhall.png) · [通常表示・2倍](guildhall-2x.png) · [広間を開く](../../../docs/guildhall.html)

![名前を消したギルド入口。3人が持ち場で呼吸する4コマ](guildhall-loop.png)

## 原寸で見て直した点

各組の上段は `ce5b43b`、下段は改修後。左は正面・南西・南東の全身を原寸、右は同じセルの同じ範囲を最近傍で3倍にした。体の向き、縮尺、足元をそろえて比較できる。

![ミモザ、トンボ、ドーラの修正前後。正面と斜め2方向の全身と顔](before-after.png)

- **ミモザ**　眼鏡と両手の紙を外し、両肘を下げて左の掌に右の指をのせた。前髪を分け、頬を囲む毛束の内側を濃くして、緑の瞳と暖色の口元を分けた。微笑みは正面と斜めの3方向とも4 pxで、4コマを通して同じ位置に見える。受付では天板がスカートを隠し、白花・深緑のリボン・若草の肩・胸当てが上に残る。[立体モデル](../../../characters/mimoza/build_model.py) · [待機GIF](../../../docs/assets/mimoza/breathe.gif)
- **トンボ**　輪形金具を外し、左肘を伸ばして掌を前掛けの脇へ下ろした。顔を正面に戻し、顎を少し引いた。入口で目元がひげに埋もれたため、白目を添えて瞳を上げ、口ひげと鼻の間に肌を出した。左右の房は胸元の真鍮で束ね、その下に黒い房をひとつ残した。正面は留め金が5 px、斜めは4 px、横は1 px。横顔でも顎の前に厚みがある。右の槌は腿の横にあり、Wでは胴の向こうに一部が隠れる。[立体モデル](../../../characters/tonbo/build_model.py) · [待機GIF](../../../docs/assets/tonbo/breathe.gif)
- **ドーラ**　本人の左耳を出し、赤銅の前髪を右頬へ流した。立ち襟を前で開き、顎の両脇に生成りのシャツを見せた。眼帯の紐はこめかみで毛束に沿わせた。Eでは眼帯と紐が計9 px、Wでは計6 pxあり、全コマで同じ位置に残る。帳面は革表紙の間に明るい小口を出し、木床の上でも腰に張った右肘と左の本を分けて読める。Sの小口は10〜11 px。[立体モデル](../../../characters/dora/build_model.py) · [待機GIF](../../../docs/assets/dora/breathe.gif)

### ミモザのボブと瞳

上段が `986c82a`、下段が再調整後。S・NW・N・NEの静止セルから同じ位置を切り出し、4倍で並べた。

![ミモザの正面と後ろ3方向。上段が修正前、下段が修正後](mimoza-bob.png)

正面の瞳は画面左が縦2画素、右が2×2画素に見えていた。瞳を少し内寄りにして幅と厚みを調整した結果、両目とも2×2画素になった。待機4コマでも中心線からの距離と画素の並びが左右でそろう。`quality.json` の `mirror_rows` でSの瞳を照合する。

後ろ3方向では、横に広く見えていたボブの頂を丸くし、襟足へ内巻きに落ちる毛束を作った。幅は髪色だけで測っていずれも13 px。静止時の高さはNW・NEが13→16 px、Nが12→16 pxになった。原寸で回すと、頭頂・後頭部・襟足が一続きに見える。

### ドーラの右眼帯

左が `986c82a`、右が再調整後。正面の全身を原寸、同じセルの顔を6倍で並べた。

![ドーラの正面。左目の瞳と右眼帯の中心が同じ高さにそろう](dora-eyepatch.png)

旧版は眼帯の上端が左の瞳と同じ段から始まり、下端が頬にかかっていた。黒革の当て布を眼窩に沿わせて丸くし、上端を1 px上げた。Sの当て布は上から2・4・4・2 pxの輪郭を持つ。額へ斜めに掛かる紐は少し明るい革色にし、斜めからも左眉が見える位置に通した。

待機4コマとも左の瞳はセルの19〜20行、当て布は18〜21行に収まる（0始まり）。中心はどちらも19.5行。検証では紐と当て布を別材質で測り、当て布単独の面積12 px、輪郭の安定、瞳との高さの一致を確かめる。

## 8方向と入口での重なり

列は S / SW / W / NW / N / NE / E / SE。すべて64×64 px、足元 (32, 57)、仰角24°、1.50 px／モデル単位。横線が足元を通る。細い肩から裾が広がるミモザ、長い革上着のドーラ、肩と足幅の広いトンボを、ナギとガルドと同じ床面に並べた。

![ミモザ、ドーラ、トンボ、ナギ、ガルドの静止8方向を同一縮尺で比較](compass.png)

背面ではミモザの前掛けの交差紐と腰の結び目、ドーラの立ち襟と割れた裾、トンボの革紐と左右の前腕が見える。一人につき一つの立体を回して描画し、帳面は左手、槌は右手のリグに取り付けた。原画の採色範囲・採色値・調整理由は各人物の `reference_regions.json`、`reference_palette.json`、`palette_provenance.json` に収録した。原画は1998×1125 px、SHA-256 は `5d76fe014800380f2c0f0f14013846ea8681b978bf95dd1e6b94f7e7423ff10b`。

入口視点SWでは3人ともカメラに正面を向ける。ブラウザの床アンカーに人物の部位IDと家具アトラスを重ねて4コマを確認した。ミモザの頭部とカウンターの重複は各0 px。右の槌と金床の最寄りの不透明画素は格子距離で5・5・6・6 px離れ、画面にも床の隙間が見える。このため3人と家具は既存の位置を採用した。[配置・向き](../../../docs/studies/guildhall/room.json)

## 自動検証と通常速度での再生

| 人物 | 静止検査 | 占有ボクセル | 最小余白（静止／待機） | 待機4コマの接触面数 |
| --- | ---: | ---: | --- | --- |
| ミモザ | 28 PASS | 6,536 | 4 / 4 px | 左右の掌 19・22・19・19 |
| トンボ | 29 PASS | 10,133 | 3 / 3 px | 右手と槌 各21 |
| ドーラ | 33 PASS | 8,954 | 3 / 3 px | 左手と帳面 各53 |

静止検査は計90件、WARNING・FAIL・SKIP は各0。再生成した立体・静止画と公開物を照合した。待機はナギと同じ3 fpsの4コマで、両足のボクセルは全コマで静止と一致する。各方向のF1は静止と同じRGBA、F1〜F4はすべて異なる。ミモザの試作ではF3とF4が同じ画素になったため、胸の傾きと上下幅を調整した。手を重ねたまま吸気・呼気が区別できる。

`verify_loops` で姿勢、接地、持ち手、GIFの画素と時間、モーションJSONを照合した。追加の `pose_check` は `quality.json` の `stable_mask` が指定する方向について、顔の部位・材質が占める画素の位置をF1と照合する。ミモザの両手の接触も各姿勢の立体で確認する。静止GIFは8方向を各350 ms、待機GIFは330・340・330・330 ms。

Chromeで GUILDWARD → NPC の各カードを開き、原寸・速度1で全8方向を各3周再生した。静止24枚と待機96枚が公開PNGの該当セルに画素一致し、24ループすべてがF4からF1に戻る。広間も全8視点を開き、名前非表示の入口で3周を確認した。原寸と2倍の画面記録は実際のCanvasと一致する。台帳検証は42素材・108レイアウトで合格。

## 再生成

リポジトリのルートで実行する。立体を編集した場合は、第1のループで生成した2個のNPZを当該人物のディレクトリへ反映してからベイクする。静止8方向を確認した後、第2のループで待機を生成する。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$run = Join-Path $PWD ('.phase1/guild-staff-' + [guid]::NewGuid())
$staff = 'mimoza','tonbo','dora'
foreach ($id in $staff) {
    $cfg = "characters/$id/character.json"
    $out = "$run/$id"
    & $py -W error::RuntimeWarning -m "characters.$id.build_model" --out "$out/model"
    & $py -m spritestack --character $cfg --modes idle --out "$out/idle"
    & $py -m research.verify_character --character $cfg --out "$out/idle" --published "docs/assets/$id"
}
& $py -m research.guildhall.staff.compare --work $run --out "$run/compass.png"
git archive --format=zip "--output=$run/before.zip" ce5b43b docs/assets/mimoza docs/assets/tonbo docs/assets/dora
Expand-Archive -LiteralPath "$run/before.zip" -DestinationPath "$run/before"
& $py -m research.guildhall.staff.compare --before "$run/before/docs/assets" --work $run --out "$run/before-after.png"

foreach ($id in $staff) {
    $cfg = "characters/$id/character.json"
    $out = "$run/$id"
    & $py -m spritestack --character $cfg --out "$out/motion"
    & $py -m research.export_loops --neutral "$out/idle" --animated "$out/motion" --out "$out/assets"
    & $py -m research.adventurers.turntable "$out/assets"
    & $py -m research.verify_loops --character $cfg --out "$out/motion" --published "docs/assets/$id"
    & $py -m research.guildhall.staff.pose_check --character $cfg --out "$out/motion"
}
node research/verify_catalog.cjs
```

各人物の公開物は `idle.png`、`idle.gif`、`metadata.json`、`breathe.png`、`breathe.gif`、`breathe.json` の6点。採用版は `$out/assets` からこの6点を `docs/assets/<id>/` に反映し、公開先に対して再検査する。

ブラウザ検査にはPlaywrightを利用できるPythonとChromeを使う。ルートREADMEの手順で `docs/` のローカルHTTPを起動してから実行する。記録に使う `guildhall.png`、`guildhall-2x.png`、`guildhall-loop.png` はこの検査の出力。

```powershell
python -m research.guildhall.staff.browser_check --url http://127.0.0.1:8000 --browser "C:/Program Files/Google/Chrome/Application/chrome.exe" --out "$run/browser"
```
