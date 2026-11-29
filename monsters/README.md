# モンスターの生成ソース

新規モンスターは `monsters/<id>/` にモデル生成コード、材質、部位、必要な動作と品質条件をまとめます。既存の [GOBLIN BRUTE](../characters/goblin_brute/) と [SKELETON GUARD](../characters/skeleton_guard/) は元の配置とコマンドで再生成できます。

GUILDWARDの小鬼・盗っ人小鬼・雪小鬼は `goblin` の造形と動作を共有し、各素材の `colors.json` で配色を指定します。骨の射手は `archer` から生成します。[4体の再生成・攻撃の確認・盤面比較](../research/guildward_monsters/README.md)

岩人形と氷の岩人形は `golem` の立体・関節・打撃を共有します。洞コウモリは `bat/rig.json` の関節と指骨の間に翼膜を張り、滞空・飛行・急襲を同じカメラで焼きます。[石切り場の3体の再生成と比較](../research/quarry_monsters/README.md)

粘体は裾と胴を順に伸縮させ、水霊は浮いた胴と水流を一緒に動かし、雪狼は対角の四足で速歩します。[氷の湖・雪原の3体の再生成と比較](../research/lake_monsters/README.md)

第1章ボスの岩喰い大亀は同じ立体から通常・転覆の静止を生成し、横転・もがき・起き上がりを独立したクリップにしています。[再生成・接地の検証](../research/turtle/README.md) · [転覆の連続再生](../docs/turtle.html)

第2章ボスの雪喰い大猪は同じ四足・牙・動作に額、肩、脇腹の氷板を重ねます。霜の有無を保ったまま、予告から疾走、通常停止または衝突後の目回しへ進めます。[再生成と検証](../research/boar/README.md) · [雪原での比較](../docs/boar.html)

人型は既存リグを適用できるか確認します。四足・飛行・特殊形状は最初の制作時に方向数、支持点、輪郭、必要な状態・動作を決め、検証方法と再現手順を `research/` に記録します。これらの専用生成処理は今後の研究対象です。

検証済みの素材を `docs/assets/<id>/` に置き、台帳に `type: "monster"` と該当するサブ分類、実際に公開した状態・動作を登録します。ゲームへの所属は採用が決まった時点で追加します。[素材台帳の仕様](../docs/TECHNICAL_DESIGN.md#素材台帳とギャラリー)
