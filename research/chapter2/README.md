# 川辺の村と北の峠

[屋外の道と建物](../../docs/outdoor-study.html?scene=road)では戸口・俵の残数・木陰の人物を、[第二章の雪原と仕掛け](../../docs/outdoor-study.html?scene=snow)では橋の開通、風鳴り石と羽根、雪と氷の変化を同じ視点で比べられる。どちらも初期表示はゲーム投影SW・通常2倍・ラベルなし。

![屋外の道と建物](road.png)
![第二章の雪原と仕掛け](snow.png)

## 本編で確認したこと

調査版は **GUILDWARD v0.3.2、`005a702fe8768a43bca7133376a7044c0cccbb4d`**。同コミットのローカル本編でm5・m7・m8をChromeで開き、マップ・描画・作動処理を照合した。米倉は防衛目標、幌付き荷馬車は帰り道の目印。m7の引き鉤のレバーとm8の重さ床はそれぞれ別の橋を下ろす。m8の風鳴り石は風車に対応する。[実マップ](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/blob/005a702fe8768a43bca7133376a7044c0cccbb4d/beyond2/js/data.js) · [従来の描画](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/blob/005a702fe8768a43bca7133376a7044c0cccbb4d/beyond2/js/render.js) · [作動処理](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/blob/005a702fe8768a43bca7133376a7044c0cccbb4d/beyond2/js/sim.js)

雪玉はm9・m10以降、氷の柱はm14の設計書にある。現行のm1〜m8に両者の配置はなく、`icepillar` は引く・あおぐ際の重量チェックに名前がある。雪玉の成長・転動・雪の山への変化と、氷柱の3段高・破砕後の1段氷塊は設計試作として収録した。[第二章の仕掛け仕様](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/blob/005a702fe8768a43bca7133376a7044c0cccbb4d/beyond2/design/05_COMBAT_TERRAIN_AND_ENEMIES.md)

## 納品寸法と状態

寸法は基本 `idle` のボクセル外端から測った幅×奥行×高さ。各状態・各コマの外端は公開JSONの `bounds_xyz_by_frame` にある。地上の家具・建物・仕掛けは論理上1マス。つららだけは1マス上空に付く。地上の通行、軒や羽根の張り出し、近づくマスはそれぞれ独立して扱う。

| 原型 → 公開シート | 基本寸法 | 本編の対応・占有 | シート数・内容 |
|---|---:|---|---|
| [木](../../objects/roadside_tree/) → [PNG](../../docs/assets/roadside_tree/) | 27×19×40 | `deco.tree` / 1 | 1。幹と根、層を分けた広葉。原点は根元 |
| [荷馬車](../../objects/covered_wagon/) → [PNG](../../docs/assets/covered_wagon/) | 14×23.5×23 | `wagon` / 1 | 1。轅は+Y、荷台はZ=8.5。描画に合わせ馬・積荷は付けず、四輪、幌骨と帆布を独立部位にした。m3の鉱石の手押し車 `deco.cart` は別用途 |
| [家](../../objects/village_house/) → [PNG](../../docs/assets/village_house/) | 29×26×57 | `deco.house` / 1 | 1。切妻・煙突・漆喰。石敷きの戸口の前はローカル (0,1) マス |
| [米倉](../../objects/rice_granary/) → [PNG](../../docs/assets/rice_granary/) | 28×23×51 | `deco.granary` / 1 | 4。3俵が `idle`、残りは `sacks2/1/0`。前の棚に2俵と上に1俵。戸の前の段で高さ8.5の荷扱い床へ上がる |
| [雪玉](../../objects/snowball/) → [PNG](../../docs/assets/snowball/) | 10×10×10 | `snowball` 設計 / 1 | 7。小・中・大の静止と転動、雪の山。直径10/15/19、雪の山の支持面はZ=8 |
| [つらら](../../objects/hanging_icicle/) → [PNG](../../docs/assets/hanging_icicle/) | 14×10×14.5 | `icicle` / 上空1、地上を通行可 | 2。氷棚付きと落下部。設置原点は直下の地面、棚はZ=24、先端Z=12 |
| [風鳴り石](../../objects/wind_chime/) → [PNG](../../docs/assets/wind_chime/) | 17×8×28 | `chime` / 1 | 3。未作動、金色の静止、金色の管の揺れ。任意の隣接4マスのうち高低差1段以内からナギがあおぐ |
| [レバー](../../objects/hook_lever/) → [PNG](../../docs/assets/hook_lever/) | 12.5×9×19 | `lever` / 1 | 2。取っ手は+24°と−68°、共通のY軸と支点 (0,0,7)。引き鉤は縦横一直線から届く |
| [氷の柱](../../objects/ice_pillar/) → [PNG](../../docs/assets/ice_pillar/) | 13×13×24 | `icepillar` 設計 / 1 | 2。幅広の直立障害物、破砕後の高さ8の氷塊。霜の水晶と並べて断面を比較できる |
| [風車](../../objects/village_windmill/) → [PNG](../../docs/assets/village_windmill/) | 38×17.5×55 | `deco.windmill` / 1 | 3。停止、回転、明るい帆の回転。同一の軸 (0,8,36)、+Y回り、1周12位相 |

