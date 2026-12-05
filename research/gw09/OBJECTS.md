# 第一・第二章の追加原型

半単位の材質・部位ボクセルから8方向を撮影する。標準24°は公開台帳、ゲーム用30°は正式便のシートから確認できる。各ディレクトリに build_model.py、object.json、model.npz、quality.json がある。

| 原型 | 役割と原寸での識別点 |
|---|---|
| [石ブロック](../../objects/stone_block/) | 切石の継ぎ目が走る、1段の平天板。 |
| [ひび岩](../../objects/cracked_rock/) | 割れ目が側面を走る岩。2段と3段の状態を持つ。 |
| [がれき](../../objects/rock_rubble/) | 低い側石に囲まれた中央の踏面。1段と2段。 |
| [眠る風の石](../../objects/sleeping_windstone/) | 波形の刻線と苔色の基壇を持つ石。 |
| [雪の針葉樹](../../objects/snowy_conifer/) | 枝先に常緑色を残した四層の雪冠。 |
| [畑のかぼちゃ](../../objects/field_pumpkin/) | 畝のある橙色の実と曲がった茎。 |
| [柵](../../objects/field_fence/) | 二本の杭に釘で留めた横桟。 |
| [動かせない小岩](../../objects/road_rock/) | 土に埋まった扁平な三つの石。 |
| [鉱石車](../../objects/quarry_cart/) | 鉄輪、帯金、青灰色の鉱石を積む小車。 |
| [ギルドの執務机](../../objects/guild_desk/) | 帳面と羽根ペンを置いた引き出し付きの長机。 |
| [ギルドのランク旗](../../objects/guild_banner/) | 青布と金縁の吊旗。星の座標は別途提供。 |

石ブロックの支持中心は8、がれきは8と16。ひび岩は支えにならず、王冠状の上部の有無で高さを切り替える。針葉樹の雪冠・車の車輪・机の脚・旗の吊棒の張り出しは占有を拡張しない。旗の星はゲームで合成する。

標準原型の再構築例は `python -m objects.stone_block.build_model --out .phase1/block.npz`、標準投影は `python -m objects.bake stone_block --model .phase1/block.npz --out .phase1/block-standard`。全オブジェクトの再構築・支持・標準画像は `python -m research.verify_objects --out .phase1/object-rebuild` で検査する。出力先は新規ディレクトリを使用する。
