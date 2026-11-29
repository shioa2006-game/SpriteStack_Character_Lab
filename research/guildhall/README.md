# 風見鶏ギルドの広間

入口の赤い敷物から見ると、奥の左手が依頼板、右手が受付。受付の帳面と呼び鈴は天板に載り、係員は独立した人物として動かせる。画面下で設備を選ぶと、同じ場面に置いたまま状態を替え、8方向を見比べられる。[室内プレビュー](../../docs/guildhall.html) · [全設備の配置](../../docs/studies/guildhall/room.json)

受付にはミモザ、広間にはドーラ、金床の奥にはトンボが立つ。「NPCの待機」で静止と呼吸を切り替えられる。[3人の造形と配置の検証](staff/README.md)

![入口視点、ゲーム投影・通常2倍・設備名非表示](staff/guildhall-2x.png)

## 本編で確認した範囲

参照版は GUILDWARD **v0.3.1**、ローカルの本編コミット `5d6d9a75bf4f1486b9cdeb930d4c4039f3500d58`。この版の一時コピーをChromeで起動し、新規プロフィールで風見鶏ギルドに入った。画面ではリコの初期位置から、左奥の暖炉、奥壁の依頼板と空の飾り棚、右側のミモザと受付、中央の仲間とテーブル、手前右側の鍛冶場・樽を確認した。依頼板に新着表示が付く。新しい設備の画像はAsset Lab側で確認した。[参照版の本編](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/tree/5d6d9a75bf4f1486b9cdeb930d4c4039f3500d58/beyond2)

