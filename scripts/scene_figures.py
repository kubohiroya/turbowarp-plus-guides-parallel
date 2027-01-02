"""「動機」の疑問の図と、「補足」の答えの図。全19単元に1枚ずつ。scripts/build.py が書き出す。

疑問の図は答えを描かない。時間の長さは、記録と書いたもの以外は説明用で、実測値ではない。
"""
from figure_kit import *

QUESTION, ANSWER = {}, {}   # 単元番号: (図の見出し, 代替テキスト, SVG)
def ask(n, alt, f): QUESTION[f'{n:02}'] = (f.title, alt, f.svg())
def tell(n, alt, f): ANSWER[f'{n:02}'] = (f.title, alt, f.svg())
def bar(f, x, y, w, text='', c=BLUE, h=32, size=14): return f.box(x, y, w, h, text, c, size, solid=True)
def span(f, x1, x2, y, text, c=INK):
    f.line((x1, y - 5), (x1, y + 5), color=c).line((x2, y - 5), (x2, y + 5), color=c).line((x1, y), (x2, y), color=c)
    return f.t((x1 + x2) / 2, y + 19, text, 14, c)
def note(f, y, text='時間 →　（長さは説明用）'): return f.t(464, y, text, 12, MUTE, 'end')
def left(f, x, y, text, size=14, c=INK, bold=False): return f.t(x, y, text, size, c, 'start', bold)
def clock(f, x, y, r, turn, c=GREEN):
    """turn は12時からの回転（0〜1）。"""
    f.dot(x, y, r, color=c)
    return f.line((x, y), (x + r * .7 * sin(turn * 6.2832), y - r * .7 * cos(turn * 6.2832)), color=INK, sw=3)

# 01
f = Fig(232, '同じように進むと、CPUも2個？')
for y, n, c in ((74, 'A', BLUE), (122, 'B', GREEN)):
    f.line((30, y), (270, y), color=LINE)
    for i in range(5): f.dot(40 + i * 55, y, 15, n if i == 4 else '', c, solid=i == 4, dash=i < 4)
f.t(150, 168, '画面：AもBも、一歩ずつ右へ', 14)
f.arrow((296, 98), (336, 74)).arrow((296, 98), (336, 128))
f.box(340, 52, 120, 40, 'CPU 1個？', GRAY, 15, dash=True).box(340, 110, 120, 40, 'CPU 2個？', GRAY, 15, dash=True)
f.t(240, 212, '動きを見るだけで、どちらかわかる？', 15, RED, bold=True)
ask(1, '画面では、AとBが一歩ずつ右へ進む。動かしているCPUは1個か2個か、という疑問。', f)

f = Fig(262, '2つの仕組みが、同じ動きになる')
f.box(16, 54, 176, 54, ['CPU 1個', 'AとBを交代で計算'], BLUE, 15).box(16, 144, 176, 54, ['CPU 2個', 'AとBを同時に計算'], GREEN, 15)
f.box(324, 92, 140, 66, ['画面', 'AもBも進む'], AMBER, 16)
f.arrow((196, 81), (320, 114), color=BLUE, sw=3).arrow((196, 171), (320, 136), color=GREEN, sw=3)
f.t(240, 226, '画面からは、どちらの仕組みかを決められない', 15, RED, bold=True)
f.t(240, 248, 'CPUの数は、別の方法で調べる', 13, MUTE)
tell(1, 'CPU1個で交代する仕組みと、CPU2個で同時に計算する仕組みの、どちらからも同じ画面の動きになる。だから画面だけではCPUの数を決められない。', f)

# 02
f = Fig(232, '時計の数字が、急に飛んだ')
left(f, 16, 82, '本当の時間', 13, MUTE); left(f, 16, 146, '画面の時計', 13, MUTE)
for i in range(5):
    x = 128 + i * 76; stuck = i in (1, 2, 3)
    clock(f, x, 74, 22, .1 + i * .15, GRAY); clock(f, x, 138, 22, .1 if stuck or i == 0 else .1 + i * .15, RED if stuck else GREEN)
    f.t(x, 182, '1.0' if i < 4 else '1.8', 15, RED if stuck else GREEN, bold=True)
f.t(280, 212, '1.0のまま止まり、次は1.8。この間に何があった？', 14, RED, bold=True)
ask(2, '本当の時間は少しずつ進むのに、画面の時計は1.0のまま止まり、次に急に1.8になる。', f)

f = Fig(268, 'ms と frame は、別の長さ')
left(f, 14, 104, '画面', 14); left(f, 14, 148, '計算', 14)
for x in (72, 104, 136, 380, 412): bar(f, x, 82, 24, '', GREEN)
bar(f, 168, 126, 204, '全画素を計算'); span(f, 168, 372, 176, '総時間 ms', BLUE)
span(f, 148, 392, 58, '', RED); f.t(270, 50, '最大間隔 frame', 14, RED)
f.rect(72, 214, 14, 14, GREEN, GREEN, 2); left(f, 92, 226, '描画', 13)
f.t(240, 252, 'msは計算の長さ。frameは、描画が空いた中で最も長い所', 14); note(f, 226)
tell(2, '画面の描画が並ぶ途中に、長い計算が入る。計算の始まりから終わりまでが総時間ms。描画と描画の間が最も長く空いた所が最大間隔frame。', f)

