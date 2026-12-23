from pathlib import Path
from html import escape
from labs import bundle, lab
from supplements import notes
from copy import deepcopy
from urllib.parse import quote
import sys, csv, json, shutil, yaml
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
<nav><a href="{base}learning-path.html">学習パス</a><a href="{base}talk-lessons/index.html">単元一覧</a><a href="{base}sheet.html">実験シート</a></nav></header>
<main>{body}</main><footer><a href="https://kubohiroya.github.io/turbowarp-plus-guides-intro/talk-lessons/specialists.html">入門講座の専門講座一覧</a>　<a href="https://kubohiroya.github.io/turbowarp-plus-packages/courses.html">ダッシュボードの講座一覧</a></footer></html>''')

parts=['同時に進める','分担して集める','速さの理由を調べる']
needs=['緑の旗、繰り返し、メッセージを使ったことがある。','前編で、仕事を依頼して結果を待つ操作を学んだ。','中編で、同じ入力を分割して正しく集められた。']
rows=list(csv.reader((story/'course.tsv').read_text().splitlines(),delimiter='\t'))[1:]
assert len(rows)==15 and all(len(r)==6 and all(r) for r in rows)
links=''.join(f'<a class="part" href="learning-path.html#p{i+1}">{i*5+1:02}–{i*5+5:02}　{p}</a>' for i,p in enumerate(parts))
page(out/'index.html','講座案内',f'''<section class="hero"><img src="pura-explain.svg" alt="プラ"><img src="moko-think.svg" alt="モコ">
<b>並列プログラミング　全15単元</b><h1>ふたりでやれば<br>2倍速い？</h1>
<p>同じ旗で出発するふたつのスプライト。動きから、計算の順序はわかるかな？</p>
<a class="action" href="talk-lessons/index.html">単元一覧を試す →</a></section>
<h2>どこから始める？</h2>{links}
<p>緑の旗やメッセージを復習するなら、<a href="https://kubohiroya.github.io/turbowarp-plus-guides-events/talk-lessons/index.html">イベント・メッセージ講座</a>へ。</p>''')
body=f'''<h1>学習パス</h1>{links}
<p>各編から直接始められます。会話と図を読み、実験前の予想を記録してから、作品のブロックを編集してください。</p>
<p>標準はScratchの基本ブロック、主はJavaScriptでのメインスレッド計算。Worker・Wasm・GPUは各機能が使えるブラウザで試します。使えないときは「未実施」と書き、記録の読解と区別しましょう。</p>'''
for i,(title,goal,act,q,rubric,device) in enumerate(rows):
    if i%5==0:
        body+=f'<h2 id="p{i//5+1}">{parts[i//5]}</h2><p>始める目安　{needs[i//5]}</p>'
    body+=f'<article id="u{i+1}"><b>{device}　／　{goal}</b><h3>{i+1:02}　{title}</h3><p>{act}</p><strong>{q}</strong><details><summary>説明できたか確かめる</summary>{rubric}</details>'
    body+=f'<a href="talk-lessons/{i+1:02}.html">会話と実習へ →</a>'
    body+='</article>'
page(out/'learning-path.html','学習パス',body)

page(target/'index.html','単元一覧',body.replace('学習パス','単元一覧').replace('href="talk-lessons/','href="').replace('href="learning-path.html','href="../learning-path.html'),'../')
url=bundle(target,Path(sys.argv[1]) if len(sys.argv)>1 else None)
dialogue=list(csv.reader((story/'dialogue.tsv').read_text().splitlines(),delimiter='\t'))[1:]
assert len(dialogue)==14
seen=set()
gpu_notes="""<aside><h3>GPUが使えないときの資料</h3>
<p>Linux・Chromium 141・SwiftShaderでの保存記録。CPUでWebGPUを再現したもので、実機GPUの速さは表しません。拡張の正方形の練習作品とは別に、240×180、128反復、描画なしで測定。</p>
<table><tr><th>方式</th><th>初回</th><th>2回目</th><th>3回目</th></tr>
<tr><td>JS（ms）</td><td>17.0</td><td>9.5</td><td>10.3</td></tr>
<tr><td>WebGPU（ms）</td><td>94.7</td><td>54.7</td><td>77.6</td></tr></table>
<p>2回目は初期化34.3、転送0.4、完了待ち込み17.8、読戻し1.3、その他0.9 ms。32ビット浮動小数点の基準との差は0、JSの64ビット基準とは43,200画素中49画素で差がありました。</p>
<p>8列ずつなら何組必要？　2回目で最も長い工程は？　記録欄に「資料」と書いて説明しよう。</p>
<details><summary>照合</summary>横30組、縦23組。最も長い工程は初期化です。実機でどちらが速いかはここから決まりません。</details>
<a href="https://github.com/kubohiroya/turbowarp-parallel/blob/main/docs/webgpu.ja.md">出典と測定方法</a></aside>"""

def conversation(n,title,goal,question):
    if n==1:return lesson
    unit,ask,answer,l,m,r,predict,experiment,watch,solution,retry=dialogue[n-2]
    assert int(unit)==n
    book=deepcopy(lesson)
    book['variables'].update(title=title,summary=goal)
    book['assets']['schedule']['file']=f'figures/{unit}.svg'
    fig=f'{unit}.svg'
    caption=' → '.join((l,m,r))
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="600" height="136" viewBox="0 0 600 136" font-family="sans-serif"><rect width="600" height="136" rx="12" fill="#eff7fc"/>'
    svg+=f'<text x="20" y="32" font-size="17" fill="#183447">{escape(goal)}</text>'
    for i,(label,color) in enumerate(zip([l,m,r],['#2057a0','#09695c','#183447'])):
        x=12+i*200
        svg+=f'<rect x="{x}" y="54" width="176" height="55" rx="8" fill="{color}"/><text x="{x+88}" y="88" text-anchor="middle" font-size="17" fill="white">{escape(label)}</text>'
        if i<2: svg+=f'<text x="{x+180}" y="87" font-size="16" fill="#183447">→</text>'
    (target/fig).write_text(svg+'</svg>')
    exchange=[[(1,ask),(0,question),(1,predict)],[(0,answer)],[(0,experiment),(1,watch)],[(0,solution),(1,retry)]]
    for i,key in enumerate(keys):
        actions=book['scenes'][key][:5]
        for j,(speaker,text) in enumerate(exchange[i]):
            who=['Pura','Moko'][speaker]
            data=dict(anchor=f'u{unit}-{key}-{j}',text=text,styles=[who.lower()],waitFor='advance')
            if i==1:
                data['figure']=dict(asset='schedule',caption=goal,alt=caption)
                head,_,tail=text.partition('。')
                data['text']=[dict(span=dict(style='keyword',text=head+'。'))]+([tail] if tail else [])
            actions.append({who+'.say':data})
        if i<3:actions.append(dict(goto=keys[i+1]))
        book['scenes'][key]=actions
    return book

for n,(title,goal,act,q,rubric,device) in enumerate(rows,1):
    unit=f'{n:02}'
    book=conversation(n,title,goal,q)
    assert book['kamishibai']=='4.0'
    if n>1:lab(target,n,title,url)
    # JSON is a lossless YAML 1.2 serialization. Paths use figures adjacent to this source.
    book['assets']['schedule']['file']=Path(book['assets']['schedule']['file']).name
    (target/f'{unit}.k4.yml').write_text(json.dumps(book,ensure_ascii=False,indent=2)+'\n')
    filename=f'parallel-{unit}.sb3'
    editor='https://kubohiroya.github.io/turbowarp-plus-editor/editor.html?lang=ja&amp;screen=editor&amp;project_url='+quote('https://kubohiroya.github.io/turbowarp-plus-guides-parallel/talk-lessons/'+filename,safe='')
    body=f'<a href="index.html#p{(n-1)//5+1}">← {parts[(n-1)//5]}</a><h1>{unit}　{title}</h1><b>{device}　／　{goal}</b>'
    for i,key in enumerate(keys):
        scene=book['scenes'][key]
        if i<3: assert scene[-1]=={'goto':keys[i+1]}
        if key=='more':
            body+='<details class="answer"><summary>予想と比べる・解答例を開く</summary>'
        body+=f'<h2>{i+1}　'+book['variables'][key+'_title']+'</h2>'
        if key=='practice':
            body+=f'''<article><p>{act}</p><a class="action" target="_blank" rel="noopener" href="{editor}">Plus Editor で開く ↗</a>　<a download href="{filename}">練習作品を保存</a>'''
            if n==1:
                body+='<p>Aは上、Bは下のコース。緑の旗でスタート位置に戻ります。</p>'
            else:
                body+='''<p>作品と拡張の提供元を確認し、信頼できる場合だけ TurboWarp-Parallel のサンドボックス外実行を許可します。ステージのコードを開き、緑の旗で開始。最初の main が比較基準です。変更する場合は上下の同じ入力欄に注意しましょう。</p>
