"""Wasm と WebGPU の仕組みを順に見せる図。台詞との対応は story/figure-lines.tsv。

数値は、教材の計算（turbowarp-parallel の assembly/mandelbrot.ts と src/gpu.ts）に合わせる。
時間の長さは説明用で、実測値ではない。
"""
from figure_kit import *
from scene_figures import bar, span, note, left, quarter

DETAIL = {}   # 図の名前: (図の見出し, 代替テキスト, SVG)
def add(name, alt, f): DETAIL[name] = (f.title, alt, f.svg())

# ---- 11 Wasm ----
f = Fig(290, '変換は、いつ、誰がする？')
for y, n, c, seq in ((50, 'JavaScript', AMBER, (('文字のまま', 'プログラム'), ('読んで', '変換'), ('実行', ''))), (160, 'Wasm', GREEN, (('AssemblyScript', 'から変換'), ('命令の数', '00 61 73 6D …'), ('実行', '')))):
    left(f, 16, y + 10, n, 16, c, True)
f.line((166, 46), (166, 262), color=MUTE, dash=True); f.t(88, 280, '作品を作る人', 13, MUTE).t(318, 280, 'ブラウザの中', 13, MUTE)
f.box(20, 72, 130, 50, ['文字のプログラム', 'for (…) { … }'], AMBER, 14).arrow((152, 97), (182, 97)).box(186, 72, 126, 50, ['読み取って', '変換する'], AMBER, 14).arrow((314, 97), (352, 97)).box(356, 72, 108, 50, '実行', BLUE, 17, solid=True)
f.box(20, 182, 130, 50, ['先に変換する', '00 61 73 6D …'], GREEN, 14).arrow((152, 207), (182, 207)).box(186, 182, 126, 50, ['確かめて', '機械の命令へ'], GREEN, 14).arrow((314, 207), (352, 207)).box(356, 182, 108, 50, '実行', BLUE, 17, solid=True)
f.t(318, 252, 'どちらも、ブラウザの中で仕上げる', 13)
add('wasm-path', 'JavaScriptは文字のプログラムのまま届き、ブラウザが読み取って変換してから実行する。Wasmは作る人が先に変換しておき、届いた命令の数をブラウザが確かめ、機械の命令にして実行する。', f)

f = Fig(282, '数の種類を、先に決めておく')
f.t(122, 56, 'JavaScript', 16, AMBER, bold=True).t(358, 56, 'AssemblyScript → Wasm', 16, GREEN, bold=True)
f.box(16, 68, 212, 40, 'let x = 0', AMBER, 16).box(252, 68, 212, 40, 'let x: f64 = 0', GREEN, 16)
f.box(16, 148, 212, 66, ['動かしながら', '数か、文字かを調べる'], AMBER, 15).box(252, 148, 212, 66, ['f64：小数', 'i32：整数'], GREEN, 15)
f.arrow((122, 110), (122, 144), color=AMBER).arrow((358, 110), (358, 144), color=GREEN)
f.t(240, 242, '教材の計算では、どちらも64ビットの小数を使う', 14).t(240, 264, 'だから、答えは同じになる', 15, GREEN, bold=True)
add('wasm-types', 'JavaScriptは動かしながら数の種類を調べる。Wasmは小数のf64か整数のi32かを先に決めておく。教材の計算はどちらも64ビットの小数を使うので、答えは同じになる。', f)

f = Fig(300, 'Wasmは、自分のメモリーに書く')
f.box(16, 46, 448, 158, '', GRAY); left(f, 28, 68, 'Worker', 15, INK, True)
f.box(32, 80, 240, 108, '', GREEN); left(f, 44, 102, 'Wasmのメモリー', 14, GREEN, True)
f.box(44, 114, 74, 40, '準備用', GRAY, 13).box(122, 114, 138, 40, '画素の並び', GREEN, 15, solid=True)
left(f, 44, 176, '0番〜', 12, MUTE); left(f, 122, 176, '65536番〜', 12, MUTE)
f.arrow((264, 134), (330, 134), color=RED, sw=3).t(302, 120, '写す', 14, RED, bold=True).box(334, 114, 118, 40, '渡せるデータ', AMBER, 14)
f.arrow((393, 158), (393, 226), color=AMBER, sw=3); left(f, 404, 194, '渡す', 14, AMBER, True)
f.box(290, 230, 174, 34, 'メイン：画面に描く', BLUE, 14)
left(f, 16, 236, 'wasmCopy', 16, RED, True); left(f, 16, 258, '赤い矢印の「写す」時間', 14)
f.t(240, 288, 'Wasmのメモリーは渡しきれないので、写してから渡す', 13, MUTE)
add('wasm-memory', 'Workerの中で、Wasmは自分のメモリーの65536番から画素を書く。それを渡せるデータに写し、メインに渡す。写す時間がwasmCopy。', f)

