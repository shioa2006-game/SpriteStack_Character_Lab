# 風見鶏ギルドの受付・広間・鍛冶場

入口から右奥を見ると、ミモザが天板の向こうから一枚の依頼票を差し出す。中央には腰に右手を当てたドーラ、その手前には金床の奥で輪金具を掲げるトンボがいる。下の画像は広間のCanvasを名前非表示・原寸で一巡させたもの。木の床を含めてブラウザの表示画素を保存した。[広間](../../../docs/guildhall.html) · [静止画・原寸](guildhall.png) · [広間の通常表示・2倍](guildhall-2x.png)

![受付のミモザ、広間のドーラ、金床の奥のトンボ。原寸での4コマ待機](guildhall-loop.png)

## 同じ床面での造形比較

列は S / SW / W / NW / N / NE / E / SE。すべて64×64 px、足元 (32, 57)、仰角24°、1.50 px／モデル単位。各行の横線が足元を通る。紙先や輪の高さを含めて、シートの1画素を図の1画素として配置した。

![上からミモザ、ドーラ、トンボ、ナギ、ガルド。各8方向の静止姿勢](compass.png)

| 人物 | 頭頂・肩の関節間隔（モデル単位） | 立体と原寸で残した特徴 |
| --- | --- | --- |
| [ミモザ](../../../characters/mimoza/) | 28.0・5.8 | 頬を包む蜂蜜色のボブ、開いたレンズを囲む丸縁、右こめかみの白花と深緑のリボン。スカートの円い裾に生成りの前掛けを重ね、背面には交差する紐と結び目を回した。左腕の束は端をずらした3枚、差し出す右の1枚は縁が少し反る。 |
| [ドーラ](../../../characters/dora/) | 32.0・7.3 | 赤銅色の毛束を後頭部へ流し、右目から額へ眼帯の紐を通した。立ち襟から続く暗い革の背を左右の長い裾に分け、胴を取り巻く赤い腰布を背中でも見せた。左脇の依頼帳は革表紙2枚、小口、背表紙、四隅の金具から成る。 |
| [トンボ](../../../characters/tonbo/) | 27.5・9.3 | 剃った頭を左へ32°、上へ11°向け、口ひげから胸へ太い房を伸ばした。先に金の留め輪と短い房を残した。飴色の前掛けは背で革紐が交差する。右の短柄槌には厚みのある打面、左の輪には貫通穴がある。 |

ナギは頭頂28.5・肩幅6.1、ガルドは33.5・10.7。ミモザはナギ程度の背丈で肩を細く、トンボは同じ程度の背丈で肩と足幅を広くした。ドーラの縦の印象は脚の長さと立てた胸で作った。前開きの衣装はナギ、脇に抱える本はCRYSTAL MAGE、槌の握りと前腕の量感はガルドを参照した。

原画は1998×1125 px、SHA-256 は `5d76fe014800380f2c0f0f14013846ea8681b978bf95dd1e6b94f7e7423ff10b`。各人物の `reference_regions.json` に矩形と目印、`reference_palette.json` に採色値、`palette_provenance.json` に採用理由を収録した。ミモザの腰紐は採色基準色 #3c3e37 から #42644a に寄せ、前掛けの上下を深緑で区切った。ドーラの腰布は #95504d から #b44740 にして木床でも赤を保ち、トンボのひげは #645655 から #3e3536 に沈めて革胸当てとの境を作った。背面の紐、襟、毛束の流れは正面の留め方から補った。

## 原寸で見て直した点

- **ミモザ**　初稿のSでは眼鏡の下縁が太く、吸気で両眼の可視合計が1 pxになった。縁を細くし、頭の胸への追従率を0.15にした。採用版はSの全4コマで丸縁23 px・瞳4 px、SWとSEで瞳各5 px。腕と紙先は呼吸に乗って動く。NWでは紙面が2〜3 pxまで細まり、差し出す袖と反対側の紙束が姿勢の手掛かりになる。
- **ドーラ**　初稿では本が上着と同じ暗い塊になった。表紙間の小口を露出させ、左肘を外へ回して指が表紙の手前に来るようにした。Sの全4コマで眼帯15 px、赤い腰布52〜64 px、本83〜85 px。手と本は全コマで20面接触する。背を向けると本は画面左に回る。
- **トンボ**　SWで金具が頭に重なったため左手を上・外へ移し、輪の面を起こして穴を広げた。Sの穴は4コマで10・6・8・9 px。SWとSEでも最低1 pxの抜けが残る。W・Eでは縁が細くなり、顔を向けた先に肘と手が上がる輪郭で検分の姿勢を読める。左手首の回転は最大10.8°。槌頭の下端は床上4.5〜5.0単位に収まる。

ナギの呼吸クリップを3人で共有し、吸気と呼気で胸の傾きを変えた。ミモザの右手首とトンボの左手首には小さな回転を加え、両足を全コマ固定した。静止は8方向を横一列、待機は方向ごとに4列、3 fpsでループする。[ミモザの待機](../../../docs/assets/mimoza/breathe.gif) · [ドーラの待機](../../../docs/assets/dora/breathe.gif) · [トンボの待機](../../../docs/assets/tonbo/breathe.gif)

