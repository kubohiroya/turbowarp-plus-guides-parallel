from pathlib import Path
from html import escape
from labs import bundle, lab
from photo_lab import photo_labs
from heat_lab import heat_labs
from reduce_lab import reduce_labs
from supplements import notes
from copy import deepcopy
from urllib.parse import quote
import sys, csv, json, shutil, yaml
from practice import project
from course_figures import FIGURES
from scene_figures import QUESTION, ANSWER
from engine_figures import DETAIL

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
<nav><a href="{base}learning-path.html">学習パス</a><a href="{base}talk-lessons/index.html">単元一覧</a><a href="{base}sheet.html">実験シート</a><a data-language href="{base}en/{path.relative_to(out).as_posix()}" hreflang="en" lang="en">English version</a></nav></header>
<main>{body}</main><footer><a href="https://kubohiroya.github.io/turbowarp-plus-packages/courses.html">ダッシュボードの講座一覧</a></footer></html>''')

parts=['同時に進める','分担して集める','速さの理由を調べる','たくさんの数をまとめて計算する']
photo_labs|=reduce_labs|heat_labs
rows=list(csv.reader((story/'course.tsv').read_text().splitlines(),delimiter='\t'))[1:]
assert len(rows)==20 and all(len(r)==8 and all(r) for r in rows)

url=bundle(target,Path(sys.argv[1]) if len(sys.argv)>1 else None)
dialogue=list(csv.reader((story/'dialogue.tsv').read_text().splitlines(),delimiter='\t'))[1:]
assert len(dialogue)==19
seen=set()
# 動機の疑問と補足の答えには、全単元で図を付ける。figure-lines.tsv は、図と一緒に足す台詞（答えの台詞のすぐ後に入れる）。
figure_lines=list(csv.reader((story/'figure-lines.tsv').read_text().splitlines(),delimiter='\t'))[1:]
assert all(len(r)==5 and all(r) for r in figure_lines)
assert sorted(r[4] for r in figure_lines)==sorted(DETAIL)
def add_figures(book,n):
    unit=f'{n:02}'
    def attach(say,asset,file,figure):
        caption,alt,svg=figure
        (target/file).write_text(svg)
        book['assets'][asset]=dict(kind='image',file=file)
        assert 'figure' not in say
        say['figure']=dict(asset=asset,caption=caption,alt=alt)
    def says(key):return [(i,next(iter(a.items()))[1]) for i,a in enumerate(book['scenes'][key]) if next(iter(a)).endswith('.say')]
    attach(says('motivation')[0][1],'question',f'{unit}-question.svg',QUESTION[unit])
    # 01だけは、プラの問いの次に、モコが答えを言う。
    at,answer=says('more')[1 if n==1 else 0]
    attach(answer,'answer',f'{unit}-answer.svg',ANSWER[unit])
    for key in ('feature','more'):
        pos=(says('feature')[-1][0] if key=='feature' else at)+1
        for j,(_,_,who,text,name) in enumerate(r for r in figure_lines if r[0]==unit and r[1]==key):
            say=dict(anchor=f'u{unit}-{key}-figure-{j}',text=text,styles=[who.lower()],waitFor='advance')
            attach(say,'detail'+''.join(w.capitalize() for w in name.split('-')),f'{unit}-{name}.svg',DETAIL[name])
            book['scenes'][key].insert(pos+j,{who+'.say':say})
gpu_notes="""<aside><h3>GPUが使えないときの資料</h3>
<p>Linux・Chromium 141・SwiftShaderでの保存記録。CPUでWebGPUを再現したもので、実機GPUの速さは表しません。拡張の正方形の練習作品とは別に、240×180、128反復、描画なしで測定。</p>
<table><tr><th>方式</th><th>初回</th><th>2回目</th><th>3回目</th></tr>
<tr><td>JS（ms）</td><td>17.0</td><td>9.5</td><td>10.3</td></tr>
<tr><td>WebGPU（ms）</td><td>94.7</td><td>54.7</td><td>77.6</td></tr></table>
<p>2回目は初期化34.3、転送0.4、完了待ち込み17.8、読戻し1.3、その他0.9 ms。32ビット浮動小数点の基準との差は0、JSの64ビット基準とは43,200画素中49画素で差がありました。</p>
<p>8列ずつなら何組必要？　2回目で最も長い工程は？　記録欄に「資料」と書いて説明しよう。</p>
<details><summary>照合</summary>横30組、縦23組。最も長い工程は初期化です。実機でどちらが速いかはここから決まりません。</details>
<a href="https://github.com/kubohiroya/turbowarp-parallel/blob/main/docs/webgpu.ja.md">出典と測定方法</a></aside>"""

PHOTO_NOTES={16:"""<p>作品と拡張の提供元を確認し、信頼できる場合だけ TurboWarp-Arrays のサンドボックス外実行を許可します。ステージのコードを開き、緑の旗で開始。写真を数に変えてから、その数を使って画面いっぱいに表示します。</p>
<details><summary>入力欄と表示の読み方</summary>
<p>「幅」は写真の横の点の数です。高さは、縦横の比が変わらないように自動で決まります。調べるx は左から、調べるy は上から数えた点の場所で、どちらも0から始まります。</p>
<p>数は、ステージではなく「変数一覧」パネルに出ます。閉じているときは、メニューバーの「パネル」→「変数一覧」で開きます。長さは、写真の中の数をすべて数えた個数です。番号は（調べるy × 列数 ＋ 調べるx）× 4 で、その点の赤が並ぶ場所を表します。「番号の数」が「赤」と同じか確かめましょう。</p>
<p>写真の外を調べると、色は空欄になります。再試行は緑の旗。初期値に戻すには作品を開き直します。</p></details>""",
17:"""<p>作品と拡張の提供元を確認し、信頼できる場合だけ TurboWarp-Arrays、TurboWarp-Compute、TurboWarp-Named-Functions のサンドボックス外実行を許可します。ステージのコードを開き、緑の旗で開始。計算が終わると、関数 show が呼ばれて写真を画面いっぱいに表示します。</p>
<details><summary>入力欄と表示の読み方</summary>
<p>関数 change は、写真の数を1つずつ受け取ります。「数」は色の強さ、「番号」は0から数えた場所です。番号を4で割った余りは、赤が0、緑が1、青が2、不透明度が3です。計算の式は 数 × 掛ける数 ＋ 足す数。掛ける数が−1、足す数が255なら、255から引いた数になります。</p>
<p>数は、ステージではなく「変数一覧」パネルに出ます。閉じているときは、メニューバーの「パネル」→「変数一覧」で開きます。「元の赤」と「計算後の赤」は、左から10、上から10の空の点です。実行先は計算した仕組み（wasm など）、計算 ms はかかった時間で、端末や回によって変わります。</p>
<p>計算後の不透明度が0なら、写真は透明で見えません。再試行は緑の旗。初期値に戻すには作品を開き直します。</p></details>""",
18:"""<p>作品と拡張の提供元を確認し、信頼できる場合だけ TurboWarp-Arrays、TurboWarp-Compute、TurboWarp-Named-Functions、TurboWarp-Named-Values、TurboWarp-Parallel のサンドボックス外実行を許可します。スプライト「時計」のコードを開き、緑の旗で開始。明るくする計算が終わると関数 blur が呼ばれ、写真を次の処理に渡してぼかします。</p>
<details><summary>入力欄と表示の読み方</summary>
<p>処理「parallel/average」は、どの点も、まわり9つの点の平均の色に変えます。times はそれを繰り返す回数で、大きいほどぼけます。処理は、スコープの名前 pixels に入れた配列データを受け取ります。</p>
<p>pixels に「配列データを渡しきる」を入れると、写さずに渡します。変数「計算後の写真」をそのまま入れると、写して渡します。</p>
<p>数は、ステージではなく「変数一覧」パネルに出ます。閉じているときは、メニューバーの「パネル」→「変数一覧」で開きます。2つの赤は、左から30、上から110の、家の壁の点です。MOVED で始まる理由は、その配列データを渡しきったことを表します。処理 ms と針が動いた回数は、端末や回によって変わります。</p>
<p>再試行は緑の旗。初期値に戻すには作品を開き直します。</p></details>""",
19:"""<p>作品と拡張の提供元を確認し、信頼できる場合だけ TurboWarp-Compute、TurboWarp-Named-Functions のサンドボックス外実行を許可します。ステージのコードを開き、緑の旗で開始。円周率と、2通りの引き算の答えを求めます。</p>
<details><summary>入力欄と表示の読み方</summary>
<p>「計算して1つにまとめる」ブロックは、個数の分だけ関数を呼び、答えをまとめる関数で1つにします。個数の隣の引数 n は、円の4分の1を何本に分けるかです。個数と n は同じ数にします。</p>
<p>関数 area は、棒1本の面積の4倍を返します。棒の高さは、三平方の定理から √(1 − 横の位置 × 横の位置) です。全部足すと半径1の円の面積、つまり円周率に近づきます。</p>
<p>「順番に引く」は、ふつうのブロックで100から1、2、3、4を順に引いた答えです。「まとめて引く」は、同じ計算を関数 value と gather に分け、Compute でまとめた答えです。初期値の100は、最後に1回だけ使います。</p>
<p>数は、ステージではなく「変数一覧」パネルに出ます。閉じているときは、メニューバーの「パネル」→「変数一覧」で開きます。小数には小さな誤差があるので、最後のほうの桁は円周率と違います。再試行は緑の旗。初期値に戻すには作品を開き直します。</p></details>""",
20:"""<p>作品と拡張の提供元を確認し、信頼できる場合だけ TurboWarp-Arrays、TurboWarp-Compute、TurboWarp-Named-Functions のサンドボックス外実行を許可します。ステージのコードを開き、緑の旗で開始。板の熱を計算し、温度を色にしてステージに出します。赤いほど熱く、青いほど冷たいところです。</p>
<details><summary>入力欄と表示の読み方</summary>
<p>板は64×64マスです。「落ち着くまで表のマスを進める」ブロックは、全部のマスに関数 heat を使い、出てきた答えを次の回の板にします。「前の回」との違いが、どのマスも決めた値以下になるか、最大の回数になると終わります。</p>
<p>関数 heat は、上の端のマス（番号が64より小さいマス）なら100を、ほかのマスなら上下左右の温度の平均を返します。板の外は0度とみなします。関数 paint は、温度を色の数に変えるだけです。</p>
<p>「真ん中の温度」は、上からも左からも32番目（0から数える）のマスの温度です。</p>
<p>数は、ステージではなく「変数一覧」パネルに出ます。閉じているときは、メニューバーの「パネル」→「変数一覧」で開きます。再試行は緑の旗。初期値に戻すには作品を開き直します。</p></details>"""}

def conversation(n,title,goal):
    if n==1:return lesson
    unit,ask,answer,_l,_m,_r,predict,experiment,watch,solution,retry,question=dialogue[n-2]
    assert int(unit)==n
    book=deepcopy(lesson)
    book['variables'].update(title=title,summary=goal)
    book['assets']['schedule']['file']=f'figures/{unit}.svg'
    fig=f'{unit}.svg'
    _,caption,alt,svg=FIGURES[unit]
    (target/fig).write_text(svg)
    exchange=[[(1,ask),(0,question),(1,predict)],[(0,answer)],[(0,experiment),(1,watch)],[(0,solution),(1,retry)]]
    for i,key in enumerate(keys):
        actions=book['scenes'][key][:5]
        for j,(speaker,text) in enumerate(exchange[i]):
            who=['Pura','Moko'][speaker]
            data=dict(anchor=f'u{unit}-{key}-{j}',text=text,styles=[who.lower()],waitFor='advance')
            if i==1:
                data['figure']=dict(asset='schedule',caption=caption,alt=alt)
                head,_,tail=text.partition('。')
                data['text']=[dict(span=dict(style='keyword',text=head+'。'))]+([tail] if tail else [])
            actions.append({who+'.say':data})
        if i<3:actions.append(dict(goto=keys[i+1]))
        book['scenes'][key]=actions
    return book

for n,(title,goal,act,q,rubric,device,requires,focus) in enumerate(rows,1):
    unit=f'{n:02}'
    book=conversation(n,title,goal)
    add_figures(book,n)
    assert book['kamishibai']=='4.0'
    if n in photo_labs:photo_labs[n](target,n,title)
    elif n>1:lab(target,n,title,url)
    # JSON is a lossless YAML 1.2 serialization. Paths use figures adjacent to this source.
    book['assets']['schedule']['file']=Path(book['assets']['schedule']['file']).name
    (target/f'{unit}.k4.yml').write_text(json.dumps(book,ensure_ascii=False,indent=2)+'\n')
    filename=f'parallel-{unit}.sb3'
    editor='https://kubohiroya.github.io/turbowarp-plus-editor/editor.html?lang=ja&amp;screen=editor&amp;project_url='+quote('https://kubohiroya.github.io/turbowarp-plus-guides-parallel/talk-lessons/'+filename,safe='')
    body=f'<a href="index.html#p{(n-1)//5+1}">← {parts[(n-1)//5]}</a><h1>{unit}　{title}</h1><b>{device}　／　{goal}</b>'
    body+=f'<a href="index.html#chapter-{unit}">会話付き作品・確認課題へ</a>'
    for i,key in enumerate(keys):
        scene=book['scenes'][key]
        if i<3: assert scene[-1]=={'goto':keys[i+1]}
        if key=='more':
            body+='<details class="answer"><summary>予想と比べる・解答例を開く</summary>'
        body+=f'<h2>{i+1}　'+book['variables'][key+'_title']+'</h2>'
        if key=='practice':
            body+=f'''<article><p>{act}</p><a class="action" target="_blank" rel="noopener" href="{editor}">実習だけを開く ↗</a>　<a download href="{filename}">練習作品を保存</a>'''
            if n==1:
                body+='<p>Aは上、Bは下のコース。緑の旗でスタート位置に戻ります。</p>'
            elif n in PHOTO_NOTES:
                body+=PHOTO_NOTES[n]
            else:
                body+='''<p>作品と拡張の提供元を確認し、信頼できる場合だけ TurboWarp-Parallel のサンドボックス外実行を許可します。ステージのコードを開き、緑の旗で開始。最初の main が比較基準です。変更する場合は上下の同じ入力欄に注意しましょう。</p>