f = Fig(300, '4人が、それぞれWasmを準備する')
for i in range(4):
    y = 50 + i * 38; left(f, 14, y + 22, f'Worker {i+1}', 13); x = 82
    for w, c in ((58, AMBER), (196 + (i % 2) * 28, GREEN), (20, RED)): bar(f, x, y, w, '', c, 30); x += w + 2
for x, s, c in ((82, 'wasmInit（準備）', AMBER), (222, '計算', GREEN), (290, 'wasmCopy（写す）', RED)): f.rect(x, 208, 13, 13, c, c, 2); left(f, x + 18, 220, s, 13)
f.line((82, 46), (82, 200), color=AMBER, dash=True).line((140, 46), (140, 200), color=AMBER, dash=True)
f.t(240, 248, '表示される wasmInit は、4人分の合計', 15, bold=True)
f.t(240, 270, '同じ時間に重なるので、総時間からは引けない', 14, RED); note(f, 290)
add('wasm-workers', '4つのWorkerが、それぞれWasmの準備、計算、写しを行う。準備の時間は重なっている。表示されるwasmInitは4人分の合計なので、総時間からそのまま引くことはできない。', f)

f = Fig(286, '変えるのは、一度に一つだけ')
for i, s in enumerate(('メインだけ', '先に分ける', '空いた人へ渡す')): f.t(156 + i * 128, 62, s, 14, MUTE)
for r, (n, c, names) in enumerate((('JS', AMBER, ('main', 'static', 'dynamic')), ('Wasm', GREEN, ('wasm-main', 'wasm-static', 'wasm-dynamic')))):
    y = 74 + r * 92; left(f, 16, y + 30, n, 17, c, True)
    for i, s in enumerate(names): f.box(98 + i * 128, y, 120, 46, s, c, 14, bold=True)
for i in range(3): f.arrow((156 + i * 128, 124), (156 + i * 128, 162), color=BLUE, sw=3)
f.t(240, 242, '縦に比べる：言葉の違い', 15, BLUE, bold=True).t(240, 266, '横に比べる：場所と分け方の違い', 15, bold=True)
add('wasm-compare', 'JSのmain、static、dynamicと、Wasmのwasm-main、wasm-static、wasm-dynamicの表。縦に比べると言葉の違い、横に比べると場所と分け方の違いがわかる。', f)

# ---- 13 WebGPU ----
f = Fig(284, '少人数で順番に、大人数で一度に')
f.t(112, 58, 'CPU', 17, BLUE, bold=True).t(352, 58, 'GPU', 17, GREEN, bold=True)
for i in range(4): f.dot(40 + i * 48, 92, 17, i + 1, BLUE, solid=True, size=15)
for r in range(8):
    for c in range(16): f.rect(250 + c * 13, 72 + r * 13, 11, 11, GREEN, GREEN, 2, sw=0)
f.t(112, 138, '1人が、たくさんの画素を', 14).t(112, 158, '次々に受け持つ', 14)
f.t(352, 200, '1つの係が、画素を1つ受け持つ', 14)
f.box(16, 218, 208, 36, '違う仕事も、途中の変更も得意', BLUE, 13).box(244, 218, 220, 36, '同じ計算を大量にするのが得意', GREEN, 13)
f.t(240, 274, '係の数は説明用。同時に動く数は、GPUによって違う', 12, MUTE)
add('gpu-many', 'CPUは少ない人数で、1人がたくさんの画素を次々に受け持つ。GPUはたくさんの係がいて、1つの係が画素を1つ受け持つ。同じ計算を大量にするのが得意。', f)

