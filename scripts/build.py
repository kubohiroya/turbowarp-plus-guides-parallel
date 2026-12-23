from pathlib import Path
from html import escape
import csv, json, shutil, yaml
from practice import project

root=Path(__file__).resolve().parents[1]
out=root/'docs'
story=root/'story'
target=out/'talk-lessons'
target.mkdir(exist_ok=True,parents=True)
project(target/'parallel-01.sb3')
lesson=yaml.safe_load((story/'lessons/parallel-start.k4.yml').read_text())
assert lesson['kamishibai']=='4.0'
keys=['motivation','feature','practice','more']
assert list(lesson['scenes'])==keys
assert lesson['assets']['schedule']['file']=='figures/schedule.svg'
shutil.copyfile(story/'lessons/figures/schedule.svg',target/'schedule.svg')
def page(path,title,body,base=''):
    path.write_text(f'''<!doctype html><html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}｜プラとモコの並列プログラミング</title>
<link rel="stylesheet" href="{base}course.css">
<header><a href="{base}index.html">プラとモコの並列プログラミング</a>
<nav><a href="{base}learning-path.html">学習パス</a><a href="{base}talk-lessons/index.html">第1回</a><a href="{base}sheet.html">実験シート</a></nav></header>
<main>{body}</main></html>''')

parts=['同時に進める','分担して集める','速さの理由を調べる']
needs=['緑の旗、繰り返し、メッセージを使ったことがある。','前編で、仕事を依頼して結果を待つ操作を学んだ。','中編で、同じ入力を分割して正しく集められた。']
rows=list(csv.reader((story/'course.tsv').read_text().splitlines(),delimiter='\t'))[1:]
assert len(rows)==15 and all(len(r)==6 and all(r) for r in rows)
links=''.join(f'<a class="part" href="learning-path.html#p{i+1}">{i*5+1:02}–{i*5+5:02}　{p}</a>' for i,p in enumerate(parts))
page(out/'index.html','講座案内',f'''<section class="hero"><img src="pura-explain.svg" alt="プラ"><img src="moko-think.svg" alt="モコ">
<b>全15単元の学習計画と第1回体験版</b><h1>ふたりでやれば<br>2倍速い？</h1>
<p>同じ旗で出発するふたつのスプライト。動きから、計算の順序はわかるかな？</p>
<a class="action" href="talk-lessons/index.html">第1回を試す →</a></section>
<h2>どこから始める？</h2>{links}
<p>緑の旗やメッセージを復習するなら、<a href="https://kubohiroya.github.io/turbowarp-plus-guides-events/talk-lessons/index.html">イベント・メッセージ講座</a>へ。</p>''')
body=f'''<h1>学習パス</h1>{links}
<p>01は体験版、02以降は実習計画です。操作は教材内の呼び名で、開発中の拡張では表示が変わる場合があります。</p>
<p>標準はScratchの基本ブロック、主はJavaScriptでのメインスレッド計算。Worker・Wasm・GPUは各機能が使えるブラウザで試します。使えないときは「未実施」と書き、記録の読解と区別しましょう。</p>'''
for i,(title,goal,act,q,rubric,device) in enumerate(rows):
    if i%5==0:
        body+=f'<h2 id="p{i//5+1}">{parts[i//5]}</h2><p>始める目安　{needs[i//5]}</p>'
    body+=f'<article id="u{i+1}"><b>{device}　／　{goal}</b><h3>{i+1:02}　{title}</h3><p>{act}</p><strong>{q}</strong><details><summary>説明できたか確かめる</summary>{rubric}</details>'
    if i==0: body+='<a href="talk-lessons/index.html">体験版へ →</a>'
    body+='</article>'
page(out/'learning-path.html','学習パス',body)

body='<h1>01　'+lesson['variables']['title']+'</h1><p>会話を読み、実習を始める前に予想を書こう。</p>'
seen=set()
for i,key in enumerate(keys):
    scene=lesson['scenes'][key]
    if i<3: assert scene[-1]=={'goto':keys[i+1]}
    body+=f'<h2>{i+1}　'+lesson['variables'][key+'_title']+'</h2>'
    if key=='practice':
        body+='''<article><a class="action" download href="parallel-01.sb3">練習作品を保存</a>
<p><a href="https://kubohiroya.github.io/turbowarp-plus-editor/editor.html?lang=ja">Plus Editor</a>の新しいタブで作品を読み込む。Aは上、Bは下のコースを走るよ。緑の旗を押すとスタート位置に戻るよ。</p></article>'''
    for row in scene:
        action,msg=next(iter(row.items()))
        if not action.endswith('.say'): continue
        who=action.split('.')[0]
        assert msg['waitFor']=='advance' and msg['anchor'] not in seen
        seen.add(msg['anchor'])
        line=msg['text']
        rich=escape(line) if isinstance(line,str) else ''.join(escape(t) if isinstance(t,str) else '<strong>'+escape(t['span']['text'])+'</strong>' for t in line)
        label=lesson['presentation']['speakers'][who]['name']
        body+=f'<p class="{who}"><b>{label}</b>　{rich}</p>'
        if 'figure' in msg:
            assert msg['figure']['asset']=='schedule'
            body+=f'<a href="schedule.svg"><img class="figure" alt="{msg["figure"]["alt"]}" src="schedule.svg">図を拡大</a>'
body+='<p><a href="../sheet.html">記録して、待ち時間を変えてもう一度試す →</a></p>'
page(target/'index.html','第1回',body,'../')

ref=json.loads((story/'reference.json').read_text())
assert len(ref['rows'])==8 and len({r['count'] for r in ref['rows']})==1
table=''.join(f"<tr><td>{i//2 or '初回'}</td><td>{r['lines']}</td><td>{r['elapsedMs']}</td><td>{r['yieldGapMs']}</td></tr>" for i,r in enumerate(ref['rows']))
fields=['単元・実測／資料／未実施','予想と理由','端末・ブラウザ・版・入力','変えた条件・固定条件','結果の一致・違い','画面の応答性と指標','初回・3回の時間と中央値（ms）','ばらつきと予想との差','次に変える条件']
with (out/'sheet.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(fields)
    writer.writerows([[i]+['']*8 for i in range(1,16)])
form=''.join(f'<label>{s}<textarea rows="2"></textarea></label>' for s in fields)
page(out/'sheet.html','実験シート',f'''<h1>実験シート</h1><p>条件ごとに1枚。測っていない欄には「未計測」。01ではAとBの到着順を記録しよう。入力は自動保存されません。移動前に印刷してね。</p>
<a download href="sheet.csv">表計算用CSV</a>　<button onclick="window.print()">印刷・PDF保存</button>
<form>{form}</form>
<section class="reference"><h2>03の参考記録</h2><p>{ref["browser"]} で別途測った例。教材拡張での実測値とは区別しよう。120×80画素、上限256回、JSで反復数の合計は全回567994。描画なし。指定した行数ごとにタイマーで処理を再開したよ。</p>
<table><tr><th>回</th><th>行数</th><th>総時間 ms</th><th>最長間隔 ms</th></tr>{table}</table>
<p>最長間隔は計算開始から最初の再開、または連続する再開の間の最大値。画面の更新間隔は未計測。初回を除き、中央の値で比べよう。最後の1回だけで判断するとどうなる？</p></section>''')
print('15 units, 4 scenes,',len(seen),'lines, 8 recorded trials')