全点は原型ローカルXYZ。+Zが上、+Yが正面、床置きは原点 (0,0,0)。実装側はマス中心を設置原点にし、敷居 `threshold`、前の隣接マス `approach`、風車 `axle`、つらら `mount/tip/impact`、レバーの状態別 `handle` 等を参照する。各設備は1枚のモデルから8方向をベイクした。基本80セル、26シート、動作の全位相を含む608セル。[状態と実マップ全出現座標](../../docs/studies/chapter2/game-bindings.json) · [2場面のLab配置](../../docs/studies/chapter2/scenes.json)

荷台の床は既存木箱の支持面 (Z=8) より0.5単位高い。荷台と木箱を横に並べ、幌の入口・車輪・轅が人の立つ地面と同じ高さを基準に読めることを確認した。本編の木の葉の約1pxの揺れ、氷のきらめき、音の輪はゲーム時計に任せる環境演出として扱う。

## 投影と切り替え

- 原型は各フォルダーの `build_model.py` と `object.json`。半単位格子の材質・部位は `model.npz` の `slices/parts` に保存する。標準PNGは24°・1.50 px/単位。全状態で S / SW / W / NW / N / NE / E / SE。静止は横8列、動作は8行×時間列。GIFは検査用。
- ゲーム投影は水平14単位＝1マス、鉛直8単位＝1段。SWで画面の床基底 (16,8) と (−16,8)、1段は上へ8px。各マスの地形高を加算してからスプライトを置く。人物は従来の足元アンカーで置く。Labの `heading` は0が地図+Y、1ごとに+X側へ45°。列は `(cameraIndex-heading+8)%8`。ゲームアトラスの `rect` を切り出し、左上は画面原点＋`offset`。点を置くときは `offsets_px_from_anchor.game[方向][点名]` を足す。[アトラス](../../docs/studies/chapter2/game.json) · [両投影の設置点](../../docs/studies/chapter2/placement.json)
- 家・米倉の占有はそれぞれ中央の1マス。家の基礎と下階の壁は22×18で、14×14の占有マスから左右に4、前後に2ずつ張り出す。家の道は戸口側の隣接マスに接続する。風車の石座は14×14。米倉前後左右の4つの防衛マスは通行・接近に使う。俵は個別部位で、残数が変わっても屋根・壁・基礎の位置は一定。
- レバーは本編の `done || disp.leverOn` を見る。m7の橋原点はマップ (10.5,3)、高さ4段、橋先は西。Labの雪原では同じ局所関係を3マス西へ移した。対岸の地形上端と橋面をZ=32で合わせ、操作前後で第一章の跳ね橋の `idle/lowered` を切り替える。
- 風鳴り石の作動方向は4隣接。前面は造形上の向き。横木からの管の揺れは8コマ・880ms。風車は未作動時0.4 rad、石1/2/3個で本編の角速度1.9/3.0/4.1 rad/sを使い、3個で明るい帆へ。回転PNGの汎用再生は130ms/位相、場面ではゲーム時計から位相を選ぶ。発光・音・粒子用の `ring_fx` はモデルと分離している。
- つららの直下は通行できる。本編は `icicle.z0/z1` と二次補間で落とし、命中後に元物体を消す。Labは短い氷棚を崖の縁へ接続し、取り外す歯を同じ原型から書き出した。3段落下の例は285ms、先端が地表に着く時点を合わせる。水なら氷床、空いた地面なら `iceblock`、谷・砕けた場合は消失。地面の例だけ着地点を陸に切り替え、同じ高さの氷柱の `broken` を流用する。地形と効果はPNGに含めていない。
- 雪玉は共通中心に材質を持つ3層を成長順に選び、半径に合わせ接地位置を補正する。進行はローカル+Y、転動軸は−X、角度は `distance_model / radius_model` ラジアン。動きは8位相。深い雪2マスごとの成長、水・谷への落下や衝突判定は本編側へ渡す。設計上の大玉停止時に使う雪の山は同じ球の上部を切り出してZ=8に支持面を作った。
- 雪面や崖はプレビュー側でマスから描く。家具と人物をカメラ奥行きで並べ、奥の人物が物体の不透明画素に隠れた範囲だけ人物の淡い輪郭を重ねる。これはLabの遮蔽比較用表示。建物や人物の配布PNGは元の透過画像のまま。

