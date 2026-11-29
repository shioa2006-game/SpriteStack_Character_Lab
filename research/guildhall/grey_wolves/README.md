# 第12話「灰色の狼の足あと」　ロウとキヌ

[ロウ](../../../docs/viewer.html?id=rou)・[キヌ](../../../docs/viewer.html?id=kinu)を個別に選べる。[石畳の歩行比較](../../../docs/party.html?scene=wolves)では「歩行」で進み始め、「待機」で止まる。[ギルド入口](../../../docs/guildhall.html?scene=wolves)では職員3人と一緒に待機する。ビューアと広間はローカルHTTPで開く。

## 体格と衣装

| 素材 | 流用した造形 | 護衛用の差分 | 歩行 |
| --- | --- | --- | --- |
| ロウ `rou` | ガルドの肩・胸の幅、脚・靴、頬・鼻・髭の立体と脚のIK | 厚い毛皮が両肩を包み、背中から腿の上まで垂れる。毛先は長短を交互につけ、濃い服と革帯の上に重ねた。短髪と髭に暖かい灰色を残した。 | 8 fps、1コマ1.90モデル単位、一歩5.70単位 |
| キヌ `kinu` | リコの頭身、旅装・靴、目と頬、頭巾の前開きと脚のIK | 灰色の頭巾の縁を頬から襟へつなぎ、うなじで折った布を肩まで下げた。外から見える生成りの袖、肌と革靴は暖色。 | 10 fps、1コマ1.406モデル単位、一歩4.218単位 |

元の人物の生成関数を部位ごとに呼ぶ。盾・槌・弓・矢筒・荒縄を組み付けず、両肘を下げて掌を腰の外へ戻した。共通の歩行クリップから左右の支持区間を取り、反対側の腕を前に出す。外套と肩掛けの裾には元の布の遅れを短い丈に合わせた。配色の出典は原作 `beyond2/js/sprites.js` の `rou` と `kinu`。各材質の3段階の色と出典は各モデルの `character.json` と `palette_provenance.json` にある。

## 原寸での比較

![雪上でガルド、ロウ、リコ、キヌを同じ向きに並べた静止比較](snow.png)

左からガルド、ロウ、リコ、キヌ。上からSW・NW・NE・SE。雪の色は第2章の床面プレビューにそろえ、各行の足元を合わせた。初回はキヌの後頭部に茶色の横線が出て折り返しが髪に埋もれていた。うなじの布を広げて少し片側へ垂らすと、後ろ斜めでも頭巾の先が残った。ロウは正面で肩口の長い毛束を前へ回し、雪上で外套の明るい縁と下の暗い袖を追えるようにした。

![石畳でロウとキヌが歩き出し、待機に戻る原寸比較](paving-walk.gif)

ロウは両脚が外套から見え、着地してから反対の靴が前へ出る。キヌは同じ方向を短い歩幅で進み、空いた手が脚と交互に前へ出る。石畳の目地を背景に、歩き始め・6→1・停止を比較した。GIFは実際の隊列キャンバスを両者の再生時間に合わせて採取したもの。

![ギルド入口に立つロウとキヌ、受付・ギルドマスター・鍛冶屋](guildhall.png)

入口は420×258 px。左の暖炉前がロウ、入口の敷物の脇がキヌ。ロウの手は革帯の両脇、キヌの手は短い肩掛けの下に見える。待機の初回は吸気途中と呼気途中が同一画素に丸められた。胸の傾きを調整し、瞳を同じ位置に保ったまま肩口に4段階の違いを出した。

## 検証

- 静止8セル・待機32セル・歩行48セルを各人について照合。64×64、アンカー `(32,57)`、仰角24°、1.50 px/単位。待機は3 fpsで、全8方向の先頭が静止と画素単位で一致した。両手と前腕は呼吸の全4姿勢で接触し、Sの瞳のマスクも一致した。
- 公開静止の検証はロウ26項目、キヌ27項目が合格。歩行はロウ15項目合格・警告1件、キヌ16項目合格。失敗・公開後のスキップは両者とも0。警告はロウのSW歩行で頭頂が全6コマ同じ行に残ること。重い歩き方としてこの高さを採用した。全方向で瞳の可視画素数はコマ間で一定。
- 支持区間の靴底はz=0、床下へのめり込みは0。歩行の最小透明余白はロウ2 px・キヌ3 px。48セルで胸に属する毛皮は最低109 px、キヌの頭巾は最低62 pxが見える。
- Chromeで個別プレビューと隊列を原寸・等速で再生。床面移動8方向で支持足と待機切替時のずれはともに最大7.11×10⁻¹⁵ px、整数描画による差は最大1 px。ギルドでは入口の待機を職員と一緒に3周確認した。
- ガルド・リコを再生成し、材質・部位の立体配列、静止・待機・歩行・攻撃のRGBAとメタデータが各公開版と一致した。
- 台帳は55素材・140シート構成が合格。石畳はHTTPとローカルファイルの両方で開き、既存の鉱夫・湖の父子・冒険者の隊列も再生した。正式サンプル3体とLARK・BRAMの回帰検査も合格した。MARENとCRYSTAL MAGEに既存の部位内の分断、CRYSTAL MAGEに斜め歩行時の瞳画素数変動の警告があり、公開画像との照合は一致した。

## 再生成

リポジトリ直下のPowerShellで実行する。ベイクごとに新しい作業先を指定する。`--ids rou` または `--ids kinu` で片方ずつ生成できる。

```powershell
$py = '.venv/Scripts/python.exe'
$work = '.phase1/wolves-review'
& $py -m research.guildhall.residents.build still $work --ids rou kinu
& $py -m research.guildhall.grey_wolves.snow "$work/snow.png" --work $work
& $py -m research.guildhall.residents.build motion $work --ids rou kinu
& $py -m research.guildhall.residents.build publish $work --ids rou kinu
node research/verify_catalog.cjs
```

`motion` は足の接地・装束の可視画素・呼吸中の目と手・GIFを検証する。`publish` は公開フォルダの内容を改めて照合する。ブラウザ検証は別のPowerShellで `.venv/Scripts/python.exe -m http.server 8133 --bind 127.0.0.1 --directory docs` を起動して実行する。このPCではベースPythonにあるPlaywrightを使う。

```powershell
$check = "import runpy,sys; from pathlib import Path; sys.path.append(str(Path(sys.base_prefix)/'Lib/site-packages')); runpy.run_module('research.guildhall.grey_wolves.browser_check',run_name='__main__')"
& $py -c $check --url http://127.0.0.1:8133 --browser 'C:/Program Files/Google/Chrome/Application/chrome.exe' --work $work --out "$work/browser"
```
