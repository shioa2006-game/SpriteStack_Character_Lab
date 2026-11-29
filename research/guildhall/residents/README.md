# GUILDWARD の住民5人

原寸の8方向比較。最下段は同じ足元線に立つミモザ、ツル、ハンス、ボロ、ペック、ヨシノ、ドーラ、トンボ。すべてのセルを64×64 pxで切り出した。

![住民5人の8方向とギルド職員との体格比較](compass.png)

![名前非表示・原寸420×258のギルド入口](guildhall.png)

[職員3人と住民5人の比較配置](../../../docs/guildhall.html?scene=residents)は入口視点・原寸で開く。通常の広間の「住民5人と職員を比較」からも切り替えられる。

## 造形と材質

ローカルの `ONE_PROMPT_WORLDS`（`c94eb4c`）の `beyond2/js/data.js` で名前・役割・共通の絵のキーを確認し、`beyond2/js/sprites.js` の `HANS_F / KID_F / MINER_F / ELDER_F / TURU_F` と `PAL` を配色の出発点にした。元の代表色は [source_palette.json](source_palette.json) に記録した。各人物の `palette_provenance.json` が材質と原作の色記号を結び、`character.json` のパレットがゲーム用の影・基本色・明色と材質グループを定義する。

| 人物・素材ID | 立体で作った目印 | 差分制作で使う箇所 |
| --- | --- | --- |
| ハンス `hans` | 前縁を上げた楕円の麦わら帽子、開いた襟、畑着の胸ポケット | ゴヘイ用には `hat / hatband / jacket` を差し替えられる |
| ペック `kid` | 片側へ倒れる赤い帽子、あおった顔、短い前腕と黄の丸い上着 | ミツ用の `hat / hair / jacket` を分離 |
| ボロ `miner` | 黄の丸い作業帽に灰色の短い縁と中央の筋。幅広い肩、巻いた袖、開いた靴 | 原作でボロとダンが共有する `miner` をそのまま再利用できる |
| ヨシノ `elder` | 灰髪をうなじに集め、長衣の上に肩掛けを重ねた。木の杖は本人の右手 | ヒバ用に `robe` と `shawl` を分離。肩掛けは長衣と別の形状 |
| ツル `turu` | 赤い手ぬぐいに後ろ結びと二本の垂れ、灰色のこめかみ、藍の打ち合わせと生成りの前掛け | オタネ用の `kerchief / hair / coat` は前掛けと独立 |

## 原寸を見て直した箇所

- ハンスとボロの初稿は、横から見るとつばの奥行きが近かった。ハンスのつばの左右半径を5.70から6.75、前後半径を4.60から5.58モデル単位に広げ、前縁を上げた。目が見えるまま、後ろ姿にも水平な麦わらの縁が残る。ボロは半球と短い鉄色の縁、腕の太さで識別できる。
- ペックは最初から脚と肩幅を短く設計した。大人と並べると頭身差は十分だったが、横向きの吸気で黄の胴が袖の裏に隠れた。上着の前後半径を1.74から2.02に増やして、胸と袖の間にも黄の面を残した。
- ヨシノは斜め前で衣と杖の間に床が見えるよう、右の握りを体の外へ1.20モデル単位出した。次に頭を少し上げ、うなじの髪を高くまとめた。肩掛けが呼吸しても、灰髪の輪郭と目元が4コマを通して安定した。
- ツルはこめかみの灰髪を前に出し、後ろ結びの結び目と二本の先を太くした。入口では手ぬぐいの明色が受付台になじんだため、赤を深くして手前右へ配置した。受付の奥にいるミモザとは、髪と両肩だけでも見分けられる。

原画のない段階でも、短い四肢、長衣の裾、作業帽の丸い頂部はモデル寸法で決められた。つばの前後幅、上着の厚み、杖と衣の隙間は、同じ床に並べて横・斜めを見て決まった。全員の静止・待機で格子の水平原点をそろえ、Eの静止から待機に移る際に帽子の縁の画素が切り替わる現象も解消した。

### ヨシノの両目とハンスのつば裏

左は `078b05e`、右は修正後。各組の左側が64×64セルの原寸、右側が同じ位置で切り出した顔の6倍拡大。

![ヨシノの正面、ハンスの西・東向きの修正前後。原寸と6倍](eyes-and-brim.png)

- **ヨシノ**　正面の瞳は画面左が1画素、右が2段にわたる3画素だった。モデルの目の中心をそれぞれ顔の中心から1.24単位に寄せ、顔の仰きを7°から8°にした。目尻のしわは瞳の外側へ下げ、頬に近い色にした。修正後のSでは両目とも高さ1×幅2画素で、静止と待機4コマすべてで同じ高さに並ぶ。SW・SEでも奥の目が残り、呼吸中の瞳の画素位置が一致した。
- **ハンス**　色だけを変えた試作では、横から見ると縁の影が途切れて頬との境が弱かった。左右のつば先を最大0.65モデル単位持ち上げ、裏面の黄褐色を編み縁の下まで回した。明るい麦わらの上面と、暖かい肌色の頬がその帯を挟む。W・Eでつば裏はそれぞれ45・46画素、頬の色は両方向で9画素。各4コマで位置も一致した。S・SW・SEで見える瞳はそれぞれ4・3・3画素。