f = Fig(308, 'CPUが用意して、GPUに頼む')
f.t(112, 56, 'CPU（ブラウザ）', 15, BLUE, bold=True).t(372, 56, 'GPU', 15, GREEN, bold=True)
f.line((240, 46), (240, 282), color=LINE, dash=True)
for i, s in enumerate(('1 手順を書く（WGSL）', '2 画像の大きさなどを送る', '3 「何組」起動するか頼む')): f.box(16, 68 + i * 48, 196, 36, s, BLUE, 14)
f.box(280, 68, 184, 36, '手順を受け取る', GREEN, 14).box(280, 116, 184, 36, 'メモリーに置く', GREEN, 14).box(280, 164, 184, 52, ['4 全部の係が', '同じ手順を実行'], GREEN, 15, solid=True)
for y in (86, 134, 182): f.arrow((214, y), (276, y), color=BLUE)
f.box(16, 236, 196, 36, '5 結果を受け取る', BLUE, 14).arrow((372, 218), (372, 254), (216, 254), color=GREEN, sw=3)
f.t(240, 298, '教材では、方式 gpu を選ぶだけで、ここまで全部を行う', 13, MUTE)
add('gpu-roles', 'CPUは、WGSLの手順を書き、画像の大きさなどを送り、何組起動するかをGPUに頼む。GPUは全部の係が同じ手順を実行し、CPUが結果を受け取る。', f)

f = Fig(300, '番号から、担当する画素がわかる')
left(f, 16, 56, '画像を8×8画素の組に分ける', 13, MUTE)
for r in range(5):
    for c in range(7): f.rect(20 + c * 24, 66 + r * 24, 24, 24, TINT[AMBER] if (c, r) == (4, 2) else '#fff', AMBER if (c, r) == (4, 2) else LINE, 0, sw=2.5 if (c, r) == (4, 2) else 1)
f.line((140, 114), (256, 62), color=AMBER).line((140, 138), (256, 190), color=AMBER)
for r in range(8):
    for c in range(8): me = (c, r) == (6, 6); f.rect(258 + c * 16, 62 + r * 16, 16, 16, RED if me else TINT[GREEN], RED if me else GREEN, 0, sw=1)
left(f, 394, 84, '組の番号', 13, AMBER, True); left(f, 394, 104, '横20、縦2', 14)
left(f, 394, 142, '組の中の番号', 12, RED, True); left(f, 394, 162, '横6、縦6', 14)
f.box(20, 212, 210, 40, '横：20 × 8 ＋ 6 ＝ 166', BLUE, 15, bold=True).box(250, 212, 210, 40, '縦：2 × 8 ＋ 6 ＝ 22', BLUE, 15, bold=True)
f.t(240, 278, 'この係は、画素（166, 22）を受け持つ。番号は0から数える', 14)
add('gpu-number', '画像を8×8画素の組に分ける。組の番号が横20、縦2で、組の中の番号が横6、縦6なら、横は20×8＋6で166、縦は2×8＋6で22の画素を受け持つ。', f)

f = Fig(318, 'どの係も、同じ手順を実行する')
f.box(110, 46, 260, 36, '自分の番号を見る：（166, 22）', BLUE, 14)
f.arrow((240, 84), (240, 102)).box(110, 106, 260, 36, '画像の中？　横も縦も257より小さい', AMBER, 14)
f.arrow((372, 124), (396, 124), color=RED).box(400, 100, 66, 48, ['外なら', '終わる'], RED, 13, dash=True)
left(f, 250, 160, '中', 13, GREEN, True); f.arrow((240, 144), (240, 166), color=GREEN).box(110, 170, 260, 48, ['計算をくり返し', '抜け出すまでの回数から色を決める'], GREEN, 14)
f.arrow((240, 220), (240, 240)).box(110, 244, 260, 36, '自分の場所だけに、色を書く', BLUE, 14)
f.t(240, 304, '22行 × 257列 ＋ 166 ＝ 5820番。ほかの係と重ならない', 14)
add('gpu-steps', '係は、自分の番号を見て、画像の外なら終わる。中なら、計算をくり返して色を決め、自分の場所だけに書く。画素166, 22なら5820番に書く。', f)

