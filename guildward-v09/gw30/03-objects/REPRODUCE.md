# 第3便の再生成

SpriteStack のコミット `9397f9399cf611284dd73fe2860d4996dc54cb89` をチェックアウトし、リポジトリのルートから次を実行する。
原型・アトラスを含む入力ツリーの版は `cf0dad6c2e709d76fcf1e9c161233468c9516c72`。発注は GUILDWARD `9aa28bfbe85e1eb8c3e3181b9178b8e95f4576c2` の JSON を同梱した。
Python 3.12.1、NumPy 2.3.5、Pillow 13.0.0。

```powershell
.\.venv\Scripts\python.exe -m exporters.guildward.v1 --batch 3 --out .phase1/rebuild-gw09
.\.venv\Scripts\python.exe -m research.gw09.verify .phase1/rebuild-gw09 --batch 3
```

各便の manifest の sheets から PNG と JSON を相対参照する。全便を再生成するときは --batch を省く。