<details><summary>入力欄と表示の読み方</summary>
<p>Mandelbrot 直後の数が SIZE（一辺）、iterations は反復上限、rows は開始行と終了行（−1 は最後まで）、workers は人数、band は動的割当の行数です。上から順に同じ画像を計算します。</p>
<p>計測した数は、ステージではなく「変数一覧」パネルに出ます。閉じているときは、メニューバーの「パネル」→「変数一覧」で開きます。done は完了、failed は失敗。空欄は未計測。基準と同じ入力で画素一致が yes かを確認し、最大間隔 frame、総時間 ms を記録します。再試行は緑の旗。初期値に戻すには作品を開き直します。</p></details>'''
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
    if n<len(rows):body+=f'<a href="{n+1:02}.html">次の単元 →</a>'
    page(target/f'{unit}.html',title,body+'</nav>','../')

ref=json.loads((story/'reference.json').read_text())
assert len(ref['rows'])==8 and len({r['count'] for r in ref['rows']})==1
table=''.join(f"<tr><td>{i//2 or '初回'}</td><td>{r['lines']}</td><td>{r['elapsedMs']}</td><td>{r['yieldGapMs']}</td></tr>" for i,r in enumerate(ref['rows']))
fields=['単元・実測／資料／未実施','予想と理由','端末・ブラウザ・版・入力','変えた条件・固定条件','結果の一致・違い','画面の応答性と指標','初回・3回の時間と中央値（ms）','ばらつきと予想との差','次に変える条件']
with (out/'sheet.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(fields)
    writer.writerows([[i]+['']*8 for i in range(1,len(rows)+1)])
form=''.join(f'<label>{s}<textarea rows="2"></textarea></label>' for s in fields)
page(out/'sheet.html','実験シート',f'''<h1>実験シート</h1><p>条件ごとに1枚。測っていない欄には「未計測」。01ではAとBの到着順を記録しよう。入力は自動保存されません。移動前に印刷してくださいね。</p>
<a download href="sheet.csv">表計算用CSV</a>　<button onclick="window.print()">印刷・PDF保存</button>
<form>{form}</form>
<section class="reference"><h2>03の参考記録</h2><p>{ref["browser"]} で別途測った例。教材拡張での実測値とは区別しよう。120×80画素、上限256回、JSで反復数の合計は全回567994。描画なし。指定した行数ごとにタイマーで処理を再開しました。</p>
<table><tr><th>回</th><th>行数</th><th>総時間 ms</th><th>最長間隔 ms</th></tr>{table}</table>
<p>最長間隔は計算開始から最初の再開、または連続する再開の間の最大値。画面の更新間隔は未計測。初回を除き、中央の値で比べよう。最後の1回だけで判断するとどうなる？</p></section>''')
print(len(rows),'units,',4*len(rows),'scenes,',len(seen),'lines, 8 recorded trials')

# Keep the specialist course inventory consumed by the introductory guide reproducible.
catalog=dict(version=1,id='parallel',title='プラとモコの並列プログラミング講座',
             summary='ブラウザで仕事の分け方と計算方式を比較する',legacyName='parallel',lessons=[])
def write_json(file,value):
    file.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
terms=[line.split('\t') for line in (story/'diagram-terms.tsv').read_text().splitlines()]
assert len(terms)==len(rows)
catalog['extras']=[dict(label='実験シート',href='sheet.html'),dict(label='システム実験室',href='systems.html')]
catalog['externalGlossary']=True
for n,(title,goal,act,q,rubric,device,requires,focus) in enumerate(rows,1):
    unit=f'{n:02}'
    ident=f'parallel-{unit}'
    source=f'lessons/{ident}.k4.yml'
    presentation=f'lessons/{ident}.presentation.json'
    book=json.loads((target/f'{unit}.k4.yml').read_text())
    for asset in book['assets'].values():
        if asset['kind']=='image':
            fig=asset['file']
            asset['file']='figures/'+fig
            shutil.copyfile(target/fig,story/'lessons/figures'/fig)
    for scene in book['scenes'].values():
        for action in scene:
            for key,value in action.items():
                if key.endswith('.say') and isinstance(value['text'],str):
                    value['text']=value['text'].replace('練習作品を開いて、','').replace('緑の旗を押すよ','「実習スタート」を送るよ').replace('緑の旗を押して','「実習スタート」を送って').replace('緑の旗で','スタートで')
    book['scenes']['practice'].insert(5,{'Pura.say':dict(anchor='try-'+unit,point={'block':'puraSend'},text='右上の「ステージ」に切り替えて、左上の「実習スタートを送る」ブロックをクリックしてください。'+('結果の数は、右上の「変数」に切り替えると見られますよ。' if n>1 else ''),styles=['pura'],waitFor='advance')})
    write_json(story/source,book)
    write_json(story/presentation,dict(version=1,id=ident,title=title,goal=goal,
        requires=requires,focus=focus,sequence=dialogue[n-2][3:6] if n>1 else ['Aの一歩','Bの一歩','同時に見える'],term=terms[n-1][0],definition=terms[n-1][1],part=parts[(n-1)//5],practice=act.replace('緑の旗','実習スタート'),question=q,rubric=rubric,device=device,
        project=f'talk-lessons/{ident}.sb3',page=f'talk-lessons/{unit}.html'))
    catalog['lessons'].append(dict(id=ident,topic=title,source=source,presentation=presentation))
write_json(story/'course.json',catalog)