f = Fig(300, '縦と横で、どのくらいはみ出す？')
f.rect(36, 52, 180, 180, '#fff', RED, 0, dash=True).rect(36, 52, 162, 162, TINT[GREEN], GREEN, 0)
f.t(117, 128, '257 × 257', 17, bold=True).t(117, 152, '画素を書く', 14).t(126, 254, '264 × 264', 15, RED, bold=True).t(126, 274, '33組 × 8 ＝ 264', 13, MUTE)
for y, n, v, c in ((58, '起動した係', '69,696', GRAY), (122, '画素を書く係', '66,049', GREEN), (186, '書かずに終わる係', '3,647', RED)):
    f.box(250, y, 214, 52, '', c, dash=c == RED); left(f, 262, y + 31, n, 14); f.t(454, y + 32, v, 18, c, 'end', True)
f.t(357, 266, '余りは、全体の約5%', 15, bold=True).t(357, 286, '左の図の幅は、大げさに描いている', 12, MUTE)
add('gpu-overflow', '33組×8で、縦横264の69,696の係が起動する。画像は257×257なので66,049の係が画素を書き、はみ出した3,647の係は書かずに終わる。', f)

f = Fig(300, '小数の細かさが違うと、色が変わることも')
left(f, 16, 58, '3分の1を、小数で表すと', 13, MUTE)
f.box(16, 68, 448, 38, '', BLUE).box(16, 114, 448, 38, '', GREEN)
left(f, 28, 93, 'JS・Wasm（64ビット）', 14, BLUE, True); f.t(452, 93, '0.3333333333333333', 17, INK, 'end')
left(f, 28, 139, 'WGSL（32ビット）', 14, GREEN, True); left(f, 295, 139, '0.33333334', 17)
f.arrow((60, 236), (420, 236), sw=2); f.line((240, 176), (240, 252), color=RED, dash=True)
f.t(150, 192, '先に抜け出す', 14).t(330, 192, 'まだ抜け出さない', 14)
f.dot(232, 218, 8, color=BLUE, solid=True).dot(249, 218, 8, color=GREEN, solid=True)
f.t(214, 223, 'JS', 13, BLUE, 'end').t(264, 223, 'GPU', 13, GREEN, 'start')
f.t(240, 272, '境目の近くでは、わずかな違いで回数が変わる', 14, bold=True).t(240, 291, '点の位置は説明用', 12, MUTE)
add('gpu-precision', '3分の1は、64ビットの小数では0.3333333333333333、32ビットの小数では0.33333334。境目の近くの点では、わずかな違いで回数が変わり、色が違うことがある。', f)

# ---- 14 GPU とのやりとり ----
f = Fig(310, '四つの時間は、どこを測っている？')
for i, (n, c, rows) in enumerate((('gpuInit', AMBER, 'GPUを探し、手順を準備する'), ('gpuUpload', BLUE, '設定の48バイトを送る'), ('gpuCompute', GREEN, '計算を頼み、全部終わるまで待つ'), ('gpuReadback', RED, '結果をブラウザ側へ取り出す'))):
    y = 48 + i * 48; bar(f, 16, y, 130, n, c, 38, 16); f.box(154, y, 310, 38, rows, c, 15)
    if i < 3: f.arrow((81, y + 38), (81, y + 48))
f.line((16, 244), (464, 244), color=LINE)
f.t(240, 268, 'gpu ms ＝ 四つの時間 ＋ 確認や後片付け', 16, bold=True)
f.t(240, 294, '画面に絵を描く時間は、入っていない', 14, RED)
add('gpu-times', 'gpuInitはGPUを探して手順を準備する時間。gpuUploadは設定の48バイトを送る時間。gpuComputeは計算を頼んで終わるまで待つ時間。gpuReadbackは結果を取り出す時間。gpu msにはそのほかに確認や後片付けが入る。', f)