## 制作・目視確認

先に家、米倉、羽根を水平にした風車を床・木箱・リコ・ガルドと同じ通常2倍の画像で確認した。小さい戸口を人物が覆い、畝の道から米倉へ近づく側も読みづらかった。家の戸口を高くして窓と石の敷居を付け、米倉は高床、二枚戸、俵、寄棟の藁屋根を採用した。風車の軸をZ=30から36へ上げた。最終比較では家の戸板上端を34.5まで伸ばし、ガルドを荷扱い口の脇へ移した。荷馬車は幌の口と車輪の両方が出る斜め向きとした。

雪原では、風車の支柱とリコ、初めの風鳴り石が重なって見えた。三者を離し、塔の雪を屋根面だけに残して帆の輪郭が読めるようにした。つららは氷棚の付け根を岸へ届かせ、雪玉の下側に寒色の陰を加えた。柱と水晶の間にも隙間を取った。原寸と通常2倍、双方で比較している。

### 家の下階と隣のマス

家の下階を14×14から22×18に広げた。屋根幅29、戸板上端Z=34.5。戸枠と両隅の柱の間に漆喰を残し、両側の窓を新しい外壁に、石の敷居を戸幅に合わせた。敷居の設置点は (−0.5, 10, 0)、戸口前の接近点は (0, 14, 0)。下図はゲーム投影SW・通常2倍の同じ範囲。家は (2,3)、リコは横のマスの中心 (3,3) に立つ。

![左は14×14、右は22×18。家とリコを同じ位置から比較](house-before-after.png)

## 再生成と検査

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$run = Join-Path $PWD ('.phase1/outdoor-' + [guid]::NewGuid())
& $py -m research.chapter2.export --out "$run/bake"
& $py -m research.chapter2.verify --out "$run/verify"
& $py -m research.verify_objects --out "$run/all-objects"
node research/verify_catalog.cjs
```

`bake/models/<id>.npz`、`bake/assets/<id>/`、`bake/study/{game.png,game.json,placement.json}` を生成する。3種だけの試作は `--only village_house rice_granary village_windmill`。生成コード、配置、検査は既存の剛体ベイクと第一章の投影処理を再利用。Windowsのファイルロックでベイク完了時のディレクトリ名変更だけが失敗する場合には、同じ完成ファイルの名前変更を有限回再試行する。

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory docs
# 別ターミナルで実行。PlaywrightとChromeを使用
python -m research.chapter2.browser_check --url http://127.0.0.1:8000 --browser "C:/Program Files/Google/Chrome/Application/chrome.exe" --out .phase1/outdoor-browser-new
```

[屋外](http://127.0.0.1:8000/outdoor-study.html?scene=road) · [雪原](http://127.0.0.1:8000/outdoor-study.html?scene=snow)。OBJECTS一覧・GUILDWARDの素材一覧のどちらからでも開ける。個別ビューアでは標準投影と全コマを確認できる。

**最終検証**　10原型を新規ディレクトリで生成し直し、材質・部位格子、PNGのRGBA、GIFの全コマと表示時間、JSON、ゲームアトラスと設置点表が納品物に一致した。標準セルの最小透過余白は家15px、米倉13px、木8px、風車9px、全体ではつららの2px。取っ手・羽根・管の支点、雪玉の各半径での接地、破砕後の1段支持面、橋と両岸の天端も検査した。Chrome 158で両一覧から両場面と10素材を開き、8視点・状態切替・再生と608セルの画素を確認した。全27オブジェクトの回帰検査、台帳38素材・98シートの検査はともに合格した。

**統合時の確認項目**　全サイズはLabの造形判断。現行の建物は1マスの通行障害物で、戸口は操作で入室する施設として実装されていない。本編の人物シート・地形の8方向投影・クリック領域での戸口の高さと遮蔽、風車のコマ間隔、実装予定の雪玉と氷柱の仕様を統合時に確認する。初見のプレイヤーが道や仕掛けを発見できるかは人によるプレイテストで評価する。