# 03
f = Fig(236, '1行ごとに画面へ戻ると、どうなる？')
for i in range(4):
    x = 20 + i * 112; f.box(x, 56, 62, 36, f'{i+1}行目', BLUE, 15)
    f.arrow((x + 31, 94), (x + 31, 122), color=GREEN)
    if i < 3: f.arrow((x + 56, 122), (x + 120, 94), color=MUTE)
f.box(20, 126, 420, 32, '画面：時計を描き直す', GREEN, 15)
f.box(40, 180, 180, 40, '時計は、滑らか？', GRAY, 15, dash=True).box(260, 180, 180, 40, '全体も、早く終わる？', GRAY, 15, dash=True)
ask(3, '1行計算するたびに画面に戻り、時計を描き直す。時計は滑らかになるか、全体も早く終わるか、という疑問。', f)

f = Fig(292, '間隔は少し短く、総時間は長く')
for y, n, rows, k in ((70, '総時間（ms）', ((8.1, '80行ずつ'), (339.8, '1行ずつ')), 260 / 339.8), (176, '最長の間隔（ms）', ((8.1, '80行ずつ'), (7.1, '1行ずつ')), 200 / 8.1)):
    left(f, 16, y - 10, n, 14, INK, True)
    for i, (v, s) in enumerate(rows):
        c = (BLUE, GREEN)[i]; left(f, 24, y + 20 + i * 36, s); f.rect(104, y + i * 36, max(v * k, 3), 28, c, c, 2)
        left(f, 112 + v * k, y + 20 + i * 36, v, 15, c, True)
f.t(240, 268, '120×80画素・JSの記録。初回を除く3回の中央値', 12, MUTE)
f.t(240, 284, '総時間と最長の間隔は、図の目盛りが違う', 12, MUTE)
tell(3, '120×80画素の記録。総時間は80行ずつが8.1ミリ秒、1行ずつが339.8ミリ秒。最長の間隔は80行ずつが8.1ミリ秒、1行ずつが7.1ミリ秒。', f)

# 04
f = Fig(232, '計算を、別の人に頼めたら？')
f.box(16, 48, 190, 118, '', GRAY); f.t(111, 72, 'メインスレッド', 14, bold=True)
f.box(32, 84, 74, 64, ['画面'], GREEN, 16).box(116, 84, 74, 64, ['計算'], BLUE, 16)
f.arrow((212, 107), (256, 107), color=AMBER, sw=3).t(234, 94, '頼む', 13, AMBER)
f.box(262, 48, 96, 118, '', GRAY); f.t(310, 72, 'メイン', 14, bold=True); f.box(273, 84, 74, 64, '画面', GREEN, 16)
f.box(368, 48, 96, 118, '', GRAY); f.t(416, 72, 'Worker', 14, bold=True); f.box(379, 84, 74, 64, '計算', BLUE, 16)
f.t(111, 188, '画面と計算を、両方受け持つ', 13, MUTE).t(363, 188, '計算だけを、別の係に頼む', 13, MUTE)
f.t(240, 218, '待っている間、画面の係は何ができる？', 15, RED, bold=True)
ask(4, '左は、メインスレッドが画面と計算を両方受け持つ。右は、計算だけをWorkerに頼み、メインスレッドは画面だけを受け持つ。', f)

f = Fig(290, '画面は動く。でも、早く終わるとは限らない')
left(f, 16, 66, 'main：ひとりで計算', 14, INK, True); bar(f, 72, 76, 22, '', GREEN); bar(f, 96, 76, 220, '計算'); bar(f, 318, 76, 22, '', GREEN)
left(f, 16, 98, '画面')
left(f, 350, 98, '画面が止まる', 13, RED)
left(f, 16, 144, 'dynamic：Worker 1個に頼む', 14, INK, True); left(f, 16, 176, '画面'); left(f, 16, 214, 'Worker', 13)
for i in range(13): bar(f, 72 + i * 26, 154, 22, '', GREEN)
for x, w, s, c in ((72, 56, '起動', AMBER), (130, 34, '送る', GRAY), (166, 220, '計算', BLUE), (388, 46, '返す', GRAY)): bar(f, x, 192, w, s, c, 32, 13)
f.line((316, 110), (316, 232), color=MUTE, dash=True); span(f, 316, 434, 240, '増えた時間', RED)
f.rect(16, 262, 14, 14, GREEN, GREEN, 2); left(f, 36, 274, '描画', 13); note(f, 280)
tell(4, 'mainでは、計算の間は画面が止まる。Worker1個に頼むと、描画は続けられる。一方、起動、送る、返すの時間が加わり、終わりは遅くなることもある。', f)

# 05
f = Fig(232, 'この返事は、どちらの分？')
f.box(16, 56, 130, 38, '依頼 A', BLUE, 16).box(16, 126, 130, 38, '頼み直した B', GREEN, 16)
f.box(196, 76, 88, 68, 'Worker', GRAY, 16).arrow((148, 75), (192, 96), color=BLUE).arrow((148, 145), (192, 124), color=GREEN)
f.arrow((286, 110), (336, 110), color=RED, sw=3).box(340, 82, 124, 56, ['返事', 'Aの？ Bの？'], RED, 16, dash=True)
f.t(240, 192, '送った順に返ってくるとは限らない', 14).t(240, 216, '間違えずに受け取るには、何があればいい？', 15, RED, bold=True)
ask(5, '依頼Aと、頼み直した依頼BをWorkerに送る。返ってきた返事がどちらの分か、わからない。', f)