f = Fig(300, '結果は、GPUのメモリーにある')
f.box(16, 46, 212, 190, '', BLUE).box(252, 46, 212, 190, '', GREEN)
f.t(122, 68, 'ブラウザ側のメモリー', 14, BLUE, bold=True).t(358, 68, 'GPU側のメモリー', 14, GREEN, bold=True)
f.box(32, 82, 180, 34, '設定 48バイト', BLUE, 14).box(268, 82, 180, 34, '設定', GREEN, 14).arrow((214, 99), (264, 99), color=BLUE, sw=3)
f.box(268, 138, 180, 34, '計算した画素', GREEN, 15, solid=True).arrow((358, 118), (358, 134), color=GREEN)
f.box(268, 190, 180, 34, '読戻し用の置き場', AMBER, 14).arrow((358, 174), (358, 187), color=AMBER)
f.box(32, 190, 180, 34, '使える画素', BLUE, 15, solid=True).arrow((266, 207), (216, 207), color=RED, sw=3)
f.t(240, 262, 'JavaScriptから、計算した画素を直接は読めない', 15, bold=True).t(240, 284, '読める置き場に写してから、取り出す', 14, RED)
add('gpu-memory', 'ブラウザ側の設定をGPU側のメモリーに送る。計算した画素はGPU側にでき、読戻し用の置き場に写してから、ブラウザ側に取り出す。JavaScriptから直接は読めない。', f)

f = Fig(262, '頼んだだけでは、まだ終わっていない')
left(f, 14, 84, 'CPU', 15, BLUE, True); left(f, 14, 148, 'GPU', 15, GREEN, True)
bar(f, 62, 62, 60, '頼む', BLUE, 36); f.box(126, 62, 232, 36, '終わるのを待つ', BLUE, 14, dash=True); bar(f, 362, 62, 96, '読戻しへ', RED, 36)
f.arrow((112, 100), (136, 126), color=BLUE, sw=3); bar(f, 138, 126, 210, '計算', GREEN, 36, 16); f.arrow((346, 124), (360, 102), color=GREEN, sw=3)
span(f, 62, 358, 182, 'gpuCompute：頼んでから終わるまで', GREEN)
f.t(240, 228, '頼んだ直後に時計を止めると、計算の時間を測れない', 14, RED, bold=True); note(f, 250)
add('gpu-submit', 'CPUが計算を頼み、GPUが計算する。CPUは終わるのを待ってから読戻しに進む。gpuComputeは、頼んでから終わるまでの時間。', f)

f = Fig(292, '128から512へ。増えるもの、変わらないもの')
f.rect(28, 148, 30, 30, TINT[BLUE], BLUE, 0).rect(84, 58, 120, 120, TINT[BLUE], BLUE, 0)
for i in range(1, 4): f.line((84 + i * 30, 58), (84 + i * 30, 178), color=BLUE, sw=1).line((84, 58 + i * 30), (204, 58 + i * 30), color=BLUE, sw=1)
f.t(43, 198, '128', 15, bold=True).t(144, 198, '512', 15, bold=True).t(116, 222, '画素は 4 × 4 ＝ 16倍', 15, BLUE, bold=True)
for y, n, s, c in ((52, '準備（gpuInit）', 'ほぼ同じ', AMBER), (98, '設定を送る', '同じ 48バイト', GRAY), (144, '画素の計算', '16倍の画素', GREEN), (190, '読戻すデータ', '65,536 → 1,048,576バイト', RED)):
    f.rect(226, y, 238, 40, TINT[c], c); left(f, 236, y + 17, n, 13, c, True); f.t(454, y + 33, s, 14, INK, 'end')
f.t(240, 262, '大きい絵では、準備の割合が小さくなる', 15, bold=True).t(240, 282, '時間が16倍になるとは限らない。測って確かめよう', 13, MUTE)
add('gpu-scale', '128から512にすると画素は16倍。準備の時間はほぼ同じで、送る設定は同じ48バイト。画素の計算は16倍の画素になり、読戻すデータは65,536バイトから1,048,576バイトに増える。', f)

f = Fig(296, 'くり返すなら、GPUに置いたまま')
left(f, 16, 58, '毎回、読戻して送り直す', 14, RED, True)
x = 16
for i in range(3):
    for w, s, c in ((34, '送', BLUE), (54, '計算', GREEN), (50, '読戻', RED)): bar(f, x, 68, w, s, c, 36, 13); x += w + 2
    x += 4