<details><summary>入力欄と表示の読み方</summary>
<p>Mandelbrot 直後の数が SIZE（一辺）、iterations は反復上限、rows は開始行と終了行（−1 は最後まで）、workers は人数、band は動的割当の行数です。上から順に同じ画像を計算します。</p>
<p>done は完了、failed は失敗。空欄は未計測。基準と同じ入力で画素一致が yes かを確認し、最大間隔 frame、総時間 ms を記録します。再試行は緑の旗。初期値に戻すには作品を開き直します。</p></details>'''
            if n in (6,7,8):
                body+='<p>実行画面が別窓に開いたら、エディターのウィンドウに戻りましょう。右下の「並列処理の記録」で「最新」を押し、最後の担当番号と行を記録します。「前へ」「次へ」で、最後の仕事が終わる前後を比べてみよう。</p>'
            body+='</article>'
        for row in scene:
            action,msg=next(iter(row.items()))
            if not action.endswith('.say'):continue
            who=action.split('.')[0]
            assert msg['waitFor']=='advance' and msg['anchor'] not in seen
            seen.add(msg['anchor'])
            line=msg['text']
            rich=escape(line) if isinstance(line,str) else ''.join(escape(t) if isinstance(t,str) else '<strong>'+escape(t['span']['text'])+'</strong>' for t in line)
            label=book['presentation']['speakers'][who]['name']
            body+=f'<p class="{who}"><b>{label}</b>　{rich}</p>'
            if 'figure' in msg:
                figure=Path(book['assets'][msg['figure']['asset']]['file']).name
                body+=f'<a href="{figure}" target="_blank" rel="noopener"><img class="figure" alt="{msg["figure"]["alt"]}" src="{figure}">図を拡大 ↗</a>'
        if key=='practice':body+=notes.get(n,'')
        if key=='practice' and n in (13,14):body+=gpu_notes
        if key=='more':
            body+=f'<p>確かめよう　{rubric}</p></details>'
    if n==15:
        body+='<h2>発表の自己評価</h2><ul><li>同じ入力で結果を照合し、差を説明した。</li><li>端末と実行条件、試行数を示した。</li><li>応答性と総時間を分けた。</li><li>条件が変わると結論が変わる可能性を示した。</li></ul>'
    body+='<p><a href="../sheet.html" target="_blank" rel="noopener">実験シートに記録 ↗</a></p><nav>'
    if n>1:body+=f'<a href="{n-1:02}.html">← 前の単元</a>'
    body+=f'<a href="index.html">一覧</a><a download href="{unit}.k4.yml">台本</a>'
    if n<15:body+=f'<a href="{n+1:02}.html">次の単元 →</a>'
    page(target/f'{unit}.html',title,body+'</nav>','../')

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
print('15 units, 60 scenes,',len(seen),'lines, 8 recorded trials')

# Keep the specialist course inventory consumed by the introductory guide reproducible.
catalog=dict(version=1,id='parallel',title='プラとモコの並列プログラミング講座',
             summary='ブラウザで仕事の分け方と計算方式を比較する',legacyName='parallel',lessons=[])
def write_json(file,value):
    file.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
for n,(title,goal,act,q,rubric,device) in enumerate(rows,1):
    unit=f'{n:02}'
    ident=f'parallel-{unit}'
    source=f'lessons/{ident}.k4.yml'
    presentation=f'lessons/{ident}.presentation.json'
    book=json.loads((target/f'{unit}.k4.yml').read_text())
    fig=book['assets']['schedule']['file']
    book['assets']['schedule']['file']='figures/'+fig
    shutil.copyfile(target/fig,story/'lessons/figures'/fig)
    write_json(story/source,book)
    write_json(story/presentation,dict(version=1,id=ident,title=title,goal=goal,
        practice=act,question=q,rubric=rubric,device=device,
        project=f'talk-lessons/{ident}.sb3',page=f'talk-lessons/{unit}.html'))
    catalog['lessons'].append(dict(id=ident,topic=title,source=source,presentation=presentation))
write_json(story/'course.json',catalog)

# The glossary uses the same pinned generator as the other courses.
import subprocess
subprocess.run(['node', 'scripts/sync-glossary.mjs'], cwd=root, check=True)
subprocess.run(['node', 'scripts/load-specialist.mjs'], cwd=root, check=True)
