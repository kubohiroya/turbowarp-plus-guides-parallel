# プラとモコの並列プログラミング講座

[英語版](https://kubohiroya.github.io/turbowarp-plus-guides-parallel/en/)

[Epic #255](https://github.com/kubohiroya/turbowarp-plus-packages/issues/255) の15単元と、たくさんの数を題材にした応用編5単元です。[図解目次](docs/talk-lessons/index.html) から会話付き作品を開きます。右上の「ステージ」に切り替え、左上の「実習スタートを送る」ブロックをクリックします。実験手順のページからは、緑の旗で実行する従来の実習単独版も開けます。

| 編 | 内容 | 課題 |
|---|---|---|
| [前編 01〜05](docs/talk-lessons/index.html#p1) | 同時進行・画面の応答性・非同期の依頼 | [#265](https://github.com/kubohiroya/turbowarp-plus-packages/issues/265) |
| [中編 06〜10](docs/talk-lessons/index.html#p2) | 分割・固定割当・動的割当・所有権・集約 | [#268](https://github.com/kubohiroya/turbowarp-plus-packages/issues/268) |
| [後編 11〜15](docs/talk-lessons/index.html#p3) | Wasm・高速化率・WebGPU・授業内発表 | [#266](https://github.com/kubohiroya/turbowarp-plus-packages/issues/266) |
| [応用編 16〜20](docs/talk-lessons/index.html#p4) | 写真を数の配列にする・全部の数に関数を使う・計算の結果を次の計算に渡す・たくさんの答えを1つにまとめる・落ち着くまでくり返す | — |

[学習パス](docs/learning-path.html) では、各編のリンクから単元を確認できます。各単元に前提知識、目標、注目するブロックと設定、操作、問い、端末条件を示し、「説明できたか確かめる」で評価の観点を確認できます。01は標準ブロックを使います。02〜15のSB3は、配布元を確認できる場合だけ TurboWarp-Parallel のサンドボックス外実行を許可してください。16〜20が使う拡張は、各単元の手順ページに書いてあります。実行できない場合は「未実施」と記録してください。[13](docs/talk-lessons/13.html)・[14](docs/talk-lessons/14.html) にはソフトウェア実行の記録と考察問題もあります。物理GPUの測定値とは区別します。

[実験シート](docs/sheet.html) と [CSV](docs/sheet.csv) を条件ごとに使います。回答は自動送信されません。観察後に解答例を開き、条件を変えて再試行します。授業中の実験では、初回値と3回の中央値、画素の一致と差分、経過時間と画面の応答性を分けて記録します。未計測値をゼロとして扱いません。

## Webの学習記録

[第12単元の「自分で試す」](https://kubohiroya.github.io/turbowarp-plus-guides-parallel/talk-lessons/#chapter-12) では、問題を開く前に「この単元の学習記録」で保存欄 A〜D を選ぶと、正誤・回答回数・利用したヒント・実習の自己申告をこのブラウザーに残せます。再開するときは同じ欄を選んでください。一時利用のままならページを閉じると記録は消えます。

保存欄は同じブラウザーを使う人にも見えます。共有端末では必要に応じて単元の記録をJSONに書き出し、「この欄を消す」で削除してください。同じ教材版で読み込めます。入力した答えや作品は保存されず、教員への自動送信もありません。

## 共通テンプレート

[プラとモコの講座テンプレート](https://www.npmjs.com/package/@kubohiroya/turbowarp-plus-guides-template) を利用します。生成器、キャラクター、図解目次、会話付きSB3の組み立てと雛形のテストはテンプレート側で管理します。この講座は単元の内容、並列拡張、実験用作品、用語索引、実験シートと統合検査を管理します。

依存先は package.json の npm バージョン指定と package-lock.json のハッシュで固定します。隣にテンプレートを置く必要はありません。更新時はレビュー済みの公開バージョンを指定してから、次の手順で再生成・検査します。

```sh
npm ci --ignore-scripts
npm run build
npm test
git diff --stat -- docs story
```

`npm test` は共通の `npm run check:variable-panel` を実行します。実習単体と会話付き作品を照合し、変数・リストの表示対象がある19単元に「変数」ボタンの案内があることも確認します。

単元ごとの条件は [story/course.tsv](story/course.tsv) で編集します。共通テンプレートの学習パスに [scripts/learning-path.mjs](scripts/learning-path.mjs) が実験条件と手順へのリンクを加え、生成後の検査で全20単元を照合します。第15単元も固定割当と動的割当を使うため Web Worker が必要です。

## 英語版

[英語版を開く](https://kubohiroya.github.io/turbowarp-plus-guides-parallel/en/)

英語版は、日本語の正本に `story/locales/en/` の訳を当てて作ります。`docs/en/` を直接編集しません。

- `<単元ID>.yml`: 会話、実習の作品、目標、課題、図解の中の文の訳。`common.yml` は全単元で共通の訳、`course.yml` は講座名と追加ページの名前。
- `practice/pages.yml`: 手順ページ（`docs/en/talk-lessons/NN.html`）と学習パスだけにある文。手順ページは日本語の完成したページの文を差し替えて作るので、手順や表は一致します。`practice/glossary.yml`: 用語索引。`practice/systems.yml`: システム実験室の動く表と受付作品。`practice/figures.yml`: 操作結果の図の見出し。
- `pages/sheet.html`・`pages/systems.html`: 手書きの実験シートとシステム実験室。
- `figures/guide/`: 英語の操作結果の図。`npm run figures:guide -- 単元ID --locale=en` が英語のエディターから作ります。コミットします。

どの訳にも原文 `ja` と訳文 `en` を書きます。日本語の原文を変えたのに訳を直していないと、ビルドが止まります。並列拡張の「並列処理の記録」のボタンは日本語だけなので、英語のページでも日本語のボタン名を示します。`npm run check:locales` は、日本語版とのブロック構造の一致、残った日本語、リンクを検査します。手順ページ、用語索引、実験シート、システム実験室は `scripts/locales.mjs` が仕上げ、`tests/locales.mjs` が検査します。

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

Node.js 24以上、Python 3、PyYAML、PlaywrightとChromiumを使用します。講座固有の生成器が演習と台本を作り、共通テンプレートが目次・用語索引・会話付き作品を生成します。

```sh
npm ci
npm run build
python -B scripts/check.py
```

正本は [course.tsv](story/course.tsv)、[図解用語](story/diagram-terms.tsv)、[初回の台本](story/lessons/parallel-start.k4.yml)、[02〜20の会話](story/dialogue.tsv)、[実験補足](scripts/supplements.py)。単独版と会話付き作品では実習の開始操作が異なります。

[実習生成器](scripts/labs.py) は02のSB3に記録されたJavaScriptと [SHA-256](docs/talk-lessons/extension.sha256) を照合してから、02〜15のSB3を生成する。CIは外部から最新版を自動取得しない。明示的な拡張更新に限り、npmで公開された `@kubohiroya/turbowarp-parallel` のファイルを取得して渡す。公式の公開版と1バイトでも違うとEditorで確認画面が出るため、内容は書き換えない。

```sh
npm pack @kubohiroya/turbowarp-parallel@0.2.1 --pack-destination /tmp
tar xzf /tmp/kubohiroya-turbowarp-parallel-0.2.1.tgz -C /tmp
python -B scripts/build.py /tmp/package/dist/parallel.js
npm run build:course
python -B scripts/check.py
```

[写真の実習の生成器](scripts/photo_lab.py) は16〜18のSB3を、[1つにまとめる実習の生成器](scripts/reduce_lab.py) は19のSB3を、[落ち着くまでくり返す実習の生成器](scripts/heat_lab.py) は20のSB3を作る。拡張は埋め込まず、版を固定したCDNのURLで読み込む。版を上げるときは、それぞれの `URLS` を直し、その単元を公開中の Plus Editor で動かして、会話に出てくる値と照らし合わせる。Named Functions 0.30.0 以降には、Compute 0.6.1 以降と Parallel 0.5.1 以降が必要。変数のIDは名前と別にする。同じだと、英語版でコスチュームの名前を訳せない。

窓幅320・768・1280で内部リンク、レイアウト、図、入力欄を検証し、SB3の構造を検査する。ブラウザ実測の取り直しは `python scripts/reference.py` を明示実行し、本文の数値と測定環境も更新する。

[App版記録](app-release.json) は4.0.124。公式ベース作品とハッシュを照合し、再生ランタイムはバージョンとSHA-256を固定した参照で利用します。初回読込にはネットワークが必要です。

## 出典

Copyright 2026 Hiroya Kubo. [MPL-2.0](LICENSE.MPL-2.0)。プラとモコのSVG、[生成記録](story/asset-generation.json)、台本の構成、App版記録は [Git講座 b437142](https://github.com/kubohiroya/turbowarp-plus-guides-git/tree/b437142349057321563998f6050c02cb76baaca6) から継承。原画と台本・制作支援コードにAI支援を使用した。教材は独立リポジトリ turbowarp-plus-guides-parallel 向けで、拡張本体や依存パッケージを同梱しない。

[TurboWarp-Parallel](https://github.com/kubohiroya/turbowarp-parallel) の配布コードはMPL-2.0、組み込みコードのライセンスは配布元の記載に従う。GPUの保存記録は[同拡張の計測資料](https://github.com/kubohiroya/turbowarp-parallel/blob/main/docs/webgpu.ja.md)を利用した。

### 用語索引の更新

各単元の会話を対象に、`story/terms.tsv` の各行を ID、見出し語、ひらがなの読み、定義の順にタブで区切ります。見出し語は台本の表記に合わせます。長い一致を優先し、Web版の最初の出現に説明を添えます。Node.js 24以降を用意して `npm run build` で再生成し、`npm run check:glossary` で全語・全単元・会話と台本のリンク先を検査します。

生成・検査の正本は [講座の共通テンプレート](https://github.com/kubohiroya/turbowarp-plus-guides-template) の `src/glossary.mjs` です。版は `package.json` と `package-lock.json` で固定し、更新するときは依存の版を上げて再生成・検査します。

操作を案内する台詞に `point` を指定し、共通テンプレートで対象を検証して `guideAutoPopout` を有効にします。とびだすガイドをオフにすると、同じタブでは次の単元でもその選択を保ちます。

## 説明の図

どの単元も、四つの場面のすべてに図を付けます。

| 場面 | 図 | 定義 |
|---|---|---|
| 動機 | 疑問の図。答えは描かない | [scene_figures.py](scripts/scene_figures.py) の `ask` |
| 機能 | 仕組みの図 | [course_figures.py](scripts/course_figures.py) の `add` |
| 使い方 | 操作した結果の図 | 次の節 |
| 補足 | 答えの図 | [scene_figures.py](scripts/scene_figures.py) の `tell` |

WasmとWebGPUの仕組みは、[engine_figures.py](scripts/engine_figures.py) の図で順に見せます（11・13・14・17）。19と20の図も同じファイルにあります。図と一緒に足す台詞は [figure-lines.tsv](story/figure-lines.tsv) に、単元、場面（`feature` か `more`）、話者、台詞、図の名前の順に書きます。図の中の数は、拡張の実際の計算か保存した記録に合わせ、説明用の長さにはそう書きます。英語版では文字が長くなるので、`docs/en/work/figures/` の図で、はみ出しや重なりを目で確かめます。

## 操作の案内と結果の図

操作や編集を頼むときは、台詞だけで終わらせません。「使い方」の場面で、次の二つを1組にします。

1. **プラが頼む**: `ask` の台詞と同時に、とびだすガイドが `point` の場所を指します。
2. **モコが結果を見せる**: `see` の台詞に、変更後のブロックと、実行後の変数一覧（単元1はステージ）の図を添えます。

定義は `story/guide.json` です。各単元で、いちばん大事な操作と、間違えやすい操作（更新の忘れ、片方だけの修正など）を選びます。

- ブロックは `{"block": 命令, "field": 変数やリストの名前, "name": 自作ブロックの名前, "has": 書かれた値, "nth": 何番目（0から）, "input": 入力欄}` で選びます。
- `edit` は変更です。`set` と `to` で値を変え、`remove` で外し、`open` と `keep` で、入れたブロックを外して中の1つだけを残し、`add` と `item` ですぐ下にリストへの追加（`wait` なら「秒待つ」）を足します。
- `npm run figures:guide -- 単元ID` が、実際の Plus Editor で変更後の作品を動かし、その結果から図を作ります。結果を手で書かず、出力された値と `see` を照らし合わせます。先に `npm i --no-save playwright` が要ります。図はコミットします。
- スプライトのある作品でも変数一覧だけを見せるときは、`figure` に `"panel": true` を書きます。
- 横に長いブロックは、`changes` に変えた値を書くと、図の上に大きく出ます。
- ビルドでは `scripts/guide.mjs` が台本に台詞を入れ直します。台本の `-guide-` の付いた台詞は直接直さず、`story/guide.json` を直します。
- 会話中は旗が話の進行に使われるので、作品は「実習スタートを送る」のクリックで動かしてもらいます。
- 時間の値は測定の一例です。端末や回で変わるので、台詞では件数・合計・画素一致など、毎回同じになる結果を中心に書きます。
- 第13・14単元の図は、GPUのない端末でも `GPU=cpu npm run figures:guide -- parallel-13 parallel-14` で作れます。GPU用の計算を実際に動かしますが、CPUが代わりをするので、時間はGPUの値ではありません。図にもそう書き、台詞では、例であることを断ります。GPUのある端末で作り直すときは `GPU=cpu` を外し、図の値と台詞を照らし合わせます。
