# GUILDWARD の小鬼3種と骨の射手

[石床と高台](../../docs/party.html?scene=pass)では、ガルド、小鬼、骨の射手を原寸で比較できる。「高低差を表示」を外すと同じ床面に立つ。[米倉](../../docs/party.html?scene=granary)には通常と盗っ人を交互に2体ずつ、[雪面](../../docs/party.html?scene=snowfield)には小鬼3種を置いた。全員で方向を変え、待機・歩行・攻撃を切り替えられる。個別再生はローカルHTTPの「プロジェクト → GUILDWARD → モンスター」から開く。

![名前を消した原寸の石床と高台、米倉、雪面](encounters.png)

## 造形と材質

ガルドのカメラを使い、全員を仰角24°、1.50 px／モデル単位で投影した。下の各列はガルド、小鬼、盗っ人小鬼、骨の射手、雪小鬼。上から SW / NW / NE / SE。SWの不透明部分の高さはガルド51 px、小鬼40 px、射手49 px。

![同じ床の高さにそろえた原寸の斜め4方向](lineup.png)

- 小鬼はゴブリン戦士の頭部生成、関節配置、右手の棍棒を引き継いだ。関節の間隔を84%にし、横に張る耳を残しつつ、胴、短いすね、巻き革、素足の指、小型の棍棒を組み直した。3種とも同じ生成関数、歩行リグ、打撃クリップを使う。ディレクトリごとの `colors.json` で肌・衣・目の材質を差し替える。
- 原作 `beyond2/js/sprites.js` の配色を出発点にした。米倉の混成歩行では、盗っ人の紫の上衣を濃くして黄土色の後頭部と二つの色面に分けた。全員を同じ歩幅・同じ向きで歩かせても、緑の小鬼の間にいる紫の胴を追える。雪小鬼は耳の内側、眉、足裏を青灰色に落とし、雪の上に白灰色の頭と氷色の目を残した。
- 骨の射手は骸骨衛兵の装備を外した頭蓋骨・肋骨・四肢を使う。左手に木の弓を下げ、右前腕を胴の前へ下ろした。静止の斜め後ろで弦と骨が重なったため、弓の反りと木部の陰影を強めた。弓の端と手首の間に床の色がのぞく。
- 射撃はリコの左手保持・右手引き、弦の変形、イベント出力を引き継いだ。射手の肩幅・腕長に合わせて手と肘の位置を取り直し、N・NEの頭蓋骨の後ろにも狙っている矢が見える位置まで引き手を移した。

## 攻撃と接地

下図は原寸。上2段は小鬼のNW・NEで、構え、引き、打点、振り抜き、復帰を抜き出した。下3段は射手のNW・SW・Nで、持ち上げ、つがえ、照準、発射、弓を下ろす順。発射後はゲームが飛翔を受け持つ。

小鬼の初稿では、NWの打点で棍棒が後頭部に隠れた。右手を打点で少し前に出し、次のコマで体の前を横切るようにした。NWでは棍棒が左側へ抜け、NEでは踏み込んだ瞬間に右側へ張り出す。打点で見える棍棒はNW 25 px、NE 37 px。両向きで20 px以上出ることを品質条件にした。

![背面寄りの棍棒と射撃の主要コマ](attacks.png)

| 項目 | 小鬼・盗っ人小鬼・雪小鬼 | 骨の射手 |
| --- | --- | --- |
| 静止・待機・歩行 | 64×64、アンカー (32,57)。静止1、待機4コマ・3 fps、歩行6コマ・9 fps | 同左 |
| 歩行時の床面移動 | 1.406モデル単位／コマ | 1.691モデル単位／コマ |
| 攻撃 | 72×72、アンカー (36,61)。8コマ・530 ms、5コマ目が打点 | 80×80、アンカー (40,65)。9コマ・730 ms、6コマ目で発射 |