`data.js` の `HUB` は12×10、北西側の2辺が壁、開始地点が (6,8)。`hub.js` では依頼板から依頼一覧を開き、受付のどちらのマスからもミモザと話して同じ一覧を開く。棚は記録、金床はトンボの店、暖炉と樽は短い会話に対応する。テーブルに操作状態はない。静止表示と可変部分の対応は以下のとおり。[マップと人物](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/blob/5d6d9a75bf4f1486b9cdeb930d4c4039f3500d58/beyond2/js/data.js#L702) · [拠点の処理](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/blob/5d6d9a75bf4f1486b9cdeb930d4c4039f3500d58/beyond2/js/hub.js#L180) · [従来の描画](https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/blob/5d6d9a75bf4f1486b9cdeb930d4c4039f3500d58/beyond2/js/render.js#L693)

| 設備・編集用原型 | 透過シート | 本編のマス (x,y) | 実寸 X×Y×Z | 本編への渡し方 |
|---|---|---|---|---|
| [依頼板](../../objects/quest_board/) | [quest_board](../../docs/assets/quest_board/) | board (3,1) | 26×6×34 | 床置きの脚。+Yが読む側。`idle` が3枚、`notes2/4/5/6` が他の枚数。`boardNotes` で選び、新着の縁取りは独立して描画 |
| [受付カウンター](../../objects/reception_counter/) | [reception_counter](../../docs/assets/reception_counter/) | counter1 (9,2)、counter2 (10,2) | 28×13×22 | 原点は1個目のマス中央。1本だけ描く。+Yに来訪者、−Yに係員。帳面を含む全高22、天板面20 |
| [飾り棚](../../objects/display_shelf/) | [display_shelf](../../docs/assets/display_shelf/) | shelf (6,1) | 24×9.5×38.5 | 壁沿いの床置き。`idle` はカボチャ・古書・石板の陳列例。進行に合わせるときは `empty` に獲得済みの品を載せる |
| [暖炉](../../objects/guild_hearth/) | [guild_hearth](../../docs/assets/guild_hearth/) | hearth (1,4) | 23×12.5×34 | 壁沿いの床置き。炉口は+Y。`idle` は石組みと薪、`lit` は火ありの合成見本 |
| [テーブル](../../objects/guild_table/) | [guild_table](../../docs/assets/guild_table/) | table1 (5,5)、table2 (8,7) | 17×15×16 | 同じ1マス家具を2回描く。天板面13。四脚の空間は透過 |
| [金床](../../objects/smith_anvil/) | [smith_anvil](../../docs/assets/smith_anvil/) | anvil (10,6) | 19×11×16 | 床置き。角は+X。`work_face` が打面、`spark` は本編の火花を重ねる点 |
| [樽](../../objects/cider_barrel/) | [cider_barrel](../../docs/assets/cider_barrel/) | barrel (11,5) | 14×14×17 | 床置き。たがは部位、栓は `bung` で参照できる |

### 状態と設置点

- 各原型は `build_model.py`、材質・部位・設置条件の `object.json`、水平断面の `model.npz`、可視画素と余白の `quality.json` を持つ。外形の寸法とゲームの占有マスは独立する。受付がローカル (0,0) と (1,0)、他は各1マス。依頼板の上枠や金床の角などはそのマスを越えて張り出す。
- 共通原点は床上の (0,0,0)、+Zが上、+Yがモデル正面。標準シートは仰角24°、1.50 px/モデル単位。左から S / SW / W / NW / N / NE / E / SE。全方向を材質・部位の格子から投影した。ゲーム投影は水平14単位を1マス、鉛直8単位を1段として別途ベイクする。SWでは床の基底が (16,8) と (−16,8)、1段は画面上に8px。人物は既存のシートを足元アンカーで置く。[寸法ガイド](../GUILDWARD_ASSET_SCALE_GUIDE.md)
- ゲーム座標の `xy` はマス中心。室内の `heading` は0が+Y、1ごとに+X側へ45°。カメラと家具の方向番号を分け、描く列を `(cameraIndex - heading + 8) % 8` とする。各点のスクリーン座標は、設置原点のゲーム画面座標に、選んだ列の `offsets_px_from_anchor.game` を加える。アトラスは状態・方向ごとの `rect` で切り出し、左上を画面原点＋`offset` に合わせる。[アトラス座標](../../docs/studies/guildhall/game.json) · [方向別の設置点](../../docs/studies/guildhall/placement.json)
- 飾り棚は本編と同じく収集品6個までが2列、7個以上が3列。`slots2_1…6` と `slots3_1…11` は左上から取得順に使う棚面の座標。組み込み時は各品の底を棚面に合わせる。陳列例は3種類を見分けるための配置。実際の取得順、品の描画、棚側板との遮蔽は本編の担当範囲。
- 暖炉は標準・ゲーム投影それぞれに、薪だけの本体へ重ねる透過炎シートを用意した。カメラ側の石に隠れる画素は炎レイヤーにも出ない。室内は実際に本体と炎を重ねる。2枚を重ねた結果と火あり見本の画素一致を生成時に検査する。本編の揺らぎや金床の火花はゲーム時計で制御できる。[炎レイヤーの仕様](../../docs/studies/guildhall/fire.json)

## 配置と原寸での改善

まず依頼板・受付・セナだけを床に仮置きし、通常2倍・設備名非表示で受付の手前と奥を撮影した。斜めの板面では紙の間隔が詰まったため板を入口へ45°振り、壁から0.35マス前へ出した。受付天板を18.5から20へ上げ、係員を0.22マス手前に寄せたところ、帳面の向こうに上半身が残った。

7種を置いた段階で、棚の前縁が収集品にかぶった。棚板を浅くし、背板を3本の桟に変え、陳列品を前へ寄せた。依頼板には大小の紙の重なりを付け、金床を少し回して角と打面を分けた。入口のリコから奥への中央通路を残し、手前のテーブルとトビ、木箱と樽が同じ輪郭に重ならない位置へ調整した。暖炉の石組みと薪、受付の閉じた腰板、テーブルの脚の隙間は通常2倍と原寸で確認した。

本編のマップには入口の建具は定義されていない。敷居と敷物は開始地点から外へ延ばした仮配置。床と壁、窓、敷物はプレビュー背景。内装初稿ではセナを受付の代役に置いた。比較用の木箱もLabで追加したもの。トビは加入後を想定している。設備の台帳登録はGUILDWARD向け制作候補。[初稿の入口視点](entrance.png) · [現在の配置](../../docs/studies/guildhall/room.json)

## 再生成・検証

リポジトリのルートから実行する。既存のオブジェクトベイクと第一章のゲーム投影を使用する。出力先は毎回新規にする。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$run = Join-Path $PWD ('.phase1/guildhall-' + [guid]::NewGuid())
& $py -m research.guildhall.export --out "$run/bake"
& $py -m research.guildhall.verify --out "$run/check"
node research/verify_catalog.cjs
```

`bake/models/<id>.npz` が編集可能な断面、`bake/assets/<id>/` が標準PNG・GIF・JSON、`bake/study/` がゲーム投影・接続点・炎レイヤー。最初の2種だけなら `--only quest_board reception_counter` を付ける。

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory docs
# 別ターミナルで実行。PlaywrightとChromeを使用
python -m research.guildhall.browser_check --url http://127.0.0.1:8000 --browser "C:/Program Files/Google/Chrome/Application/chrome.exe" --out .phase1/guildhall-browser-new
```

[室内をローカルで開く](http://127.0.0.1:8000/guildhall.html)。OBJECTS一覧とGUILDWARDプロジェクト一覧にも入口がある。初期表示はSW・通常2倍・ラベルなし。8方向、原寸・2倍・3倍、設備名、新着の縁取りを切り替えられる。下段はゲーム投影の方向一覧。個別ビューアでは標準投影のPNG・GIF・メタデータにアクセスできる。

**確認結果**　独立再生成で7原型の材質・部位、各状態の全方向PNG、GIF、JSON、ゲーム投影アトラス、設置点表、炎レイヤーが一致した。基本56セル、差分込み104セル、標準セル内の最小余白4px。Chromeの個別ビューアで104セルを元PNGと画素照合し、室内の8視点・依頼枚数・空棚と陳列例・消火と点火を確認した。

全オブジェクトの回帰検査 `python -m research.verify_objects --out <新規フォルダー>` は既存10種を含む17種で合格した。台帳検査は28素材・1プロジェクト・72シート構成で合格した。

**本編での次の確認**　実際のミモザの身長と天板、既存のクリック範囲と複数マス受付、角度ごとの棚の収集品と人物の前後関係を統合後の画面で確認する。初見で依頼板と受付を発見できるかは、人によるプレイテストで評価する。