## 名前を消した入口画面

入口視点SWで3人が来訪者側を向く。初回配置では台の縁がミモザの紙を9〜21 px隠し、トンボの体が金床を隠した。設備を据えたまま、ミモザを (8.76, 0.90)、ドーラを (6.55, 4.00)、トンボを (8.75, 4.62) に置いた。受付の足は天板の奥に隠れ、髪・顔・差し出す紙先が見える。ドーラは空いた板床を背に、赤い腰布の両側に肘と本が分かれる。[室内配置と向き](../../../docs/studies/guildhall/room.json)

公開シートと同じベイクの部位IDを入口の床アンカーに置き、実際の家具アトラスの不透明画素と重ねた。4コマで右手の紙は59〜61 pxあり、カウンターとの重複は各0 px。トンボの槌と金床の最も近い画素中心は縦横斜めの格子距離で4〜5 px離れる。原寸画面では槌の下に床が見え、金床の尖った先端も残る。視点を回すと人物と家具の前後は床の奥行きに従って入れ替わる。初見プレイヤーを対象にした識別率は未計測。

## 検証

| 人物 | 静止検査 | 占有ボクセル | 最小余白（静止／待機） | 待機中の手と装備の最小接触面数 |
| --- | --- | ---: | --- | --- |
| ミモザ | 30 PASS | 6,426 | 4 / 4 px | 右の紙3、左の束31 |
| ドーラ | 28 PASS | 8,651 | 3 / 3 px | 左の帳面20 |
| トンボ | 29 PASS | 10,301 | 3 / 3 px | 右の槌17、左の輪20 |

3人の最終静止検査はいずれも WARNING・FAIL・SKIP が0。待機は各方向4枚が異なり、F1はその方向の静止とRGBAが一致する。前後を含む全4区間を原寸で確認した。左右の靴のボクセル位置は全コマで静止と一致し、装備の手からの距離・接触を維持する。別出力のPNG・JSONと待機GIFの画素・時間を公開物に照合した。静止GIFは8方向を各350 ms、待機GIFは330・340・330・330 ms。

Chromeのプロジェクト内NPCカードから個別ビューアを開き、原寸・速度1で24方向ループを実時間再生した。静止24枚・待機96枚のCanvasをPNGと画素照合し、各方向で4→1を含む一巡を確認した。広間は全8視点と通常2倍・原寸、従来の設備7種は104個のビューアセルを確認した。

共通リグは歩行設定を省略できるようにした。頭の追従率・手首回転は待機の個別設定。基準版 `fcc90ed` の正式3体と既存冒険者5人を再ベイクし、静止・歩行・攻撃、および冒険者の待機のRGBAと公開JSONを照合した。LARK・BRAMの回帰検査も通過した。既知の警告はMARENとCRYSTAL MAGEの静止の部位分断、CRYSTAL MAGEのSW・SE歩行中の目の画素数変化。既存冒険者5人は個別ギャラリーで全モーションの表示も確認した。

## 再生成

リポジトリのルートで実行する。新しい出力先でベイクし、同梱した素材と照合する。立体を編集したときはモデル生成の直後に、新しい `materials.npz` と `part_ids.npz` を該当人物のディレクトリへ反映してからベイクする。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$run = Join-Path $PWD ('.phase1/guild-staff-' + [guid]::NewGuid())
foreach ($id in 'mimoza','dora','tonbo') {
    $cfg = "characters/$id/character.json"
    $out = "$run/$id"
    $pub = "docs/assets/$id"
    & $py -W error::RuntimeWarning -m "characters.$id.build_model" --out "$out/model"
    & $py -m spritestack --character $cfg --modes idle --out "$out/idle"
    & $py -m spritestack --character $cfg --out "$out/motion"
    & $py -m research.export_loops --neutral "$out/idle" --animated "$out/motion" --out "$out/assets"
    & $py -m research.adventurers.turntable "$out/assets"
    & $py -m research.verify_character --character $cfg --out "$out/idle" --published $pub
    & $py -m research.verify_loops --character $cfg --out "$out/motion" --published $pub
}
& $py -m research.guildhall.staff.compare --out "$run/compass.png"
node research/verify_catalog.cjs
```

各人物の公開物は `idle.png, idle.gif, metadata.json, breathe.png, breathe.gif, breathe.json` の6点。原画からの採色は `characters.maren.extract_reference` に原画と各 `reference_regions.json` を指定して再現できる。

広間と個別ビューアの検査ではPlaywrightを利用できるPythonとChromeを使う。先にルートREADMEのローカルHTTPを起動してから実行する。画面記録はチェック時の実際のブラウザから生成する。

```powershell
python -m research.guildhall.staff.browser_check --url http://127.0.0.1:8000 --browser "C:/Program Files/Google/Chrome/Application/chrome.exe" --out "$run/browser"
```