`archer/attack.json` の `arrow_release` は開始から465 ms、0始まりのframe 5。照準中は弓と右手の間に矢を焼く。発射コマの矢先と方向は最後につがえていた矢から受け継ぎ、`position_model_xyz`、`direction_model_xyz`、8方向の `direction_by_row` を出力する。`baked_projectile_frames: 0` なので射手のPNGから同時に矢が消える。照準コマで直接見える矢はNが6 px、NEが5 px。背面では短く見えるため、弓を上げる腕と放った直後の弦も続けて見る。

## 再生成

リポジトリのルートから、新しい作業用ディレクトリを指定する。各段階に `--ids archer` などを付けると1体だけ再生成できる。モデル・材質・関節の出力先は `monsters/<id>/`、公開先は `docs/assets/<id>/`。

```powershell
$py = '.\.venv\Scripts\python.exe'
$work = '.phase1/field-monsters-review'
& $py -m research.guildward_monsters.build still $work
& $py -m research.guildward_monsters.lineup "$work/still.png" --work $work
& $py -m research.guildward_monsters.build motion $work
& $py -m research.guildward_monsters.build publish $work
& $py -m research.guildward_monsters.verify_family
& $py -m research.guildward_monsters.lineup research/guildward_monsters/lineup.png
& $py -m research.guildward_monsters.lineup research/guildward_monsters/attacks.png --strikes
node research/verify_catalog.cjs
& $py -m http.server 8133 --bind 127.0.0.1 --directory docs
```

別のPowerShellからブラウザ検査を実行する。ローカルのChromeとPlaywrightを使用する。この環境のPlaywrightは基底Pythonのsite-packagesにある。写した原寸の3場面は `--out` 以下の `encounters.png` に出る。

```powershell
.\.venv\Scripts\python.exe -c "import sys,runpy;from pathlib import Path;sys.path.append(str(Path(sys.base_prefix)/'Lib/site-packages'));runpy.run_module('research.guildward_monsters.browser_check',run_name='__main__')" --url http://127.0.0.1:8133 --browser 'C:/Program Files/Google/Chrome/Application/chrome.exe' --work .phase1/field-monsters-review --out .phase1/field-monsters-review/browser
```

## 検証結果

- 静止・歩行・待機・攻撃の公開検証を4体に実施。方向、セル、透明余白、待機先頭と静止の一致、支持足、武器の握り、装備と床の距離、全方向の武器可視性を検査した。静止と待機の最小余白は3 px、歩行は1 px。小鬼3種の元ボクセル、リグ、動作設定および全公開シートのアルファが一致する。
- 歩行の各体に `walk.head.motion` のWARNINGが1件ある。全8方向で頭頂の画素行が一定になるため。目の可視画素数を各方向の6コマで維持し、歩幅と膝の曲げで重心移動が読める方を採用した。公開照合を含む歩行検証は各体PASS 15、WARNING 1、FAIL 0、SKIP 0。
- 静止の再生成・公開RGBA/JSON照合は全件合格。待機は全方向で4姿勢、足固定、Sの目の画素マスクが安定。打撃は85補間姿勢、射撃は97補間姿勢。射手の左右の手の間隔は静止8.59から照準10.99モデル単位まで広がる。発射時の弓は全方向で37 px以上見え、矢の分離・向き・発射時刻と直後の消失を確認した。
- Chromeの原寸・通常速度で3周ずつ再生し、個別ギャラリーの各方向・各動作の描画を対応するPNGと照合した。石床・雪面の床移動を8方向で再生し、待機→歩行→停止の支持足ずれは計算誤差以下、描画で最大1 px。その場歩行では床位置の変動は0。米倉では4体同時の移動・停止を確認した。
- 共通の弓処理と骸骨の装備切り替えの回帰として、ゴブリン戦士、骸骨衛兵、リコ、MAREN、CRYSTAL MAGE、AZURE RONIN、LARK、BRAMを再生成して既存の公開画像・メタデータまたは研究基準と照合した。8体とも一致。HTTPで個別ページと比較画面、`file://` で比較3場面と従来の冒険者・護衛隊列を確認した。