f = Fig(290, '取り消しは、間に合わないこともある')
for y, n, w, end, c in ((62, '間に合った', 130, '番号1：取消', RED), (152, '先に終わっていた', 80, '番号1：done', GREEN)):
    left(f, 16, y, n, 14, c, True); bar(f, 16, y + 12, w, '依頼 1'); f.line((146, y + 4), (146, y + 54), color=RED, dash=True, sw=3)
    f.t(146, y + 68, '取り消す', 13, RED); bar(f, 168, y + 12, 130, '依頼 2', GREEN); f.box(318, y + 8, 146, 40, end, c, 15, dash=c == RED)
f.t(240, 250, 'どちらでも、使うのは番号2の結果', 15, bold=True).t(240, 274, '番号を照合すれば、古い返事を使わずにすむ', 14, MUTE)
tell(5, '取り消しが間に合えば番号1の状態は取消。取り消す前に終わっていれば番号1の状態はdone。どちらでも番号2の結果を使う。', f)

# 06
f = Fig(226, '81行を4人で。あまりは誰の分？')
for i in range(4): f.box(16 + i * 100, 64, 94, 62, [f'{i+1}人目', '20行'], (BLUE, GREEN, AMBER, GRAY)[i], 17)
f.box(418, 64, 46, 62, ['1行', '？'], RED, 16, dash=True)
f.t(240, 160, '81 ÷ 4 = 20 あまり 1', 18, bold=True).t(240, 196, '最後の1行を、忘れずに割り当てるには？', 15, RED, bold=True)
ask(6, '81行を4人で20行ずつ分けると1行あまる。その1行を誰が受け持つか、という疑問。', f)

f = Fig(290, '最後の境界を、81にする')
def parts(y, edges, last):
    for i in range(4):
        a, b = edges[i], edges[i + 1]; f.box(24 + a * 5.3, y, (b - a) * 5.3, 42, f'{b-a}行', (BLUE, GREEN, AMBER, GRAY)[i], 16)
    for e in edges: f.t(24 + e * 5.3 - (5 if e == last and last == 80 else 0), y + 60, e, 14, bold=True)
left(f, 16, 56, '○ 境界が 0、20、40、60、81', 14, GREEN, True); parts(66, [0, 20, 40, 60, 81], 81)
f.t(240, 148, '最後の人は60から80まで、21行', 13, MUTE)
left(f, 16, 182, '× 20行ずつ、4回だけ', 14, RED, True); parts(192, [0, 20, 40, 60, 80], 80)
f.rect(448, 188, 6, 50, RED, RED, 0); f.t(464, 276, '80番の行が抜ける', 14, RED, 'end', True)
tell(6, '境界を0、20、40、60、81にすると、20行、20行、20行、21行で全部を分けられる。20行ずつ4回だけだと、80番の行が抜ける。', f)

# 07
f = Fig(240, '行数は同じ。終わる時刻は違う')
for i, w in enumerate((70, 250, 262, 84)):
    y = 48 + i * 36; left(f, 16, y + 20, f'担当{i+1}'); f.box(66, y, 66, 28, '80行', GRAY, 14); bar(f, 146, y, w, '', BLUE, 28)
    f.line((146 + w, y - 3), (146 + w, y + 31), color=RED, sw=3)
f.t(240, 212, '同じ大きさに分けたのに、なぜ？', 15, RED, bold=True); note(f, 232)
ask(7, '4人の担当は、どれも80行。計算が終わる時刻は、担当2と3が遅く、担当1と4は早い。', f)

f = Fig(280, '終わりの時刻だけでは、比べられない')
for i, (s, w) in enumerate(((0, 70), (14, 250), (28, 250), (60, 70))):
    y = 52 + i * 40; left(f, 16, y + 20, f'担当{i+1}')
    if s: f.rect(76, y, s, 30, '#fff', LINE, 0, dash=True)
    bar(f, 76 + s, y, w, '計算', (GREEN, BLUE, BLUE, GREEN)[i], 30); f.line((76 + s + w, y - 3), (76 + s + w, y + 33), color=RED, sw=3)
f.rect(338, 176, 14, 14, '#fff', LINE, 0, dash=True); left(f, 358, 188, '始まるまで', 13)
f.t(240, 234, '担当1と4は、計算の長さは同じ。始まりが違う', 14, bold=True)
f.t(240, 256, '帯の長さ（計算の区間）を比べよう', 14, GREEN); note(f, 274)
tell(7, '4人の担当の時間の帯。担当1と4は計算の長さが同じでも、担当4は始まりが遅いので、終わりも遅い。終わりの時刻ではなく計算の区間を比べる。', f)

# 08
f = Fig(232, '早く終わった人が、手伝えたら？')
for i, w in enumerate((90, 330)):
    y = 60 + i * 64; left(f, 16, y + 24, f'Worker {i+1}'); bar(f, 92, y, w, '', (BLUE, GREEN)[i], 38)
f.box(190, 60, 232, 38, 'することがない', GRAY, 15, dash=True)
for x in (172, 252, 332): f.line((x, 124), (x, 162), color='#fff')
f.arrow((380, 122), (330, 102), color=RED, sw=3); left(f, 388, 116, '渡す？', 14, RED, True)
f.t(240, 196, 'まだ始めていない分を、受け取れないかな', 15, RED, bold=True); note(f, 220)
ask(8, 'Worker 1は早く終わって、することがない。Worker 2はまだ計算が残っている。残りを渡せるか、という疑問。', f)

