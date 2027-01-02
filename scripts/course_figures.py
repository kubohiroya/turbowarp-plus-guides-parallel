"""第2〜19単元の説明図。時間の長さはすべて説明用で、実測値ではない。scripts/build.py が書き出す。"""
from figure_kit import *

FIGURES = {}   # 単元番号: (None, 図の見出し, 代替テキスト, SVG)
def add(n, alt, f): FIGURES[f'{n:02}'] = (None, f.title, alt, f.svg())
def bar(f, x, y, w, text='', c=BLUE, h=32, size=14): return f.box(x, y, w, h, text, c, size, solid=True)
def span(f, x1, x2, y, text, c=INK):
    f.line((x1, y - 5), (x1, y + 5), color=c).line((x2, y - 5), (x2, y + 5), color=c).line((x1, y), (x2, y), color=c)
    return f.t((x1 + x2) / 2, y + 19, text, 14, c)
def axis(f, y, note='時間 →　（長さは説明用）'): return f.t(464, y, note, 12, MUTE, 'end')

f = Fig(204, '計算している間は、描き直せない')
f.t(14, 85, 'メイン', 13, anchor='start').t(14, 101, 'スレッド', 13, anchor='start')
bar(f, 84, 72, 40, '描画', GREEN, 40, 13); bar(f, 124, 72, 264, '全画素を計算', BLUE, 40, 16); bar(f, 388, 72, 40, '描画', GREEN, 40, 13)
f.t(104, 60, '時計 1.0', 13, GREEN).t(408, 60, '時計 1.8', 13, GREEN)
span(f, 104, 408, 130, '最大間隔 frame：描画と描画の間', RED); axis(f, 190)
add(2, 'メインスレッドの時間の帯。描画のあとに長い計算が入り、終わるまで次の描画ができない。描画と描画の間が最大間隔frame。', f)

f = Fig(262, '画面に戻すと、間隔は短く、全体は長く')
f.t(14, 80, 'main', 15, anchor='start', bold=True); bar(f, 72, 58, 24, '', GREEN); bar(f, 96, 58, 232, '4行をまとめて計算'); bar(f, 328, 58, 24, '', GREEN)
span(f, 84, 340, 106, '長い間隔', RED)
f.t(14, 176, 'yield', 15, anchor='start', bold=True); x = 72
for i in range(4): bar(f, x, 154, 24, '', GREEN); bar(f, x + 24, 154, 58, '1行'); f.rect(x + 82, 154, 10, 32, TINT[AMBER], AMBER, 0); x += 92
bar(f, x, 154, 20, '', GREEN); span(f, 84, 176, 202, '短い間隔', GREEN)
f.rect(16, 238, 14, 14, GREEN, GREEN, 2).t(36, 250, '描画', 13, anchor='start').rect(82, 238, 14, 14, TINT[AMBER], AMBER, 2).t(102, 250, '再開を待つ時間', 13, anchor='start'); axis(f, 250)
add(3, 'mainは4行をまとめて計算するので、描画の間隔が長い。yieldは1行ごとに描画へ戻るので間隔は短いが、再開を待つ時間が加わり全体は長くなる。', f)

f = Fig(222, '計算はWorker、画面はメインスレッド')
f.t(14, 88, 'メイン', 14, anchor='start').t(14, 162, 'Worker', 14, anchor='start')
for i in range(8): bar(f, 78 + i * 47, 66, 40, '描画', GREEN, 34, 13)
bar(f, 124, 140, 244, '計算', BLUE, 34, 16)
f.arrow((98, 100), (124, 146), color=AMBER).arrow((368, 146), (402, 101), color=AMBER)
f.t(92, 128, '依頼', 13, AMBER, bold=True).t(408, 128, '結果', 13, AMBER, bold=True).t(240, 196, '計算中も描画を続けられる', 14); axis(f, 214)
add(4, 'メインスレッドがWorkerに計算を依頼し、計算中も描画を続け、終わったら結果を受け取る時間の帯。', f)

