from pathlib import Path
import os, json
from zipfile import ZipFile
from verify import verify
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'docs'
verify(out)
def check_path(page):
    # 前編・中編・後編は5単元ずつ、応用編は5単元。
    for part, units in enumerate([5, 5, 5, 5], 1):
        assert page.locator(f'nav a[href="#p{part}"]').count() == 1
        assert page.locator(f'#p{part} article').count() == units
    cards = page.locator('article').evaluate_all("""articles => articles.map(card => ({
        link: card.querySelector('h3 a').getAttribute('href'),
        labels: [...card.querySelectorAll('dt')].map(node => node.textContent),
        values: [...card.querySelectorAll('dd')].map(node => node.textContent),
        check: card.querySelector('details').textContent,
        lab: card.querySelector('dl + a').getAttribute('href')
    }))""")
    assert len(cards) == 20
    for n, card in enumerate(cards, 1):
        unit = f'{n:02}'
        m = json.loads((out / f'talk-lessons/parallel-{unit}.json').read_text())
        assert card['link'] == 'talk-lessons/index.html#chapter-' + unit
        assert card['lab'] == f'talk-lessons/{unit}.html'
        assert card['labels'] == ['前提知識', '目標', '注目するブロックと設定', '操作', '問い', '端末条件']
        assert card['values'][:-1] == [m[k] for k in ('requires', 'goal', 'focus', 'practice', 'question')]
        assert m['rubric'] in card['check']
        expected = {1: '標準ブロック', 2: 'メインスレッド', 3: 'メインスレッド', 16: 'メインスレッド', 17: 'WebAssembly', 19: 'WebAssembly', 20: 'WebAssembly',
                    11: 'WebAssembly', 13: 'WebGPU', 14: 'WebGPU'}.get(n, 'Web Worker')
        assert expected in card['values'][-1], unit

# 操作を頼む台詞は実在のブロックを指し、直後の台詞が結果の図を見せる。
guide=json.loads((root/'story/guide.json').read_text())
for ident,steps in guide.items():
    book=json.loads((root/f'story/lessons/{ident}.k4.yml').read_text())
    says=[v for a in book['scenes']['practice'] for k,v in a.items() if k.endswith('.say')]
    with ZipFile(out/f'talk-lessons/{ident}.sb3') as z:
        blocks={k:b for t in json.loads(z.read('project.json'))['targets'] for k,b in t['blocks'].items()}
    for i,step in enumerate(steps,1):
        at=next(n for n,v in enumerate(says) if v['anchor']==f'{ident}-guide-{i}-ask')
        ask,result=says[at:at+2]
        assert (ask['text'],result['text'])==(step['ask'],step['see']),ident
        if isinstance(ask['point'],dict):assert blocks[ask['point']['block']]['opcode']==step['point']['block'],ident
        svg=(root/'story/lessons'/book['assets'][result['figure']['asset']]['file']).read_text()
        assert f"<title>{step['figure']['title']}</title>" in svg,(ident,'npm run figures:guide')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    page=b.new_page()
    for w in [320,768,1280]:
        page.set_viewport_size({'width':w,'height':800})
        for file in out.rglob('*.html'):
            page.goto(file.as_uri())
            if file==out/'talk-lessons/index.html':
                assert page.locator('.di-card').count()==20
                assert page.locator('a[data-project]').count()==20
                for mode in range(4):
                    page.locator(f'button[data-category="{mode}"]').click()
                    page.locator(".di-card").first.scroll_into_view_if_needed()
                    page.locator('.di-card img').first.wait_for(state='attached')
                    page.wait_for_function('document.querySelector(".di-card img")?.naturalWidth > 0')
                page.get_by_role('searchbox').fill('WebAssembly')
                assert page.locator('.di-card:visible').count()==1
                page.get_by_role('searchbox').fill('')
            if file.stem.isnumeric():
                assert page.locator('.answer').count()==1
                page.locator('.answer summary').click()
                assert page.locator('.answer[open]').count()==1
                assert 'project_url=' in page.locator('a.action').get_attribute('href')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(file,w)
            assert page.wait_for_function('[...document.images].every(i=>i.naturalWidth>0)',timeout=5000)
            for link in page.locator("a").all():
                url=link.get_attribute("href")
                if url.startswith("https:"):continue
                path,_,fragment=url.partition('#')
                dest=file.parent/path if path else file
                assert dest.is_file(),url
                if fragment: assert f'id="{fragment}"' in dest.read_text(),(file,url)
        page.goto((out/'learning-path.html').as_uri())
        check_path(page)
        page.locator('article summary').first.click()
        assert page.locator('details[open]').count()==1
        page.goto((out/'sheet.html').as_uri())
        assert page.locator('textarea').count()==9
    print('OK',b.version,'SB3 structure, links and layouts')
    b.close()