f = Fig(286, '800行の分け方で、件数が変わる')
left(f, 16, 54, '1件の行数', 13, MUTE); left(f, 104, 54, '受け渡しの件数', 13, MUTE)
for i, b in enumerate((1, 5, 10, 50, 100)):
    y = 64 + i * 34; n = 800 // b; f.t(84, y + 19, f'{b}行', 15, anchor='end', bold=True)
    f.rect(104, y, max(n * .31, 2), 26, BLUE, BLUE, 1); left(f, 112 + n * .31, y + 19, f'{n}件', 15)
f.arrow((452, 220), (452, 74), color=GREEN)
f.t(440, 158, '偏りにくい', 13, GREEN, 'end')
f.t(240, 256, '細かいほど偏りにくいが、受け渡しは増える', 14, bold=True).t(240, 276, 'いちばん速い幅は、測って探す', 13, MUTE)
tell(8, '800行を1行ずつなら800件、5行ずつなら160件、10行ずつなら80件、50行ずつなら16件、100行ずつなら8件。細かいほど偏りにくいが、受け渡しは増える。', f)

# 09
f = Fig(222, '計算した絵は、どうやって届く？')
f.box(16, 56, 130, 90, '', BLUE).t(81, 78, 'Worker', 14, bold=True).box(34, 90, 94, 40, '絵のデータ', BLUE, 15, solid=True)
f.box(334, 56, 130, 90, '', GREEN).t(399, 78, 'メイン', 14, bold=True).box(352, 90, 94, 40, '画面', GREEN, 16, dash=True)
f.arrow((150, 110), (330, 110), color=AMBER, sw=4).dot(240, 84, 18, '？', AMBER)
f.t(240, 180, '同じ絵を、もう1つ作る？　そのまま渡す？', 14).t(240, 206, '送った後、手元には残る？', 15, RED, bold=True)
ask(9, 'Workerが計算した絵のデータを、メインの画面へ届ける。もう1つ作るのか、そのまま渡すのか、という疑問。', f)

f = Fig(284, '渡し方を変えても、データ量は同じ')
for x, s, n, b in ((40, 60, '320 × 320', '409,600'), (270, 120, '640 × 640', '1,638,400')):
    f.rect(x + 75 - s / 2, 176 - s, s, s, TINT[BLUE], BLUE, 0)
    if s == 120: f.line((x + 75, 56), (x + 75, 176), color=BLUE, dash=True).line((x + 15, 116), (x + 135, 116), color=BLUE, dash=True)
    f.t(x + 75, 198, n + '画素', 15, bold=True).t(x + 75, 220, '× 4バイト', 13, MUTE).t(x + 75, 242, b + 'バイト', 15, BLUE, bold=True)
f.arrow((178, 130), (276, 130), color=AMBER).t(227, 118, '4倍', 16, AMBER, bold=True)
f.t(240, 270, 'copy でも transfer でも、bytes はこの大きさ', 14)
tell(9, '320×320画素は409,600バイト。640×640画素は4倍の1,638,400バイト。copyでもtransferでもデータ量は同じ。', f)

# 10
f = Fig(226, '4番が、先に届いた')
for i, (n, v) in enumerate(((4, 21), (2, 20), (3, 20), (1, 20))):
    f.t(66 + i * 84, 62, ('最初', '2つ目', '3つ目', '最後')[i], 13, MUTE).box(30 + i * 84, 70, 72, 60, [f'{n}番', f'{v}行'], (GRAY, GREEN, AMBER, BLUE)[i], 16)
f.arrow((362, 100), (388, 100)).box(392, 74, 72, 52, ['合計', '？'], RED, 16, dash=True)
f.t(240, 168, '届く順番は、番号の順とは限らない', 14).t(240, 200, 'この順番のまま足しても、合っている？', 15, RED, bold=True)
ask(10, '4番21行、2番20行、3番20行、1番20行の順に届いた。この順番で足して合計が出せるか、という疑問。', f)

f = Fig(284, '合計が81でも、正しいとは限らない')
for y, ids, ok in ((60, (4, 2, 3, 1), True), (168, (4, 2, 3, 2), False)):
    c = GREEN if ok else RED; left(f, 16, y, '○ 1〜4番が、一度ずつ' if ok else '× 2番が重複、1番が欠落', 15, c, True)
    for i, n in enumerate(ids):
        bad = not ok and n == 2; f.box(16 + i * 82, y + 12, 62, 52, [f'{n}番', 21 if n == 4 else 20], RED if bad else BLUE, 15)
        f.t(88 + i * 82, y + 44, '+' if i < 3 else '=', 18)
    f.box(354, y + 12, 110, 52, '81行', c, 20, bold=True)
f.t(240, 266, '合計と番号の、両方を確かめる', 15, bold=True)
tell(10, '4、2、3、1番を足すと81行。1番の代わりに2番を2回足しても81行になる。合計だけでなく、番号が一度ずつ現れたかも確かめる。', f)

# 11
f = Fig(226, '同じ計算を、別の言葉で')
f.box(160, 46, 160, 36, '同じ計算の手順', GRAY, 15).arrow((200, 84), (124, 108)).arrow((280, 84), (356, 108))
f.box(40, 110, 160, 44, 'JavaScript', AMBER, 17, bold=True).box(280, 110, 160, 44, 'Wasm', GREEN, 17, bold=True)
f.t(240, 138, 'と', 15).box(56, 174, 168, 38, '答えは、同じ？', GRAY, 15, dash=True).box(256, 174, 168, 38, '速さは、同じ？', GRAY, 15, dash=True)
ask(11, '同じ計算の手順を、JavaScriptとWasmの2つで書く。答えは同じか、速さは同じか、という疑問。', f)