公開先との静止照合は2体計57項目が合格し、警告・失敗・スキップ各0。待機は足の固定、杖先と握りの固定、静止とF1の一致、GIFの色・コマ時間を検証した。個別ギャラリーでも両者の静止16枚と待機64枚を原寸表示し、全方向を3 fpsで各3周再生して公開PNGと照合した。

## 検証結果

| 素材 | Sの輪郭（幅×高さ、px） | 待機全32コマの最小透明余白 | 公開先との静止照合を含むPASS数 |
| --- | --- | --- | --- |
| ハンス | 22×45 | 4 px | 28 |
| ペック | 14×34 | 4 px | 26 |
| ボロ | 24×43 | 3 px | 26 |
| ヨシノ（杖を含む） | 23×41 | 1 px | 29 |
| ツル | 17×40 | 4 px | 27 |

5体の静止検証は警告・失敗・スキップ各0。全員の待機F1が静止とRGBA一致し、両足の占有ボクセルは4コマ同一。正面と斜め前の目元、8方向の帽子・灰髪・手ぬぐいの可視画素もコマ間で一致した。待機GIFは全4コマの色と累積時間、静止GIFは全8方向の表示画素と各350 msを照合した。

ヨシノの右手は共通リグの任意設定 `breathe.planted_hands` で握りを固定し、従来の二節IKで肘を曲げる。4コマを通じて杖先はモデル座標 `(-8.55, 2.29, 0)`、床に触れる5ボクセルの位置は同一。右手と杖は全コマで23面が接触し、右肩・肘・手首もつながっている。

Chromeの GUILDWARD → NPC で5枚のカードを個別に開き、原寸・速度1の全8方向を各3周再生した。表示した静止40枚・待機160枚を公開シートの対応セルと照合した。名前を消した比較広間も8視点で表示し、入口では3周のループを確認した。記録画像は入口のCanvasと同じ420×258 px。台帳検証は47素材・118レイアウトが合格した。

共通リグの回帰では、正式3体の静止・歩行・攻撃、既存冒険者5体と職員3体の静止・待機のRGBAとメタデータが公開素材に一致した。LARKの旧出力との照合、BRAMの再生成・接地・装備検証も合格した。正式サンプルの既知の警告はMARENとCRYSTAL MAGEの部位断片、およびCRYSTAL MAGEの斜め歩行時の目の画素数。通常の広間の入口も従来の原寸記録と画素一致した。

## 再生成

リポジトリのルートで実行する。試作ごとに新しい作業先を作り、その中で静止、待機、公開の順に進める。`still` は各生成コードから立体を作り、形状・部位のNPZを当該人物のソースへ反映して静止専用ベイクを検査する。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$run = Join-Path $PWD ('.phase1/residents-' + [guid]::NewGuid())
& $py -m research.guildhall.residents.build still $run
& $py -m research.guildhall.residents.compare --work $run --out "$run/compass.png"
& $py -m research.guildhall.residents.build motion $run
& $py -m research.guildhall.residents.build publish $run
node research/verify_catalog.cjs
```

`motion` は共通の `motions/breathe.json` から待機を生成し、足・装備・各方向の4コマ・余白・GIFの色と時間・顔や帽子を検査する。`publish` が各人の `idle.png / idle.gif / metadata.json / breathe.png / breathe.gif / breathe.json` を公開先へ反映し、公開先に対して静止・待機を再照合する。

ヨシノとハンスだけを再生成する際は、各 `build` コマンドの末尾に `--ids elder hans` を付ける。修正前後の図は上の `$run` に基準コミットの静止画を取り出し、公開済みの新しいシートと比較して作る。

```powershell
git archive --format=zip "--output=$run/before.zip" 078b05e docs/assets/elder/idle.png docs/assets/hans/idle.png
Expand-Archive -LiteralPath "$run/before.zip" -DestinationPath "$run/before"
& $py -m research.guildhall.residents.compare --before "$run/before/docs/assets" --out "$run/eyes-and-brim.png"
```

ブラウザ検査では2つのPowerShellを使う。一方でローカルHTTPを起動する。

```powershell
.venv/Scripts/python.exe -m http.server 8000 --bind 127.0.0.1 --directory docs
```

もう一方では、Playwrightを利用できる状態の同じ仮想環境で検査する。このPCではベースPythonに導入済みのPlaywrightを読み込める。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$check = "import runpy, sys; from pathlib import Path; sys.path.append(str(Path(sys.base_prefix)/'Lib/site-packages')); runpy.run_module('research.guildhall.staff.browser_check', run_name='__main__')"
& $py -c $check --residents --url http://127.0.0.1:8000 --browser "C:/Program Files/Google/Chrome/Application/chrome.exe" --out "$run/browser"
```
