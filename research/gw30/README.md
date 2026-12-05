# GUILDWARD Rendering Lab 第1便

2026-12-05。ゲーム側で画像を切り出すだけで、同じ世界座標に人物の靴底・物体の底面・弾の引継ぎ点を置けるようにした。[納品物](../../guildward-lab/gw30/) · [原寸と2倍の比較](../../guildward-lab/gw30/review/index.html) · [状態別の実測](../../guildward-lab/gw30/VALIDATION.md)

## 発注版と制作判断

| 参照元 | コミット |
| --- | --- |
| SpriteStack モデル・クリップ・公開24°版・物体アトラス | `61a7f40fd3bdbf47cf5d1c1ff6537ad24bc1a983` |
| 独立版GUILDWARDの仕様・移管記録 | `ce58e154dcbc070566483f85f2564191b7e09421` |
| 設計時のv0.8 | 旧SHA `33a95bfbedd7ec8883791dbf10622bade3dbfd2b` → 独立版 `f98a63dde4ae9669e8757455c0ad049c77f05b69` |
| gw30エクスポーター 0.1.0 | `4a8e75ca3aad8c2472efa0e667d6f6e1fe639009` |

依頼書を状態・ファイル名・イベントの正本とし、受け入れ仕様の世界カメラでモデル側の式を検算した。ゲーム担当が使う資料は独立版に固定する。[発注書](https://github.com/shioa2006-game/GUILDWARD/blob/ce58e154dcbc070566483f85f2564191b7e09421/design/SPRITESTACK_EXPORT_REQUEST.md) · [受け入れ仕様](https://github.com/shioa2006-game/GUILDWARD/blob/ce58e154dcbc070566483f85f2564191b7e09421/design/ASSET_RENDERING_SPEC.md) · [Lab計画](https://github.com/shioa2006-game/GUILDWARD/blob/ce58e154dcbc070566483f85f2564191b7e09421/design/RENDERING_LAB_PLAN.md) · [移管対応表](https://github.com/shioa2006-game/GUILDWARD/blob/ce58e154dcbc070566483f85f2564191b7e09421/migration/commit-map.tsv)

公開版は24°・1.5px/単位で、14角の床を斜めに見ると約29.70×12.08px、木箱の天板は10.96px上がる。GUILDWARDの32×16pxと段差8pxを共存させるため、ゲーム用の投影を [exporters/guildward](../../exporters/guildward/) に追加した。人型は共通ベイクが生成した姿勢格子・装備・関節・イベントを入力にする。雪狼は同じ四足造形器とクリップを使用する。格子のZ間隔と原点を変換してから法線・遮蔽・輪郭を求める。各クリップに全方向・全コマの外接域と原点を含む固定セルを取り、1pxの透明余白を加えた。歩幅・足のリズム・攻撃時間は元のクリップ値に従う。

第1便の物体は既存ゲームアトラスの全該当セルを採用した。独立再ベイクで原型のZ換算、方向順、画素、offsetを照合した。配置・支点・原型XYZ境界・時間は状態別の公開JSONから引き継ぎ、カメラ・セル・画像アンカーはgw30の実値を記録した。[寸法ガイド](../GUILDWARD_ASSET_SCALE_GUIDE.md) · [アトラスの生成](../objects01/game_projection.py) · [冒険者の攻撃](../adventurers/ATTACKS.md) · [雪狼の接地](../lake_monsters/README.md)

## 出力前の照合と段階A

- 原型の+Xは本人の左、+Yは前、Zは上。画像行順は S/SW/W/NW/N/NE/E/SE、ヨーは0から−45°刻み。ゲームでは `(1+k−h) mod 8`。旧視点で+x向きなら `(1+0−2) mod 8=7` なのでSE、E操作を1回行うとSになる。
- 木箱は14×14×8、踏面は底の真上8。鉛直の描画密度はZ校正後1px/単位で、1箱の天板と2箱の天板は画面でそれぞれ8px・16px上がる。旧尺度の例外は岩・柱・宝箱。姿勢後原型Zに8/14を一度掛ける。石柱の直立は42×8/14=24、前縁支点は(0,7,0)、着地の水平長は42、梁の踏面は14×8/14=8。
- リコの発動は最初の5列の合計360ms、次列境界400ms。トビは470msと530ms。矢先は姿勢マーカーそのもの、玉はソケットから18単位離れた最後の焼込位置。同じ発動点で両者を処理するとトビの弾は手元に戻る。
- 初回は木箱・リコ・ガルドの9組328セルを独立出力。全8方向で地面・天板・上下箱・同高の地形を比較した。ガルドの槌と盾は天板から張り出すが、左右の実靴底は保証域±6.5に収まる。リコの弓は正面で本人の左、背面で左右の見え方が逆になる。支持足に歩幅を加えると立脚中は同じ床位置に留まる。攻撃両端・呼吸先頭は静止と同じ原点相対画素。
- この照合で発注側の符号・単位・時間を変える必要は生じなかった。狼の新規情報は frame 4 の下顎接触点と `bite_impact`。旧攻撃のキーと時間はそのまま使った。

## 再現する

[生成コマンドと素材追加手順](../../guildward-lab/gw30/REPRODUCE.md) と [検収結果](../../guildward-lab/gw30/VALIDATION.md) を使用する。下記はSpriteStackルートからの実行例。二つの生成先は別の未使用ディレクトリを選ぶ。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m exporters.guildward --profile gw30 --assets wooden_crate rico gard --out .phase1/gw30-stage-a
& $py -m research.gw30.verify .phase1/gw30-stage-a --stage-a
& $py -m exporters.guildward --profile gw30 --out .phase1/gw30-first
& $py -m exporters.guildward --profile gw30 --out .phase1/gw30-second
& $py -m research.gw30.package .phase1/gw30-first --compare .phase1/gw30-second --zip .phase1/gw30-handoff.zip
```

`--assets stone_pillar --motions topple` で転倒と遷移先fallenだけを含むmanifestになることも実行確認した。専用検証器の全便モードは8素材26組を必須とする。PNGのハッシュはRGBA、SHA256SUMSはファイルバイト。review/measurements.json に方向別の靴底・手持ち・引継ぎの測定値、evidence/ に原型座標と部位IDの可視画素数がある。

## 既存版の回帰

新規の .phase1/gw30-first-batch に対し以下を実施した。24°の画素数や公開セル寸法をgw30の美術合格値には転用していない。

| 対象 | 実行した検査 |
| --- | --- |
| リコ・ガルド・トビ | 各 `spritestack --modes idle`・全モード生成。`research.verify_character` の原型再生成・静止のRGBA/JSON、`verify_walk` の足裏・持ち手・RGBA/JSON、`verify_attack --published`・`verify_loops --published` のイベント・時間・公開シートを照合 |
| 雪狼 | `research.lake_monsters.build still/motion --ids wolf` と `research.lake_monsters.verify --ids wolf`。152セル、足跡のモデル座標差1.33×10⁻¹⁵単位、立体の足底重心の揺れ0.225単位 |
| 物体4種 | `research.gw30.object_regression --out <新規先>` で原型を生成し、既存の `research.verify_objects` の画素/JSON/GIF照合、支持面・支点・転動・モジュール検査を対象4種に実行。計288セル |
| 物体アトラス | `research.objects01a.verify_scale --out <新規先>`。game/scale-studyの独立再生成、配置、支持面、両足、柱と3梁のシルエット比較 |
| 公開ギャラリー | `node research/verify_catalog.cjs` と `research.gw30.gallery_smoke --browser <Chrome実行ファイル>`。HTTP一覧→個別、8素材の全26状態・動作のリンクと原寸表示、歩行の実時間進行。ブラウザ検査は任意依存のPlaywrightを使う |

## GUILDWARD側への引き継ぎ

### 原寸での観察

比較ページをChromeで直接開き、16点すべての読込、11本のGIFの通常再生の画面変化、2倍切替を確認した。矢先・玉中心に最も近い焼込部位画素の中心との距離は全方向で最大0.5px（各軸の最大値）。それぞれの原型マーカーと直近の該当ボクセル中心を画面に丸めた差は全方向で0pxだった。

- リコの射撃はW/Eで矢の長さを読める。S/Nでは奥行き方向に縮み、frame 5の矢先と弓腕の変化が手掛かりになる。トビのframe 5はNで玉が頭より上、Wで玉が身体の前方に離れる。frame 6の手は空き、frame 8は再装備。
- ガルドの打ち下ろしはW/Eでframe 4→5の縦移動、5→6の前方への押し込みが見える。盾と重なる方向もある。狼の攻撃はW/Eでframe 3の前足を浮かせる姿勢から、frame 4の口先と前足の伸びを追える。
- 大岩は12位相で鉱脈の向きが変わる。宝箱のW/Eは蝶番を軸に蓋と底箱が分かれ、背面のNは内側の露出が小さい。石柱のW/Eは52°の長さの差が大きく、90°で3個の梁と外形が揃う。接合の縁と端の石目までは一致しない。

### ゲーム取込

将来の格納先は独立版リポジトリの `assets/spritestack/gw30/`。manifestのゲームID対応を使い、`beam` は `stone_pillar/beam` を選ぶ。PNG・JSONだけをゲームに同梱できる。取込時のclassic JS化はゲーム側で行う。方向を選んでから、足元の画面位置からそのクリップのanchorを引き、描画座標を一度だけ整数化する。

攻撃開始時に世界向きを固定し、発動点・引継ぎ点を世界へ一度回す。倍速時も同じ仮想時計で音・飛翔・着弾を進める。大岩は移動距離で位相を選ぶ。梁の本数と位置は実際の `ev.beams`、宝箱の取得は `collect` が決める。

盤面で評価する項目は人物寸法・テンポ、ガルドの押し、短い柱が着地する際の先端、遮蔽・選択・早送り。石柱主案では52°に向かってブロックが細長く見える。長さ24の剛体では着地先端が3梁に18単位届かない。両案の52°・90°と1～3梁の同条件の図を添付した。0～2本で止まる実際の盤面・相手の位置に応じたクリップは次工程で判断する。