f = Fig(286, '初回を分けて、後の3回の真ん中を使う')
for i, (w, n) in enumerate(((220, '初回'), (150, '2回目'), (110, '3回目'), (134, '4回目'))):
    y = 50 + i * 36; c = GRAY if i == 0 else GREEN; left(f, 16, y + 20, n, 14, INK, i == 3); bar(f, 72, y, w, '', c, 28)
left(f, 302, 70, '別に書いておく', 13, MUTE)
f.line((238, 86), (252, 86), (252, 186), (238, 186), color=GREEN).arrow((252, 136), (292, 136), color=GREEN)
f.box(296, 112, 168, 48, ['中央値：4回目', '（2番目に短い）'], GREEN, 14)
f.t(240, 222, '比べる前に、画素一致が yes か確かめる', 14, bold=True)
f.t(240, 246, 'Workerを作り直すなら、どの回にも準備の時間が入る', 13, RED); note(f, 274)
tell(11, '初回の値は別に書き、2回目から4回目までの3つの時間のうち、真ん中の長さのものを中央値として使う。比べる前に画素一致を確かめる。', f)

# 12
f = Fig(240, '人数を増やせば、その分だけ速い？')
for i, p in enumerate((1, 2, 4, 8)):
    y = 48 + i * 36; left(f, 16, y + 20, f'{p}人', 15, INK, True); w = 320 / p
    f.rect(70, y, w, 28, TINT[BLUE], BLUE, 3, dash=i > 0); left(f, 80 + w, y + 20, '基準の時間' if p == 1 else f'1/{p} になる？', 14, MUTE)
f.t(240, 216, '全員で分けられない仕事があったら？', 15, RED, bold=True)
ask(12, '1人の時間を基準に、2人なら2分の1、4人なら4分の1、8人なら8分の1の時間になるか、という疑問。', f)

f = Fig(300, '半分が分けられないと、上限は2倍')
base, k = 234, 75
f.line((60, base), (464, base), color=INK).line((60, base - 2 * k), (464, base - 2 * k), color=RED, dash=True)
left(f, 64, base - 2 * k - 8, '上限 2倍', 14, RED, True)
for i, p in enumerate((1, 2, 4, 8, 16)):
    s = 1 / (.5 + .5 / p); x = 76 + i * 78; bar(f, x, base - s * k, 50, '', GRAY if p == 1 else BLUE, s * k); f.t(x + 25, base - s * k + 22, f'{s:.2f}'.rstrip('0').rstrip('.') + '倍', 13, '#fff', bold=True).t(x + 25, base + 20, f'{p}人', 15)
f.t(240, 280, '計算上の理想の値。実際は、通信や端末の影響も受ける', 13, MUTE)
tell(12, '仕事の半分が分けられないときの理想の高速化率。1人は1倍、2人は1.33倍、4人は1.6倍、8人は1.78倍、16人は1.88倍。人数を増やしても2倍は超えない。', f)

# 13
f = Fig(216, '257列を8列ずつ。1列あまる')
for i in range(3):
    for j in range(8): f.rect(16 + i * 130 + (22 if i == 2 else 0) + j * 14, 60, 14, 40, TINT[BLUE], BLUE, 0, sw=1)
    f.t(72 + i * 130 + (22 if i == 2 else 0), 122, ('1組目', '2組目', '32組目')[i], 14)
f.t(276, 86, '…', 20).rect(436, 60, 14, 40, TINT[RED], RED, 0, sw=2).t(443, 122, '1列', 14, RED, bold=True)
f.t(240, 160, '257 ÷ 8 = 32 あまり 1', 18, bold=True).t(240, 194, 'あまった1列は、どうやって計算する？', 15, RED, bold=True)
ask(13, '257列を8列ずつの組に分けると、32組で1列あまる。その1列をどう計算するか、という疑問。', f)

f = Fig(290, '33組目は、1列だけ書く')
for y, n, size in ((62, 'SIZE 257：33組', 257), (172, 'SIZE 256：32組', 256)):
    left(f, 16, y, n, 15, INK, True)
    for g in range(2 if size == 257 else 1):
        for j in range(8):
            col = 248 + g * 8 + j; inside = col < size
            f.rect(56 + (g * 8 + j) * 24, y + 30, 24, 36, TINT[(BLUE, GREEN)[g]] if inside else '#fff', (BLUE, GREEN)[g] if inside else RED, 0, dash=not inside)
    f.t(34, y + 54, '…', 18).t(152, y + 22, '32組目', 13, BLUE)
    if size == 257: f.t(344, y + 22, '33組目', 13, GREEN).t(152, y + 84, '248〜255', 13, MUTE).t(260, y + 84, '256', 13, GREEN, bold=True).t(356, y + 84, '257〜263は書かない', 13, RED)
    else: f.t(152, y + 84, '248〜255', 13, MUTE); left(f, 262, y + 54, 'ちょうど割り切れる', 14, GREEN)
f.t(240, 280, '256で割り切れても、色の差は残ることがある', 13, MUTE)
tell(13, 'SIZEが257なら33組。33組目は256列目だけを書き、257から263列目は書かない。SIZEが256なら32組でちょうど割り切れる。', f)

