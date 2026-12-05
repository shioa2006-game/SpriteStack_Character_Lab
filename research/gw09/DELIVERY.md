# 2026-12-05 正式納品記録

[引き渡しZIP](../../guildward-v09-gw30.zip) は **4,051,118 bytes**。SHA-256 は `de0bd0cc25ffd45f30dc4c719f50e6dce9feed69bfec531d729148fffd3d8ea3`。内部443ファイルを復号して納品ディレクトリの相対パス・SHA-256と全件照合した。ZIPと展開ディレクトリの444ファイルについて、Gitインデックスに登録するバイト列も照合した。

| 参照 | コミット |
|---|---|
| 発注・受け入れ仕様 | GUILDWARD `9aa28bfbe85e1eb8c3e3181b9178b8e95f4576c2` |
| 人間評価後の実装 | GUILDWARD `a8ee1d7a8ebaa4669df0f4e13484cc65d4cdb0a4` |
| SpriteStack開始版 | `aa5ba4294e48360092df8afe242fb8ef4e313beb` |
| 11原型・状態定義 | `5b9feb1` |
| 生成入力ツリー | `cf0dad6c2e709d76fcf1e9c161233468c9516c72` |
| 正式エクスポーター | `9397f9399cf611284dd73fe2860d4996dc54cb89` |
| 梱包・検収報告 | `a4553788e4886187da00a29d03110ccce2aed63a` |

7便72 ID、静止・状態99組、動作104組。PNG 3,693,589 bytes、シートJSON 1,332,631 bytes、非圧縮RGBA 65,157,888 bytes。A 53組・B 123組・C 14組・D 13組。正式203組の不足・重複・素材保留は0。全5,968セルの最小透明余白は1px以上。Aの1,008セルで元画像のRGBAと原点相対offsetが一致した。大岩と宝箱は原型比率の見本184セルと一致した。

20イベントの発動名・時刻・位置・方向と引き継ぎを比較した。作用点と対応する実姿勢を8方向に投影した丸め後の各軸差は最大1px。大亀の打撃は両前足の接点の中点、焼込0コマの射手は直前の装填姿勢の矢先を引き継ぐ。ソケットの意味ごとの照合結果は [acceptance.json](../../guildward-v09/gw30/acceptance.json) を参照。

## 実行記録

Python 3.12.1、NumPy 2.3.5、Pillow 13.0.0。再生成と本編との境界条件は[全体検収](../../guildward-v09/gw30/VALIDATION.md)・[引き継ぎ手順](../../guildward-v09/gw30/HANDOFF.md)に収録した。

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m exporters.guildward.v1 --out .phase1/v09-committed-reproduction --batch 5 1 2 3 4 6 7 --jobs 4
& $py -m exporters.guildward.v1 --out .phase1/v09-committed-reproduction --batch 3 4 6 7 --jobs 4
& $py -m research.gw09.verify guildward-v09/gw30 --compare .phase1/v09-committed-reproduction --game ../GUILDWARD --hashes
& $py -m research.gw09.package guildward-v09/gw30 --compare .phase1/v09-clean-rebuild --game ../GUILDWARD --zip guildward-v09-gw30.zip
python -X utf8 -m research.gw09.browser_check guildward-v09/gw30 --browser "C:/Program Files/Google/Chrome/Application/chrome.exe" --out .phase1/v09-browser-final
node research/verify_catalog.cjs
```

コミット版からの追加再生成では、第3便の一時ディレクトリを確定する際に Windows が一度 `WinError 5` を返した。第1・2・5便を保持し、第3・4・6・7便を再実行した。その出力先との全量照合と納品ハッシュ検査も7便すべてで合格した。

Chrome 158.0.8127.89 で直開き・ローカルHTTPの両方から203枚を読み込み、正式プレビューの全203状態・動作を選択した。動作を標準時計で8方向同時再生し、単発終端と停止・コマ送りを確認した。標準ギャラリーでも新規11 IDのカード・原寸・状態別リンクを確認した。

既存資産の回帰3件のWARNINGと原寸所見は[美術検収](REVIEW.md)、公式仕様の実ゲーム検収範囲は[引き継ぎ手順](HANDOFF.md)に記載した。
