# gw30 第1便の再生成

生成元 SpriteStack `61a7f40fd3bdbf47cf5d1c1ff6537ad24bc1a983`、エクスポーター 0.1.0 `4a8e75ca3aad8c2472efa0e667d6f6e1fe639009`。SpriteStack リポジトリのルートでこのエクスポーター版を使う。動作確認環境は Python 3.12.1, NumPy 2.3.5, Pillow 13.0.0。乱数の使用なし。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m exporters.guildward --profile gw30 --assets wooden_crate rico gard tobi wolf boulder stone_pillar treasure_chest --out .phase1/gw30-rebuilt
```

出力先は新しいディレクトリを指定する。全便の検収コマンドは同梱の VALIDATION.md に記載する。`--assets rico --motions walk attack` のように絞り込める。指定した単発の遷移先も同梱する。実行時に読むものは manifest と sheets の相対パスだけでよい。

## 入力と投影

- 人型は `characters/<id>/character.json` の原型・リグ・各クリップから共通 bake が解いた姿勢・二次運動・弓弦・装備の離手を使う。足元相対の原型座標を保持する。静止キーには原型格子を使う。雪狼は `monsters/wolf/{model,motions}.json` と build_model の各キーから四足と顎を再造形する。
- `docs/studies/objects01/guildward-scale.json` の高さ換算を姿勢・接地決定後に適用する。人物と狼は g=1。物体は `research.objects01.game_projection` で作った `docs/studies/objects01/game.{png,json}` の `<asset>/<state>`、全8方向・全列を使用する。atlas の rect と原点相対 offset を保って固定セルに詰める。配置・角度・支点・終端は `docs/assets/<id>` の状態別JSONに従う。物体の geometry・bounds・支点・支持中心は元の原型単位。
- 水平密度は 32/(14√2)、角度は30°。レイ描画用の格子Zだけを g/(密度×cos30°) 倍する。各方向を元の立体から描く。ゲームは世界Zに gZ/8 を一度だけ適用する。打点・引継ぎ点は元のモデル空間にある。歩行と攻撃を含む全シートで原点が足元または底面に対応する。
- 素材を追加する際は `exporters/guildward/profile.py` の ORDER に SpriteStack ID、ゲームID、対応アダプター・状態を追加する。既存と異なるリグ、エフェクト、複数列の飛翔は `sources.py` に対応する描画・引継ぎ処理を実装し、新規出力先で元のキー・RGBA・支持点を検査する。旧Zの例外は寸法研究のプロファイルに従う。