left(f, 16, 142, 'GPUに置いたまま、次の入力にする', 14, GREEN, True)
x = 16
for w, s, c in ((34, '送', BLUE), (54, '計算', GREEN), (54, '計算', GREEN), (54, '計算', GREEN), (50, '読戻', RED)): bar(f, x, 152, w, s, c, 36, 13); x += w + 2
span(f, x, 454, 170, '減った時間', GREEN)
f.box(88, 208, 120, 32, '表 A', GREEN, 14).box(272, 208, 120, 32, '表 B', GREEN, 14).arrow((210, 217), (268, 217), color=GREEN).arrow((270, 232), (212, 232), color=GREEN)
f.t(240, 262, '2枚の表を、読む側と書く側で交代に使う', 14); note(f, 284)
add('gpu-keep', '計算を3回くり返す例。毎回読戻して送り直すより、結果をGPUに置いたまま次の入力にすると、読戻しが最後の1回ですむ。2枚の表を、読む側と書く側で交代に使う。', f)

# ---- 17 実行先 ----
f = Fig(290, '一つの関数を、三つの仕組みで')
f.box(130, 44, 220, 44, '関数 change（ブロック）', BLUE, 16, bold=True)
for i, (n, c, rows) in enumerate((('JavaScript', AMBER, ('どの端末でも', '動きやすい')), ('Wasm', GREEN, ('CPUで計算', 'Workerで手分け')), ('WebGPU', RED, ('GPUで計算', '使えない端末もある')))):
    x = 16 + i * 152; f.arrow((240 + (i - 1) * 60, 90), (x + 72, 116), color=c)
    f.box(x, 120, 144, 36, n, c, 16, solid=True).box(x, 160, 144, 52, rows, c, 13).arrow((x + 72, 214), (240 + (i - 1) * 60, 236), color=c)
f.box(130, 240, 220, 36, '計算後の写真', BLUE, 15)
add('engines', 'ブロックで作った一つの関数changeを、JavaScript、Wasm、WebGPUのどれかに変えて動かす。JavaScriptはどの端末でも動きやすく、WasmはCPU、WebGPUはGPUで計算する。', f)

# ---- 19 1つにまとめる ----
f = Fig(252, '棒を細くすると、円に近づく')
for i, (n, v) in enumerate(((4, '3.18…'), (10, '3.152…'), (100, '3.1419…'))):
    x = 22 + i * 156
    quarter(f, x, 180, 124, n); f.t(x + 62, 204, f'{n}本', 15, BLUE, bold=True).t(x + 62, 228, v, 17, bold=True)
f.t(464, 246, '赤い線が円。数は、棒の面積の合計の4倍', 12, MUTE, 'end')
add('sticks', '円の4分の1を4本、10本、100本の棒に分ける。面積の合計の4倍は、3.18、3.152、3.1419と、円周率に近づく。', f)

f = Fig(290, '256個ずつ、くり返しまとめる')
for i, (n, w, c) in enumerate((('1,000,000個', 440, BLUE), ('3,907個', 300, GREEN), ('16個', 170, AMBER), ('1個', 70, RED))):
    y = 48 + i * 58
    f.box(240 - w / 2, y, w, 32, n, c, 16, bold=True)
    if i < 3: f.arrow((240, y + 34), (240, y + 55), color=MUTE, sw=3); left(f, 254, y + 50, '256個ずつまとめる', 13, MUTE)
f.t(464, 282, '幅は説明用', 12, MUTE, 'end'); left(f, 16, 282, 'どの256個も、ほかを待たずにまとめられる', 13)
add('rounds', '1,000,000個の答えを256個ずつまとめると3,907個、それをまた256個ずつまとめると16個、最後は1個になる。', f)

f = Fig(250, '答えを、全部は残さない')
left(f, 16, 58, '全部の答えを残すと', 15, RED, True)
for r in range(3):
    for c in range(22): f.rect(20 + c * 14, 70 + r * 14, 12, 12, TINT[RED], RED, 0, sw=1)
f.t(404, 86, '8,000,000', 17, RED, bold=True).t(404, 106, 'バイト', 14)
left(f, 16, 148, 'まとめながら捨てると', 15, GREEN, True)
for c in range(6): f.rect(20 + c * 14, 168, 12, 12, '#fff', GRAY, 0, dash=True, sw=1)
f.arrow((110, 174), (150, 174)).box(156, 158, 84, 32, 'まとめ役', GREEN, 14).arrow((242, 174), (280, 174)).box(286, 158, 42, 32, '1つ', GREEN, 15, solid=True)
f.t(404, 172, '8', 17, GREEN, bold=True).t(404, 192, 'バイト', 14)
f.t(240, 228, '1つの数は8バイト。受け取るのは、最後の1つだけ', 14)
add('keep-one', '百万個の答えを全部残すと8,000,000バイト。まとめながら捨てると、受け取る答えは8バイトの数1つだけ。', f)

