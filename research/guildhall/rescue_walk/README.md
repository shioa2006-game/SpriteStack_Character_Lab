# 救助地点へ歩く住民4人

依頼3のボロとダン、依頼9のゴヘイとミツに、手ぶらの6コマ歩行を追加した。各人の現在の立体を共通の脚IKで動かし、S / SW / W / NW / N / NE / E / SEから描画する。静止・待機と同じ64×64 px、足元 (32, 57)、仰角24°、1.50 px／モデル単位。

![ゴヘイとミツが同じ石畳を往復する原寸比較](lake-walk.gif)

父子が同時に踏み出し、左へ3周期歩いて折り返す。GIFは原寸の床面Canvasから、石畳を基準に固定した範囲を切り出した。ブラウザでは「歩幅に合わせて床面を移動」を切り替え、その場の足運びも確認できる。[父子の床面プレビュー](../../../docs/party.html?scene=lake) · [鉱夫2人の床面プレビュー](../../../docs/party.html?scene=quarry)

## 歩幅とテンポ

| 人物 / 素材ID | fps | 前進量／コマ（モデル単位） | 一歩の前進量（3コマ） | W・Eでの一歩（画素） | 遊脚の靴底の高さ（モデル単位） |
| --- | ---: | ---: | ---: | ---: | --- |
| ボロ `miner`、ダン `dan` | 8 | 1.50 | 4.50 | 6.75 | 3.0、3.0 |
| ゴヘイ `fisher` | 9 | 2.00 | 6.00 | 9.00 | 2.0、1.5 |
| ミツ `mitsu` | 9 | 1.00 | 3.00 | 4.50 | 1.0、1.0 |

- **鉱夫**は短い歩幅で、左右へ体重を移す。初回の低い足上げでは、W・Eで手前の遊脚が奥の支持足より低く描かれ、靴底の投影差が最大3 pxだった。遊脚の高さを増やすと、接地した靴を原寸で追えるようになった。10 fpsから8 fpsへ落とし、着地に時間を取った。全方向で帽子の上端は6コマとも同じ行に残る。
- **ゴヘイ**は腕を反対の脚に合わせて振る。横向きの6コマで、見えている頬はWで8 px、Eで7 px。紺のつば裏はそれぞれ43 pxと45 pxで安定する。
- **ミツ**は父と同じ9 fpsで、一歩の距離を父の半分にした。初回は膝を上げたときに右腿が胴に隠れ、残るボクセルが静止時の72.7%まで減った。腰を0.24単位高くし、遊脚を低くして86.4%まで回復した。親子を同じ石畳で動かすと、子どもが大股にならず、歩くにつれて自然に距離が開く。

## 共有と再生

鉱夫の歩行設定の正本は `characters/miner/character.json` の `walk`、品質条件は同じフォルダの `quality.json`。ダンのモデル生成時にはこの2ファイルとボロの生成関数を参照する。原作の人物IDは `bolo` と `dan`、共通描画キーは `miner`。Labでは `miner` と `dan` を個別にベイク・登録し、石切り場の比較画面ではボロをSE、ダンをSWに向けている。

ゴヘイとミツはそれぞれの `rescue_walk.json` に歩幅、腕振り、頭の追従、品質条件を持つ。3種類とも位相と支持区間の正本は `motions/walk.json`。歩幅倍率を接地と遊脚の両方に適用し、実際の前進量を公開 `walk.json` の `suggested_forward_per_frame_model_units` に出す。

プレビューはその値と投影角度から床上の移動を計算し、歩行コマを送る瞬間に進む。開始時は右足が支持する通過姿勢へ入り、停止時は次の通過姿勢から待機へ戻る。書き出した左右の靴底マーカーの差分で床位置を補正する。6→1では同じ右足が支持を続ける。

## 再生成

リポジトリ直下で実行する。`$run` は新しい作業先を選ぶ。鉱夫を調整したときは両方の素材IDを指定する。

```powershell
$py = '.venv/Scripts/python.exe'
$run = '.phase1/rescue-review'
$ids = 'miner','dan','fisher','mitsu'
foreach ($stage in 'still','motion','publish') {
    & $py -m research.guildhall.residents.build $stage $run --ids @ids
    if ($LASTEXITCODE -ne 0) { throw "$stage failed" }
}
node research/verify_catalog.cjs
```

`motion` は静止・待機・歩行を照合して、歩行PNG、全方向の等速GIF、モーション別JSONと床面プレビュー用の `preview.js` を生成する。`publish` は公開先に対して再検証する。ボロとダンの立体・リグ・全公開コマの一致は `research.guildhall.chapter2_residents.regression` でも再検査できる。

ブラウザ検証は、別のPowerShellで `.venv/Scripts/python.exe -m http.server 8000 --bind 127.0.0.1 --directory docs` を起動して実行する。このPCではベースPythonのPlaywrightを使う。検証先の `lake-walk.gif` が石畳での原寸比較。

```powershell
$check = "import runpy,sys; from pathlib import Path; sys.path.append(str(Path(sys.base_prefix)/'Lib/site-packages')); runpy.run_module('research.guildhall.rescue_walk.browser_check',run_name='__main__')"
& $py -c $check --url http://127.0.0.1:8000 --browser 'C:/Program Files/Google/Chrome/Application/chrome.exe' --work $run --out "$run/browser"
```

## 検証結果

- 公開歩行は各人48セル、計192セル。各人とも歩行検証は14項目合格、警告・失敗0。独立して揺れる布や装備を設定していないため、二次動作の検査が1件ずつSKIPになった。公開前に省略する既存素材との照合は公開後に実行した。
- 支持区間の靴底は全員z=0、遊脚は床から離れ、床下のボクセルは0。床を進めた支持足マーカーのずれは全員で10⁻¹⁵モデル単位未満。描いた靴底と床面投影との差は最大1 px。最小透明余白は鉱夫2 px、ゴヘイ2 px、ミツ4 px。48セルすべてで目元の材質は方向ごとに一定だった。
- ボロとダンのモデル配列・マニフェスト・歩行48コマ・GIFの再生時間・床面設定が一致。既存の4人の静止・待機の公開ファイルも再生成前と一致した。冒険者5人の静止・待機・歩行、正式サンプル3体の静止・歩行、ハンス・ペック・ギルド職員3人の静止・待機は、公開済みRGBAとメタデータで回帰確認した。
- Chromeで4人の個別ギャラリーを開き、原寸・通常速度で全8方向の待機と歩行を各3周、公開シートの画素と照合した。石畳では両組を実際に進め、全8方向で開始・6→1・停止までの支持足を追跡した。床座標での接地と待機への受け渡しの誤差は10⁻¹⁴ px未満、画面の整数画素上では最大1 px。直接ファイルを開いた場合も救助2組と既存の冒険者隊列が再生できた。台帳は53素材・134シート構成で合格した。
- 正式3体は攻撃も公開素材と照合し、LARKとBRAMは保存済みの回帰検査に合格した。既存の警告はMAREN・CRYSTAL MAGEの静止時の部位断片と、CRYSTAL MAGEのSW・SE歩行で瞳が3〜4 pxに変化する件。いずれも従来と同じ結果だった。
