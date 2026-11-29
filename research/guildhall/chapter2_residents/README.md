# GUILDWARD の湖の一家、風守りの里長、関所の番頭、石切り場の鉱夫

6人とも64×64 px、足元 (32, 57)、仰角24°、1.50 px／モデル単位。各行は左から S / SW / W / NW / N / NE / E / SE。横線は全員共通の足元アンカーを通る。

![6人の静止8方向・原寸](compass.png)

## 原作と Asset Lab の対応

ローカルの `ONE_PROMPT_WORLDS`（`c94eb4c`）の `beyond2/js/data.js` で人物と場面、`beyond2/js/sprites.js` で描画キーと色を確認した。下表の色は原作の代表色。各素材の `build_model.py` の `COLORS` には色記号と、原寸用に調整した影・基本色・明色を記載した。

| 人物 | 原作の人物ID | 原作の描画キー | Lab 素材ID | 立体の流用元 | 原作の主な色 |
| --- | --- | --- | --- | --- | --- |
| ゴヘイ | `gohei` | `fisher` | `fisher` | ハンス `hans` | 帽子 #2e4a6a、上着 #c8b890、ズボン #7a5a3a |
| ミツ | `mitsu` | `mitsu` | `mitsu` | ペック `kid` | 帽子 #2e4a6a、髪 #2a1e1a、上着 #d89040、ズボン #5a4a3a |
| ヒバ | `hiba` | `hiba` | `hiba` | ヨシノ `elder` | 長衣 PAL.V #243a84、肩掛け PAL.K #f2c14e |
| オタネ | `otane` | `otane` | `otane` | ツル `turu` | 手ぬぐい #7a5a8a・#4a3a5a、髪 #3a2a2a、上着 #5a6a8a、前掛け #e0d8c8 |
| ハンゾウ | `hanzo` | `hanzo` | `hanzo` | トンボ `tonbo` | 仕事着 #8a7a5a、帯 #3a4a5a、襟・袖口 #c8c0b0 |
| ダン | `dan` | `miner` | `dan` | ボロ `miner` | ボロと同じ材質・リグ・待機 |
| ボロ（比較用） | `bolo` | `miner` | `miner` | 既存モデル | 黄の作業帽、灰の仕事着、茶のズボン |

湖の救助場面ではゴヘイとミツに配置ID `fa` と `fb` を使う。オタネの原作での登場は帰還会話。比較用の広間には家族3人とも置いた。

## 静止で決めた形と配色

![雪・氷・里・帰還会話・木床・石切り場での原寸比較](families.png)

- **ゴヘイとミツ**は帽子の基本色をそろえた。Sで帽子から靴底までが45 pxと34 px。雪色の面ではゴヘイの生成りの肩に影が残り、氷色の面ではW・Eとも紺のつば裏の下に頬が9 pxずつ見える。ハンスのつば裏は親の立体を直接使う。
- **ヒバ**の右手、杖、灰髪、瞳はヨシノと同じ立体。Sの瞳は左右2 pxずつで、待機4コマとも同じ位置。肩掛けは後ろ斜めでも胸部材質だけで42 px以上が残る。右手の握りと杖先の接地面も4コマで一致した。
- **オタネ**は最初の正面比較で、暗い前髪が目に近く見えた。額の中央だけ髪を手ぬぐいに収め、左右のこめかみには暗い毛束を残した。S・SW・SEで瞳の5 pxは各方向の4コマを通して固定される。
- **ハンゾウ**はトンボの脚、胴、顔を共用し、腿が見える丈の合わせ上着と短い顎ひげを組んだ。木床で横向きを比較して顎先に小さく厚みを足した。正面ではひげの濃色23 pxが固定され、ひげの下に明るい襟、帯、分かれた左右の脚が見える。両手と前腕は全コマで接している。
- **ダン**はボロの生成関数で同じ立体を組む。比較図の最下段は左の2人が同じSW、右の2人がWとSE。それぞれの公開ディレクトリから個別に切り出した。

## 比較用の広間

![名前非表示の入口、420×258 px](guildhall.png)

入口から見ると手前でダンの足元にヒバが重なったため、2人の立ち位置をずらした。中央左のボロはSW、ダンはEを向く。奥にはハンゾウとトンボを並べた。ギャラリーでは GUILDWARD → NPC から各人の静止・待機を選べる。[広間で8人を比較](../../../docs/guildhall.html?scene=chapter2)

## 再生成

各人物の `characters/<id>/build_model.py` が親モデルと差分の正本。静止生成時に現在の親の材質・リグ・待機・品質条件を読み込み、各人の標準形式の `character.json`、`quality.json`、`palette_provenance.json` と2つの立体配列を更新する。これらを使えば共通ベイカーからも直接再描画できる。

リポジトリ直下のPowerShellで実行する。ベイク先には新しいディレクトリ名を使う。1人だけなら `$ids` をその素材IDにする。

```powershell
$py = '.venv/Scripts/python.exe'
$run = '.phase1/lake-review'
$ids = 'fisher','mitsu','hiba','otane','hanzo','dan'
& $py -m research.guildhall.residents.build still $run --ids @ids
& $py -m research.guildhall.chapter2_residents.compare --work $run --out "$run/stills"
& $py -m research.guildhall.residents.build motion $run --ids @ids
& $py -m research.guildhall.residents.build publish $run --ids @ids
& $py -m research.guildhall.chapter2_residents.compare --out research/guildhall/chapter2_residents
& $py -m research.guildhall.chapter2_residents.regression "$run/parents"
node research/verify_catalog.cjs
```

原寸再生の検査はローカルHTTPで行う。まず別のPowerShellで `.venv/Scripts/python.exe -m http.server 8000 --bind 127.0.0.1 --directory docs` を起動し、次を実行する。検査先の `guildhall.png` が原寸の入口画面。

```powershell
$check = "import runpy,sys; from pathlib import Path; sys.path.append(str(Path(sys.base_prefix)/'Lib/site-packages')); runpy.run_module('research.guildhall.staff.browser_check',run_name='__main__')"
& $py -c $check --chapter2 --url http://127.0.0.1:8000 --browser "C:/Program Files/Google/Chrome/Application/chrome.exe" --out "$run/browser"
```

## 検証結果

- 公開先への静止検証はゴヘイ28、ミツ26、ヒバ30、オタネ27、ハンゾウ27、ダン26項目がPASS。全員で WARNING / FAIL / SKIP は0。公開前の試作では公開先との比較を意図的に省き、公開後に実行した。
- 全6体で静止48セル、待機192セル。各方向の先頭が静止と一致し、待機4枚は互いに異なる。足のボクセル、顔と頭飾りの可視画素、4→1のループ、GIFの色と時間、JSONの方向順と足元を検査した。全セルに1 px以上の透明余白がある。
- 親6体を再生成し、2つの立体配列、公開PNG・GIFの全フレームと時間、公開JSONの内容を照合した。6体とも一致。ボロとダンはモデル設定と公開6ファイルの内容も一致した。
- Chromeの原寸ビューアで全6人・全8方向の待機を3 fpsで各3周再生。表示中の全コマを公開PNGと画素照合した。広間は8視点を切り替え、入口の待機を3周再生。ボロとダンが同一描画内で別位置・別方向に描かれたことも確認した。
- 台帳検証は53素材・1プロジェクト・130シート構成でPASS。GUILDWARDのNPC一覧から6人それぞれのカードを開き、公開ファイルへのリンクを確認した。