f = Fig(276, '番号で、返事を見分ける')
f.t(100, 56, '頼む側', 14, bold=True).t(380, 56, 'Worker', 14, bold=True).line((100, 64), (100, 236), color=LINE, sw=3).line((380, 64), (380, 236), color=LINE, sw=3)
for y1, y2, d, s, c, dash in ((74, 88, 1, '依頼 A（番号1）', BLUE, 0), (108, 122, 1, '1 を取り消す', RED, 1), (142, 156, 1, '依頼 B（番号2）', GREEN, 0), (176, 190, 0, '番号1：取消、または完了', BLUE, 1), (210, 224, 0, '番号2：完了', GREEN, 0)):
    f.arrow((104, y1), (376, y2), color=c, dash=dash) if d else f.arrow((376, y1), (104, y2), color=c, dash=dash)
    f.t(240, y1 - 1, s, 14, c, bold=True)
f.t(240, 262, '番号2だけを使う。取り消す前に1が終わることもある', 14, MUTE)
add(5, '番号1の依頼Aを取り消し、番号2の依頼Bを出す。番号1の返事は取消の場合も完了の場合もあるため、番号2の返事だけを使う。', f)

f = Fig(246, '始まりは含み、終わりは含まない')
f.t(16, 54, '例：10行（0〜9番）を3人で分ける', 14, MUTE, 'start')
for i in range(10):
    c = (BLUE, GREEN, AMBER)[0 if i < 3 else 1 if i < 6 else 2]
    f.rect(40 + i * 40, 72, 40, 40, TINT[c], c, 0).t(60 + i * 40, 98, i, 17, bold=True)
for a, b, c, n in ((0, 3, BLUE, 'A'), (3, 6, GREEN, 'B'), (6, 10, AMBER, 'C')):
    y = 140
    f.line((40 + a * 40 + 6, y), (40 + b * 40 - 8, y), color=c, sw=3).dot(40 + a * 40 + 6, y, 5, '', c, solid=True).dot(40 + b * 40 - 8, y, 5, '', c)
    f.t(40 + (a + b) * 20, 166, f'{n}：{a}から{b}の前', 14, c, bold=True).t(40 + (a + b) * 20, 186, f'{b - a}行', 14)
f.t(240, 214, '境界は 0、3、6、10。次の人は前の終わりから始める', 14).t(240, 234, '●は含む　○は含まない', 13, MUTE)
add(6, '0番から9番の10行を3人で分ける例。Aは0から3の前、Bは3から6の前、Cは6から10の前。始まりを含み終わりを含まないので、重複も抜けもない。', f)

