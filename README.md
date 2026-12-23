# プラとモコの並列プログラミング講座

[開発課題 #264](https://github.com/kubohiroya/turbowarp-plus-packages/issues/264) に対応する P0 体験版。配布元はこのディレクトリの `docs/` 一式。展開して [入口](docs/index.html) をブラウザで開く。紙芝居の会話を静的HTMLで読める。練習作品は標準Scratchブロックで動く。Plus Editorを開くときはネット接続が必要。

- [学習パス](docs/learning-path.html) に全15単元の前提、目標、問い、操作、評価観点、端末条件を掲載。02〜15は制作計画。
- [初回](docs/talk-lessons/index.html) は [DSL4台本](story/lessons/parallel-start.k4.yml) の会話を表示し、[練習用SB3](docs/talk-lessons/parallel-01.sb3) を別配布する。App上の会話と練習を結線したSB3は #265 で扱う。
- [実験シート](docs/sheet.html) と [CSV](docs/sheet.csv) を条件ごとに使う。回答は自動送信されない。

## 第1回の授業例（12分）

1. 予想（2分） 緑の旗を押したときのA・Bの到着順と理由を記入する。
2. 操作（3分） 新しい作品として練習用SB3を読み込む。両方の待ち時間が0.2秒であることを確認して緑の旗を押す。
3. 観察（2分） Bの待ち時間だけを0.4秒にし、再度開始。AとBが進む順番と到着順を記録する。
4. 説明（3分） 交代して動く図を開く。画面の動きだけから、実際に使ったCPU数を判断できるかを説明する。
5. 再試行（2分） 今度はAを0.4秒、Bを0.2秒にして順序を予想し直す。最後に両方を0.2秒へ戻し緑の旗で初期化する。

解答例。どちらも12歩、1歩30で、xは−180から180に変わる。最初はほぼ同時に着き、Bの待ちを長くするとAが先に着く。待ち時間の合計は2.4秒と4.8秒だが、実際の到着時刻は更新間隔にも左右される。交代でも同様の動きになるため、同時に見えることだけでは並列実行の証拠にならない。

教員は「同時に見えた」という観察と「別々のコアだった」という推測を分けて記述できたかを見る。先着順だけなら、交代の図を指して同じ動きが作れるか再考してもらう。ブラウザが非アクティブだと待ち時間が変わるため同じ条件で比べる。

## 第3回の事前記録

[記録元](scripts/reference.py) と [測定データ](story/reference.json) を添付。拡張や描画を経ない独立したブラウザ実験。80行ごとの中央値は8.1ms、1行ごとは339.8ms。制御が戻る最長間隔の中央値はそれぞれ8.1ms、7.1ms。行ごとの最後の試行で19.4msまで延びており、1回の値だけで傾向を結論づけない。反復回数の和だけでは画素単位の一致を保証できない。GPU非対応時の比較資料は #263・#266 の実測後に追加する。

## 再生成と検証

Python 3、PyYAML、ブラウザ試験用にPlaywrightとChromiumを使用する。初回に `python -m pip install PyYAML playwright` と `python -m playwright install chromium` を実行する。既存のChromiumは環境変数 CHROMIUM で指定できる。

```sh
python -B scripts/build.py
python scripts/check.py
```

全単元の正本は [course.tsv](story/course.tsv)。初回の図版は台本と同じディレクトリの figures に置く。窓幅320・768・1280で内部リンク、レイアウト、図、入力欄を検証し、SB3の構造を検査する。ブラウザ実測の取り直しは `python scripts/reference.py` を明示実行し、本文の数値と測定環境も更新する。

[App版記録](app-release.json) は参照講座から継承した統合候補版4.0.124で、今回の静的プレビューはランタイムに依存しない。公開時に使用した版・ハッシュを記録する。共通ランタイムの更新だけでは教材を再生成しない。

## 出典

Copyright 2026 Hiroya Kubo. [MPL-2.0](LICENSE.MPL-2.0)。プラとモコのSVG、[生成記録](story/asset-generation.json)、台本の構成、App版記録は [Git講座 b437142](https://github.com/kubohiroya/turbowarp-plus-guides-git/tree/b437142349057321563998f6050c02cb76baaca6) から継承。原画と台本・制作支援コードにAI支援を使用した。教材は独立リポジトリ turbowarp-plus-guides-parallel 向けで、拡張本体や依存パッケージを同梱しない。