f = Fig(290, '引き算は、区切ると答えが変わる')
left(f, 16, 58, '順番に引く', 15, GREEN, True)
for i, (v, m) in enumerate(((100, '−1'), (99, '−2'), (97, '−3'), (94, '−4'), (90, ''))):
    x = 16 + i * 92; f.box(x, 70, 52, 34, v, GREEN, 16, solid=i == 4)
    if m: f.arrow((x + 55, 87), (x + 89, 87), color=GREEN).t(x + 71, 78, m, 13, GREEN, bold=True)
left(f, 16, 140, '先にまとめてから引く', 15, RED, True)
f.box(16, 154, 190, 36, '1 − 2 − 3 − 4', RED, 16).arrow((208, 172), (256, 172), color=RED).box(260, 154, 62, 36, '−8', RED, 17)
f.box(16, 206, 190, 36, '100 − (−8)', RED, 16).arrow((291, 192), (291, 224), (210, 224), color=RED); f.arrow((111, 244), (111, 262), (256, 262), color=RED).box(260, 246, 62, 34, '108', RED, 17, solid=True)
f.t(400, 172, '100−1＋2＋3＋4', 15, RED, bold=True).t(400, 194, 'と同じ計算。', 14).t(400, 226, '2、3、4が、足す数に', 14).t(400, 246, 'なってしまった', 14)
add('subtract-why', '100から1、2、3、4を順番に引くと90。先に1−2−3−4をまとめて−8にし、100から−8を引くと108になる。', f)

f = Fig(282, 'まとめる計算に、使える？')
for x, w, s in ((16, 112, '計算'), (136, 92, '使える？'), (236, 228, 'どうする')): f.t(x + w / 2, 58, s, 13, MUTE)
for i, (n, ok, how) in enumerate((('足し算', True, 'そのまま'), ('掛け算', True, 'そのまま'), ('大きいほう', True, 'そのまま'), ('引き算', False, 'マイナスにして、足す'), ('平均', False, '合計してから、個数で割る'))):
    y, c = 68 + i * 41, GREEN if ok else RED
    f.box(16, y, 112, 34, n, c, 15, bold=True).box(136, y, 92, 34, '○' if ok else '×', c, 18, bold=True).box(236, y, 228, 34, how, c, 14)
add('safe-ways', '足し算、掛け算、大きいほうを選ぶ計算は、そのまま使える。引き算はマイナスにして足し、平均は合計してから個数で割る。', f)

# ---- 20 落ち着くまで ----
f = Fig(262, '2枚の板を、かわりばんこに使う')
for i, (a, b) in enumerate((('読む', '書く'), ('書く', '読む'))):
    y = 50 + i * 92
    left(f, 16, y + 40, f'{i + 1}回目', 16, INK, True)
    for x, n, r in ((92, '板A', a), (322, '板B', b)): f.box(x, y, 130, 66, [n, r], BLUE if r == '読む' else GREEN, 17, bold=True)
    f.arrow(*(((226, y + 33), (318, y + 33)) if i == 0 else ((318, y + 33), (226, y + 33))), color=GREEN, sw=3).t(272, y + 22, '平均', 14, GREEN, bold=True)
f.t(240, 244, '読む板は変わらないから、計算する順番は関係ない', 15, bold=True)
add('two-boards', '1回目は板Aを読んで板Bに書き、2回目は板Bを読んで板Aに書く。読む板は変わらないので、どの順番で計算しても同じ答えになる。', f)

f = Fig(270, '1つでも大きく変わったら、続ける')
left(f, 16, 56, '許す違いが 1 のとき', 14, MUTE)
for i, (vs, s, c) in enumerate(((('0.3', '0.9', '1.4', '0.2'), 'まだ続ける', RED), (('0.2', '0.7', '0.9', '0.1'), '終える', GREEN))):
    y = 76 + i * 88; left(f, 16, y + 24, '前の回', 14); left(f, 16, y + 42, 'との違い', 14)
    f.cells(88, y + 6, vs, 50, 40, color={2: RED} if i == 0 else {k: GREEN for k in range(4)}).arrow((292, y + 26), (322, y + 26), color=c, sw=3).box(326, y + 4, 138, 44, s, c, 17, solid=True)