f = Fig(270, '同じ行数でも、計算の量が違う')
f.rect(16, 48, 200, 160, '#fff', LINE, 0); N = 40; cost = [0] * 4
for r in range(N):
    y0 = -1.25 + 2.5 * (r + .5) / N; run = None
    for k in range(101):
        z = 0j; cc = complex(-2.3 + 3.1 * (k + .5) / 100, y0); n = 0
        while k < 100 and n < 60 and abs(z) <= 2: z = z * z + cc; n += 1
        cost[r * 4 // N] += n if k < 100 else 0
        if k < 100 and n == 60: run = k if run is None else run
        elif run is not None: f.out.append(f'<rect x="{16+run*2}" y="{48+r*4}" width="{(k-run)*2}" height="4.3" fill="{INK}"/>'); run = None
for i in range(4):
    c = (BLUE, GREEN)[i in (1, 2)]; w = 170 * cost[i] / max(cost)
    if i: f.line((16, 48 + i * 40), (216, 48 + i * 40), color=RED, dash=True)
    f.t(228, 73 + i * 40, f'担当{i+1}', 14, anchor='start').rect(278, 54 + i * 40, w, 28, c, c, 2)
f.t(364, 226, '計算の量（反復回数の合計）', 13, MUTE).t(116, 226, '黒：上限まで計算する点', 13, MUTE).t(240, 256, '中央の担当が終わるまで、全体は終わらない', 14)
add(7, 'マンデルブロ集合の画像を横4本の帯に等分した図。黒い部分が多い中央の2本は、反復回数の合計が外側の2本よりずっと多い。', f)

f = Fig(286, '空いた人が、次の帯を受け取る')
f.t(16, 72, '待っている帯', 13, MUTE, 'start')
for i in range(8): f.rect(112 + i * 42, 50, 38, 32, TINT[BLUE] if i < 3 else '#fff', BLUE if i < 3 else LINE, 3).t(131 + i * 42, 72, i + 1, 15, bold=i < 3)
free = [84.0] * 3; work = [90, 196, 120, 108, 84, 98, 68, 76]; busy = [[], [], []]
for i, w in enumerate(work):
    k = min(range(3), key=lambda j: free[j]); busy[k].append((free[k], w, i + 1)); free[k] += w + 8
for k in range(3):
    f.t(16, 137 + k * 44, f'Worker {k+1}', 13, anchor='start')
    for x, w, n in busy[k]: bar(f, x, 116 + k * 44, w, n, (BLUE, GREEN, AMBER)[k], 32, 15); f.rect(x + w, 116 + k * 44, 7, 32, '#fff', LINE, 0)
f.t(240, 262, '帯の間の白い部分は受け渡しの時間。細かく分けるほど増える', 13, MUTE); axis(f, 278)
add(8, '8本の帯を3人のWorkerに渡す例。最初に1、2、3番を配り、終わった人から順に次の帯を受け取るので、終わる時刻がそろいやすい。帯ごとに受け渡しの時間がかかる。', f)

f = Fig(260, '複製するか、使う権利を渡すか')
for y, n, c in ((50, 'copy：複製', BLUE), (146, 'transfer：移転', GREEN)):
    f.t(16, y + 12, n, 15, c, 'start', True).t(84, y + 78, '送る側', 13, MUTE).t(396, y + 78, '受け取る側', 13, MUTE)
    f.arrow((146, y + 41), (330, y + 41), color=c).box(334, y + 22, 124, 38, '画像データ', c, 15)
f.box(22, 72, 124, 38, '画像データ', BLUE, 15).t(238, 82, '同じ内容を作る', 13)
f.box(22, 168, 124, 38, '使えなくなる', RED, 15, dash=True).t(238, 178, '中身を写さない', 13)
f.t(240, 248, 'どちらでも、画像の大きさは同じ', 14, MUTE)
add(9, 'copyでは送る側と受け取る側の両方が画像データを持つ。transferでは受け取る側へ移り、送る側では使えなくなる。画像の大きさは同じ。', f)

f = Fig(276, '帯ごとに求めて、一つに集める')
f.t(102, 54, 'Map：行数を取り出す', 14, BLUE, bold=True).t(352, 54, 'Reduce：足す', 14, GREEN, bold=True)
for i, (n, a, b) in enumerate([(4, 60, 81), (2, 20, 40), (3, 40, 60), (1, 0, 20)]):
    y = 66 + i * 42
    f.box(16, y, 172, 34, f'{n}番：{b}−{a} = {b-a}', BLUE, 15).arrow((188, y + 17), (298, 129 + (i - 1.5) * 12))
f.box(298, 98, 108, 62, ['合計', '81行'], GREEN, 18, bold=True)
f.t(352, 184, '足す順番は自由', 14).t(352, 204, '1〜4番が一度ずつか', 14, RED).t(352, 222, '番号も確かめる', 14, RED)
f.t(240, 264, '4番、2番、3番、1番の順に届いた例', 13, MUTE)
add(10, '4番21行、2番20行、3番20行、1番20行の順に届いた部分の結果を足し、合計81行にする。足す順番は自由だが、番号が一度ずつ現れたかも確かめる。', f)

f = Fig(262, '初回と2回目で、含まれる時間が違う')
f.t(16, 58, '準備は実行の前に済ませておく', 13, MUTE, 'start').box(16, 68, 150, 34, 'AssemblyScript', AMBER).arrow((166, 85), (226, 85)).t(196, 78, '変換', 13).box(226, 68, 92, 34, 'Wasm', GREEN, 16, bold=True)
f.t(16, 126, '測るときに含まれるもの', 13, MUTE, 'start')
for y, n, seq in ((136, '初回', [(110, '起動・読込', AMBER), (70, '送る', GRAY), (110, '計算', GREEN), (70, '返す', GRAY)]), (184, '2回目*', [(70, '送る', GRAY), (110, '計算', GREEN), (70, '返す', GRAY)])):
    f.t(16, y + 22, n, 14, anchor='start', bold=True); x = 78
    for w, s, c in seq: bar(f, x, y, w - 2, s, c); x += w
f.t(16, 240, '* 前のWorkerを使い続ける場合。作り直せば起動・読込も毎回必要', 13, MUTE, 'start'); axis(f, 256, '長さは説明用')
add(11, 'AssemblyScriptは実行の前にWasmへ変換しておく。測る時間には、初回は起動と読込、送る、計算、返すが含まれる。Workerを使い続ければ2回目は起動と読込が不要だが、作り直せば毎回必要。', f)

f = Fig(270, '分けられない仕事は、短くならない')
for i, (p, s) in enumerate([(1, 6), (2, 3), (3, 2)]):
    y = 50 + i * 58
    f.t(14, y + 25, f'{p}人', 16, anchor='start', bold=True); bar(f, 56, y, 60, '2秒', AMBER, 38, 15); bar(f, 116, y, s * 30, f'{s}秒', BLUE, 38, 15)
    f.t(126 + s * 30, y + 17, f'合計 {2+s}秒', 14, anchor='start', bold=True)
    sp = 8 / (2 + s); f.t(126 + s * 30, y + 35, '基準' if p == 1 else f'高速化率 8÷{2+s} = {sp:g}倍、効率 {sp/p*100:.0f}%', 13, MUTE, 'start')
f.rect(56, 232, 14, 14, AMBER, AMBER, 2).t(76, 244, '分けられない', 13, anchor='start').rect(180, 232, 14, 14, BLUE, BLUE, 2).t(200, 244, '全員で分ける', 13, anchor='start').t(464, 262, '効率 = 高速化率 ÷ 人数', 13, MUTE, 'end')
add(12, '分けられない仕事2秒、分けられる仕事6秒の例。1人は8秒、2人は5秒で1.6倍・効率80%、3人は4秒で2倍・効率67%。', f)

f = Fig(268, '8列ずつ起動し、はみ出した分は書かない')
f.t(16, 54, '例：幅20の画像は、8列ずつ3組で起動', 14, MUTE, 'start')
for i in range(24):
    c = RED if i >= 20 else (BLUE, GREEN, AMBER)[i // 8]
    for r in range(4): f.rect(24 + i * 18, 88 + r * 18, 18, 18, '#fff' if i >= 20 else TINT[c], c, 0, sw=1, dash=i >= 20)
for i in range(3): f.t(96 + i * 144, 80, f'{i+1}組目', 14, (BLUE, GREEN, AMBER)[i], bold=True).line((24 + i * 144, 86), (24 + i * 144, 164), color=INK, sw=2.5)
f.line((456, 86), (456, 164), color=INK, sw=2.5)
span(f, 24, 384, 178, '画像 20列'); span(f, 384, 456, 178, '4列', RED)
f.t(240, 226, '20 ÷ 8 = 2.5 → 切り上げて 3組、24列分', 15, bold=True).t(240, 250, '列の番号が20以上なら、書かずに終わる（縦も同じ）', 14, RED)
add(13, '幅20の画像を8列ずつ処理すると3組、24列分が起動する。右端の4列は画像の外なので、書き込まずに終わる。', f)

f = Fig(290, '小さい画像では、準備の割合が大きい')
def gpu(y, n, cpu, seq):
    f.t(14, y - 8, n, 15, anchor='start', bold=True).t(14, y + 20, 'CPU', 14, anchor='start').t(14, y + 58, 'GPU', 14, anchor='start'); bar(f, 60, y, cpu, '計算', GRAY, 30, 13); x = 60
    for w, c in zip(seq, (AMBER, BLUE, GREEN, RED)): bar(f, x, y + 38, w, '', c, 30); x += w
gpu(66, '小さい画像の例', 60, [80, 14, 26, 14]); gpu(172, '大きい画像の例', 390, [80, 44, 90, 44])
for x, s, c in ((14, '初期化', AMBER), (88, 'gpuUpload', BLUE), (190, 'gpuCompute（完了待ちも）', GREEN), (372, 'gpuReadback', RED)): f.rect(x, 256, 12, 12, c, c, 2).t(x + 16, 267, s, 12, anchor='start')
f.t(464, 284, '長さは説明用。どちらが速いかは測って確かめる', 12, MUTE, 'end')
add(14, 'CPUとGPUの時間の内訳を並べた説明図。GPUには初期化、転送、完了待ちを含む計算、読戻しがある。小さい画像では準備の割合が大きく、大きい画像では計算の差が効きやすい。', f)

f = Fig(272, '大切な条件から、方式を選ぶ')
f.box(150, 44, 180, 36, '画像は基準と一致？', GRAY).arrow((330, 62), (372, 62), color=RED).t(420, 67, '違えば直す', 14, RED).arrow((190, 80), (124, 106)).arrow((290, 80), (356, 106)).t(240, 98, '一致', 13, GREEN)
for x, c, r in ((14, BLUE, ['教室で動かす作品', '操作のしやすさが大切']), (250, GREEN, ['提出用の一枚絵', '完成までの時間が大切'])): f.box(x, 106, 216, 52, r, c, 15)
f.arrow((122, 158), (122, 178)).arrow((358, 158), (358, 178)).box(14, 178, 216, 38, 'frame（最大間隔）で比べる', BLUE, 14).box(250, 178, 216, 38, 'ms（総時間）で比べる', GREEN, 14)
f.t(240, 242, '同じ入力で3回測り、中央値を使う', 14).t(240, 262, '端末・サイズ・試していない条件も書き添える', 14, MUTE)
add(15, 'まず画像が基準と一致するか確かめる。教室で動かす作品は操作のしやすさを最大間隔frameで、提出用の一枚絵は完成までの時間を総時間msで比べる。同じ入力で3回測り中央値を使う。', f)

f = Fig(268, '写真の1点は、4つの数')
SKY, SNOW, GRASS = '#8fd3ff', '#ffffff', '#5fae57'
for r, row in enumerate(['SSSS', 'SSWS', 'SWWW', 'GGGG']):
    for c, v in enumerate(row): f.rect(22 + c * 30, 52 + r * 30, 30, 30, {'S': SKY, 'W': SNOW, 'G': GRASS}[v], LINE, 0)
f.rect(22, 52, 30, 30, SKY, RED, 0, sw=3).t(82, 192, '写真の一部（拡大）', 13, MUTE)
f.arrow((54, 67), (186, 67), color=RED)
for i, (n, v, c) in enumerate((('赤', 143, RED), ('緑', 211, GREEN), ('青', 255, BLUE), ('不透明度', 255, GRAY))):
    f.t(221 + i * 66, 56, n, 14, c, bold=True).box(192 + i * 66, 64, 58, 36, v, c, 17)
f.t(320, 126, 'それぞれ 0〜255。大きいほど強い', 14)
f.t(320, 160, '点を左上から順に並べる', 14, MUTE).arrow((320, 168), (320, 190))
f.cells(40, 212, [143, 211, 255, 255, 143, 211, 255, 255], 46, 34, 0, {0: RED, 1: GREEN, 2: BLUE, 3: GRAY}, 15).t(426, 234, '…', 18)
f.t(132, 262, '1つ目の点', 12, MUTE).t(316, 262, '2つ目の点', 12, MUTE)
add(16, '写真を拡大すると、小さな点が並んでいる。空の1点は、赤143、緑211、青255、不透明度255の4つの数になる。次の点の4つの数がその後に続き、1列の長い並びになる。', f)

f = Fig(262, '同じ関数を、全部の数に使う')
f.t(14, 62, '写真の数', 14, anchor='start', bold=True).t(14, 222, '計算後', 14, anchor='start', bold=True)
before = [143, 211, 255, 255, 255, 217, 74, 255]
for i, v in enumerate(before):
    x, keep = 92 + i * 47, i % 4 == 3
    c = GRAY if keep else BLUE if i < 4 else GREEN
    f.t(x + 21, 40, i, 12, MUTE).box(x, 46, 42, 30, v, c, 15).arrow((x + 21, 78), (x + 21, 104), color=c)
    f.arrow((x + 21, 172), (x + 21, 200), color=c).box(x, 202, 42, 30, v if keep else 255 - v, c, 15)
f.box(92, 106, 183, 64, ['Worker 1', '255 − 数'], BLUE, 15).box(280, 106, 183, 64, ['Worker 2', '255 − 数'], GREEN, 15)
f.t(278, 252, '番号を4で割った余りが3なら不透明度。そのまま残す', 14, MUTE)
add(17, '写真の数を2つのWorkerが手分けし、1つ1つを同じ関数で計算する。赤、緑、青は255から引いた数になり、番号を4で割った余りが3の不透明度は255のまま残る。', f)

f = Fig(268, '写真を、次の計算に渡す')
f.box(16, 46, 124, 54, ['Compute', '明るくする'], BLUE, 15).box(340, 46, 124, 54, ['Parallel', 'ぼかす'], GREEN, 15)
f.arrow((144, 73), (336, 73), color=AMBER, sw=3).t(240, 62, '写真の配列データ', 14, AMBER, bold=True).t(240, 94, 'どちらもWorkerで計算', 13, MUTE)
f.line((16, 116), (464, 116), color=LINE, sw=1)
for x, n, c, text, dash in ((16, '渡しきる', RED, '使えなくなる', True), (248, '写す', BLUE, '写真が残る', False)):
    f.t(x + 108, 138, n, 16, c, bold=True).t(x + 46, 160, '手元', 13, MUTE).t(x + 170, 160, 'Worker', 13, MUTE)
    f.box(x, 168, 92, 38, text, c, 14, dash=dash).arrow((x + 96, 187), (x + 124, 187), color=c).box(x + 128, 168, 88, 38, '写真', GREEN, 15)
f.t(240, 234, 'ぼかしている間も、時計の針は動く', 14).t(240, 256, '後で使う写真は、写して渡す', 14, MUTE)
add(18, 'Computeが明るくした写真の配列データを、Parallelに渡してぼかす。渡しきると手元では使えなくなり、写すと手元にも残る。どちらの計算もWorkerで行い、時計の針は動き続ける。', f)

f = Fig(262, '書くのは、関数2つだけ')
for i in range(4):
    y = 50 + i * 44
    f.box(16, y, 92, 34, f'棒 {i}' if i < 3 else '…', GRAY, 15).arrow((110, y + 17), (146, y + 17))
    f.box(150, y, 96, 34, '面積' if i < 3 else '…', BLUE, 15).arrow((248, y + 17), (290, 124 + (i - 1.5) * 12), color=BLUE)
f.box(294, 92, 84, 64, ['2つの数を', '足す'], GREEN, 15).arrow((380, 124), (400, 124), color=GREEN).box(404, 96, 64, 56, ['円周率'], AMBER, 16, bold=True)
f.t(198, 246, '関数 area', 15, BLUE, bold=True).t(336, 180, '関数 add', 15, GREEN, bold=True).t(336, 202, '何度も使って1つに', 13, MUTE)
add(19, '棒の番号ごとに関数areaが面積を求め、関数addが2つの数を足すことを繰り返して、円周率という1つの答えにする。', f)

f = Fig(262, '次の温度は、まわり4マスの平均')
for x, y, v, c in ((76, 46, 100, RED), (16, 106, 0, BLUE), (136, 106, 0, BLUE), (76, 166, 0, BLUE)): f.box(x, y, 56, 56, v, c, 18, bold=True)
f.box(76, 106, 56, 56, '？', AMBER, 20, bold=True).arrow((204, 134), (232, 134))
f.box(236, 90, 138, 88, ['100＋0＋0＋0', 'を、4で割る'], GREEN, 16).arrow((376, 134), (400, 134)).box(404, 106, 60, 56, '25', AMBER, 20, solid=True)
f.t(240, 246, 'どのマスも、同じ関数 heat で計算する', 15)
add(20, '上のマスが100度、左、右、下のマスが0度のとき、真ん中のマスの次の温度は、4つの平均の25度になる。', f)