# 14
f = Fig(222, '計算が短ければ、画面にも早く届く？')
f.box(14, 72, 76, 50, 'CPU', GRAY, 17).box(190, 72, 100, 50, ['GPU', '計算は短い'], GREEN, 15).box(390, 72, 76, 50, '画面', AMBER, 17)
f.arrow((94, 97), (186, 97), color=RED, sw=3).arrow((294, 97), (386, 97), color=RED, sw=3)
f.t(140, 86, '送る', 14).t(340, 86, '戻す', 14).t(140, 118, '？', 18, RED, bold=True).t(340, 118, '？', 18, RED, bold=True)
f.t(240, 166, '計算の前と後にも、することがある', 14).t(240, 196, '全部を足すと、どのくらいかかる？', 15, RED, bold=True)
ask(14, 'CPUからGPUへ送り、計算し、画面へ戻す。GPUの計算は短くても、送る時間と戻す時間はまだわからない。', f)

f = Fig(300, '計算のほかにも、時間がかかる')
k = 440 / 54.7; x = 20
left(f, 16, 62, 'WebGPU：全部で 54.7 ms', 14, INK, True)
for v, c in ((34.3, AMBER), (.4, BLUE), (17.8, GREEN), (1.3, RED), (.9, GRAY)): f.rect(x, 72, v * k, 40, c, c, 0, sw=0); x += v * k
f.t(20 + 17 * k, 98, '初期化 34.3', 15, '#fff', bold=True).t(20 + 43.6 * k, 98, '計算 17.8', 15, '#fff', bold=True)
for i, (s, c) in enumerate((('初期化', AMBER), ('送る 0.4', BLUE), ('計算と完了待ち', GREEN), ('読戻し 1.3', RED), ('その他 0.9', GRAY))):
    x = (16, 76, 150, 274, 370)[i]; f.rect(x, 124, 12, 12, c, c, 2); left(f, x + 16, 135, s, 12)
left(f, 16, 174, 'JS：9.5 ms', 14, INK, True); f.rect(20, 184, 9.5 * k, 32, BLUE, BLUE, 2)
f.t(240, 248, 'GPUの計算だけを見ても、総時間はわからない', 15, bold=True)
f.t(240, 270, '240×180画素、CPUでWebGPUを再現した記録（2回目）', 12, MUTE).t(240, 288, '本物のGPUの速さではない。自分の端末で測ろう', 12, MUTE)
tell(14, 'CPUでWebGPUを再現した記録。全部で54.7ミリ秒のうち、初期化34.3、送る0.4、計算と完了待ち17.8、読戻し1.3、その他0.9。JSは9.5ミリ秒。', f)

# 15
f = Fig(226, '同じ作戦でいい？')
for x, c, n, s in ((16, BLUE, '教室で動かす作品', '動かしながら見たい'), (256, GREEN, '提出用の一枚絵', '早く仕上げたい')):
    f.box(x, 52, 208, 62, [n, s], c, 16)
for i, s in enumerate(('main', 'static', 'dynamic')): f.box(60 + i * 124, 138, 112, 34, s, GRAY, 16, dash=True)
f.t(240, 206, 'どれを選ぶ？　選んだ理由は？', 15, RED, bold=True)
ask(15, '教室で動かす作品は、動かしながら見たい。提出用の一枚絵は、早く仕上げたい。main、static、dynamicのどれを選ぶか、という疑問。', f)

f = Fig(290, '発表は、証拠と条件をそろえて')
f.box(16, 48, 448, 40, '目的：動かしながら見たい', BLUE, 16)
for i, (n, s) in enumerate((('正しさ', '画素一致'), ('応答性', 'frame の中央値'), ('速さ', 'ms の中央値'))):
    f.box(16 + i * 152, 108, 144, 54, [n, s], GREEN, 15).arrow((88 + i * 152, 164), (88 + i * 152 + (152 - i * 152) * .3, 184), color=GREEN)
f.box(116, 186, 248, 40, '結論：この方式を選ぶ', AMBER, 17, bold=True)
f.box(16, 242, 448, 34, '未検証：別の端末、別のサイズ', RED, 15, dash=True)
tell(15, '目的を決め、正しさ、応答性、速さの3つの証拠から、選ぶ方式を結論にする。別の端末や別のサイズなど、未検証の条件も書き添える。', f)

# 16
SKY, SNOW, GRASS = '#8fd3ff', '#ffffff', '#5fae57'
def photo(f, x, y, w, n):
    """山と草の小さな絵を n×(n*3/4) の点で描く。"""
    s = w / n; rows = n * 3 // 4
    for r in range(rows):
        for c in range(n):
            u, v = (c + .5) / n, (r + .5) / rows
            f.out.append(f'<rect x="{x+c*s:g}" y="{y+r*s:g}" width="{s:g}" height="{s:g}" fill="{GRASS if v > .78 else SNOW if v > .2 + abs(u-.5)*1.3 else SKY}" stroke="{LINE}" stroke-width="0.5"/>')
    return f