f.t(240, 254, '調べるのは、真ん中だけでなく、全部のマス', 15, bold=True)
add('settle-judge', '許す違いが1のとき、違いが1.4のマスが1つあれば、まだ続ける。全部のマスの違いが1以下なら終える。', f)

f = Fig(300, 'ゆっくりでも、大きく変わる')
HEAT = (0, .1, 2.3, 6.1, 9.8, 13, 15.6, 17.7, 19.4, 20.7, 21.7, 22.5, 23.1, 23.7, 24, 24.4, 24.6, 24.8, 25, 25.1, 25.2, 25.3, 25.3, 25.4, 25.4, 25.4, 25.4)
px, py = (lambda n: 62 + n * .074), (lambda t: 236 - t * 6.4)
for t in (0, 10, 20): f.line((62, py(t)), (456, py(t)), color=LINE, sw=1).t(54, py(t) + 5, f'{t}度', 13, MUTE, 'end')
for n in (0, 1000, 2000, 3000, 4000, 5000): f.t(px(n), 256, n, 12, MUTE)
f.line(*((px(i * 200), py(t)) for i, t in enumerate(HEAT)), color=BLUE, sw=3)
for n, t, s, c, dx, dy in ((25, 0, '25回：0度', RED, 96, -6), (1000, 13, '1000回：13.0度', AMBER, 12, 8), (3278, 24.7, '3278回：24.7度', GREEN, -30, 28), (5218, 25.4, '5218回：25.4度', GREEN, 8, -14)):
    f.dot(px(n), py(t), 5, '', c, solid=True).t(px(n) + dx, py(t) + dy, s, 14, c, 'end' if n > 5000 else 'start', True)
f.t(260, 284, '進めた回数と、真ん中の温度', 14)
add('slow-change', '進めた回数と真ん中の温度のグラフ。25回では0度、1000回で13.0度、3278回で24.7度、5218回で25.4度。上がり方は、だんだんゆっくりになる。', f)

f = Fig(250, '進めた回数を、最大の回数と比べる')
for x, s in ((90, '進めた回数'), (222, '最大の回数')): f.t(x, 58, s, 14, MUTE)
for i, (n, m, sign, s, c) in enumerate(((1000, 1000, '＝', ['止められただけ', 'かもしれない'], RED), (3278, 20000, '＜', ['落ち着いて', '終わった'], GREEN))):
    y = 70 + i * 74
    f.box(36, y, 108, 54, n, c, 19, bold=True).t(156, y + 34, sign, 20, c, bold=True).box(168, y, 108, 54, m, GRAY, 19, bold=True).arrow((280, y + 27), (306, y + 27), color=c, sw=3).box(310, y, 154, 54, s, c, 15)
f.t(240, 236, '同じだったら、最大の回数を増やして、もう一度', 15, bold=True)
add('steps-limit', '進めた回数が1000で最大も1000なら、止められただけかもしれない。3278で最大が20000なら、落ち着いて終わった。同じだったら、最大の回数を増やしてもう一度計算する。', f)

f = Fig(270, '点滅する形は、2回前と比べる')
for i, on in enumerate((((1, 0), (1, 1), (1, 2)), ((0, 1), (1, 1), (2, 1)), ((1, 0), (1, 1), (1, 2)))):
    x = 30 + i * 162
    for r in range(3):
        for c in range(3): f.rect(x + c * 32, 72 + r * 32, 32, 32, AMBER if (c, r) in on else '#fff', LINE, 0)
    f.t(x + 48, 60, ('2回前', '前の回', '今の回')[i], 15, bold=True)
f.arrow((402, 176), (402, 196), (248, 196), (248, 176), color=RED, sw=2.5).t(325, 190, '違う', 15, RED, bold=True)
f.arrow((420, 176), (420, 222), (78, 222), (78, 176), color=GREEN, sw=2.5).t(160, 214, '同じ', 15, GREEN, bold=True)
f.t(240, 252, '2回前と同じなら、あとは同じくり返し', 15, bold=True)
add('two-ago', '縦に3つ並んだマスが、次の回は横に3つ、その次はまた縦に3つになる。今の回は前の回とは違うが、2回前とは同じ。', f)