f = Fig(232, '写真の中の、どこに数がある？')
photo(f, 20, 50, 176, 16)
f.rect(20, 50, 11, 11, SKY, RED, 0, sw=3).arrow((36, 56), (236, 78), color=RED)
f.rect(240, 52, 56, 56, SKY, RED, 0, sw=3).t(268, 128, '1つの点', 14)
f.arrow((302, 80), (336, 80))
for i in range(4): f.box(340 + i % 2 * 62, 52 + i // 2 * 42, 54, 36, '？', GRAY, 17, dash=True)
f.t(240, 212, 'この色を、数で書けるかな？', 15, RED, bold=True)
ask(16, '山の写真の左上の点を1つ取り出す。その空色を数で書けるか、という疑問。', f)

f = Fig(290, '幅が半分なら、数は4分の1')
photo(f, 24, 56, 192, 16); photo(f, 300, 128, 96, 8)
f.arrow((226, 152), (290, 166), color=AMBER, sw=3).t(258, 142, '幅を半分', 14, AMBER, bold=True)
f.t(120, 222, '200 × 150 × 4', 15).t(120, 246, '120,000個', 18, BLUE, bold=True).t(348, 222, '100 × 75 × 4', 15).t(348, 246, '30,000個', 18, GREEN, bold=True)
f.t(240, 276, '高さも半分になる。点の数は、2分の1の2分の1', 14); left(f, 292, 74, '絵の点の数は説明用', 12, MUTE)
tell(16, '幅200、高さ150の写真は120,000個の数。幅を100にすると高さも75になり、30,000個の数になる。', f)

# 17
f = Fig(240, '3万個の点を、1つずつ塗ると？')
for r in range(5):
    for c in range(20):
        i = r * 20 + c; done = i < 7
        f.rect(20 + c * 15, 50 + r * 20, 12, 16, BLUE if done else '#fff', BLUE if done else LINE, 1)
f.arrow((20, 162), (318, 162)); left(f, 20, 182, '左上から、順番に1つずつ', 13, MUTE)
f.box(338, 56, 126, 84, ['1つに1秒なら', '30,000秒', '8時間20分'], AMBER, 15)
f.t(240, 218, '全部をいっぺんに塗る方法は？', 15, RED, bold=True)
ask(17, '写真の点を左上から順番に1つずつ塗る。1つに1秒かけると30,000個で8時間20分かかる。', f)

f = Fig(292, '順番を変えても、同じ写真になる')
before = (143, 211, 217, 74)
def work(y, title, order, c):
    left(f, 16, y, title, 14, c, True)
    for i, v in enumerate(before):
        x = 20 + i * 76; f.box(x, y + 12, 60, 30, v, GRAY, 15).arrow((x + 30, y + 44), (x + 30, y + 64), color=c).box(x, y + 66, 60, 30, 255 - v, c, 15)
        left(f, x + 36, y + 60, order[i], 12, c, True)
work(58, '「繰り返す」：1つずつ順番に', ('1番目', '2番目', '3番目', '4番目'), BLUE)
work(174, '手分け：どの順でもいい', ('先', '後', '後', '先'), GREEN)
f.box(344, 104, 120, 112, ['どちらも', '同じ答え'], AMBER, 17, bold=True).arrow((314, 139), (340, 150)).arrow((314, 255), (328, 255), (372, 220))
tell(17, '4つの数を255から引く計算。1つずつ順番に計算しても、手分けして違う順番で計算しても、答えは112、44、38、181で同じ。', f)

# 18
f = Fig(232, '2つの計算を、どうつなぐ？')
f.box(16, 56, 130, 54, ['計算 1', '明るくする'], BLUE, 15).box(334, 56, 130, 54, ['計算 2', 'ぼかす'], GREEN, 15)
f.arrow((150, 83), (330, 83), color=AMBER, sw=3, dash=True).dot(240, 83, 20, '？', AMBER)
f.t(240, 124, '写真を、どう渡す？', 14, AMBER, bold=True)
clock(f, 120, 168, 24, .15); left(f, 160, 174, 'その間、時計の針は止まる？', 15, RED, True)
f.t(240, 218, '計算はどちらも、画面とは別の場所で', 13, MUTE)
ask(18, '明るくする計算の結果の写真を、ぼかす計算へどう渡すか。その間、時計の針は止まるか、という疑問。', f)

f = Fig(290, '計算をつないでも、針は動き続ける')
left(f, 14, 78, '時計', 14); left(f, 14, 136, 'Worker', 14)
for i in range(9): clock(f, 88 + i * 44, 72, 15, i / 9)
bar(f, 76, 114, 130, '明るくする', BLUE, 36, 15); bar(f, 262, 114, 190, 'ぼかす', GREEN, 36, 15)
f.arrow((208, 132), (258, 132), color=AMBER, sw=3).t(234, 170, '写真を渡す', 13, AMBER, bold=True); note(f, 192)
for x, n, a, c, dash in ((16, '渡しきる', '手元では使えない', RED, True), (248, '写す', '手元でも使える', BLUE, False)):
    f.box(x, 210, 216, 48, [n, a], c, 15, dash=dash)
f.t(240, 280, '後で使うなら写す。もう使わないなら渡しきる', 14)
tell(18, '明るくする計算とぼかす計算をWorkerで続けて行う間も、時計の針は動く。渡しきった写真は手元では使えず、写した写真は手元でも使える。', f)

# 19
def quarter(f, x, y, r, n, c=BLUE):
    """左下の角が円の中心の、円の4分の1。n本の棒は、幅の真ん中で高さが円と同じになる。"""
    w = r / n
    for i in range(n):
        h = r * (1 - ((i + .5) / n) ** 2) ** .5
        f.rect(x + i * w, y - h, w, h, TINT[c], c, 0, sw=1.2 if n < 20 else .5)
    d = ' '.join(f'{"L" if i else "M"}{x + r * sin(i * 1.5708 / 40):.1f} {y - r * cos(i * 1.5708 / 40):.1f}' for i in range(41))
    f.out.append(f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="2.5"/>')
    return f.line((x, y - r), (x, y), (x + r, y), color=INK, sw=1.5)
f = Fig(244, '百万本の棒を、どう足す？')
quarter(f, 24, 206, 150, 5)
for i in range(4): f.box(206, 50 + i * 40, 104, 32, ['棒 0', '棒 1', '棒 2', '…百万本'][i], BLUE, 14).arrow((312, 66 + i * 40), (350, 126 + (i - 1.5) * 10))
f.dot(376, 126, 24, '？', AMBER).arrow((402, 126), (416, 126)).box(420, 106, 46, 40, '1つ', GREEN, 15)
f.t(240, 232, '答えを全部ためずに、1つにできる？', 15, RED, bold=True)
ask(19, '円の4分の1を棒に分ける。百万本の棒の面積を、全部ためずに1つの数にできるか、という疑問。', f)

f = Fig(300, '足し算は、どこで区切ってもいい')
def grouped(y, title, groups, parts, total, c):
    left(f, 16, y, title, 14, c, True); x = 24
    for g, p in zip(groups, parts):
        w = len(g) * 40
        for i, v in enumerate(g): f.box(x + i * 40, y + 10, 36, 28, v, GRAY, 15)
        f.line((x, y + 44), (x + w - 4, y + 44), color=c, sw=3); f.box(x + w / 2 - 24, y + 52, 44, 28, p, c, 15)
        if g is groups[-1]: f.arrow((x + w / 2 + 24, y + 66), (344, y + 66), color=c)
        else: f.t(x + w + 5, y + 72, '＋', 16, c, bold=True)
        x += w + 18
    f.box(350, y + 46, 104, 40, total, AMBER, 18, bold=True)
grouped(56, '2つと2つに区切る', ((1, 2), (3, 4)), (3, 7), '＝ 10', BLUE)
grouped(162, '3つと1つに区切る', ((1, 2, 3), (4,)), (6, 4), '＝ 10', GREEN)
f.t(240, 282, 'だから、手分けしてからまとめても、同じ答え', 15, bold=True)
tell(19, '1、2、3、4を足す。2つずつ区切ると3と7で、合わせて10。3つと1つに区切ると6と4で、やはり10になる。', f)

# 20
def warmth(t):
    """温度の色。練習作品の関数 paint と同じ。"""
    return f'#{round(t * 2.55):02x}28{255 - round(t * 2.55):02x}'
def board(f, x, y, size, rows):
    w = size / len(rows[0])
    for r, row in enumerate(rows):
        for c, t in enumerate(row): f.rect(round(x + c * w, 1), round(y + r * w, 1), round(w + .4, 1), round(w + .4, 1), warmth(t), 'none', 0)
    return f.rect(x, y, size, size, 'none', INK, 0)
# 64×64マスの板から、等しい間隔で12×12マスを取り出した温度。練習作品と同じ計算の答え。
EARLY = [[49] + [57] * 10 + [49], [2] * 12] + [[0] * 12] * 10
LATE = [[int(v) for v in row.split()] for row in '''62 86 90 92 93 94 94 93 92 90 84 62
22 52 64 70 74 75 75 74 70 64 48 22
13 35 47 55 60 61 61 59 55 47 32 13
9 25 35 42 47 49 49 47 42 35 23 9
6 18 25 31 35 37 37 35 31 25 16 6
5 13 19 24 27 29 29 27 24 19 12 5
3 10 14 18 21 22 22 20 18 14 9 3
2 7 10 13 15 16 16 15 13 10 6 2
2 5 7 9 11 11 11 11 9 7 4 2
1 3 5 6 7 8 8 7 6 5 3 1
1 2 3 3 4 4 4 4 3 3 2 1
0 1 1 1 1 2 2 1 1 1 1 0'''.split('\n')]
f = Fig(250, '熱は、あと何回で落ち着く？')
board(f, 24, 62, 150, [[100] * 8] + [[0] * 8] * 7)
f.t(99, 54, '上の端だけ、100度', 14, RED, bold=True).t(99, 232, 'ほかは、0度', 14, BLUE, bold=True)
for i, s in enumerate(('1回', '2回', '3回')): f.box(204 + i * 60, 92, 52, 36, s, BLUE, 15)
f.t(398, 116, '…', 20).dot(440, 110, 22, '？', AMBER)
f.t(330, 168, '計算をくり返すたびに', 15).t(330, 190, '熱が下へ広がっていく', 15).t(330, 222, 'いつ、やめていい？', 16, RED, bold=True)
ask(20, '上の端だけが100度で、ほかは0度の板。計算をくり返すと熱が広がる。何回でやめていいか、という疑問。', f)

f = Fig(290, '早く終えると、熱が届かない')
for x, rows, s, n, t, c in ((40, EARLY, '違い 1 以下で終える', '25回', '真ん中は 0度', RED), (270, LATE, '違い 0.001 以下で終える', '3278回', '真ん中は 24.7度', GREEN)):
    board(f, x, 66, 170, rows); f.t(x + 85, 56, s, 15, c, bold=True).rect(x + 78, 144, 14, 14, 'none', '#fff', 0, sw=2.5).t(x + 85, 258, n, 17, bold=True).t(x + 85, 280, t, 15, c, bold=True)
tell(20, '同じ板の比較。白い枠が真ん中。違いが1以下で終えると25回で、真ん中は0度。0.001以下で終えると3278回で、真ん中は24.7度。', f)
