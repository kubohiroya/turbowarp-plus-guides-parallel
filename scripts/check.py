from pathlib import Path
import os, json, zipfile
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parents[1]/'docs'
with zipfile.ZipFile(out/'talk-lessons/parallel-01.sb3') as z:
    data=json.loads(z.read('project.json'))
    assert len(data['targets'])==3
    for sprite in data['targets'][1:]:
        assert sprite['blocks']['wait']['opcode']=='control_wait'
        assert sprite['costumes'][0]['md5ext'] in z.namelist()
        for block in sprite['blocks'].values():
            for key in ('next','parent'):
                assert not block[key] or block[key] in sprite['blocks']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    page=b.new_page()
    for w in [320,768,1280]:
        page.set_viewport_size({'width':w,'height':800})
        for file in out.rglob('*.html'):
            page.goto(file.as_uri())
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.evaluate('[...document.images].every(i=>i.naturalWidth>0)')
            for link in page.locator("a").all():
                url=link.get_attribute("href")
                if url.startswith("https:"):continue
                path,_,fragment=url.partition('#')
                dest=file.parent/path
                assert dest.exists(),url
                if fragment: assert f'id="{fragment}"' in dest.read_text()
        page.goto((out/'learning-path.html').as_uri())
        assert page.locator('article').count()==15
        page.locator('article summary').first.click()
        assert page.locator('details[open]').count()==1
        page.goto((out/'sheet.html').as_uri())
        assert page.locator('textarea').count()==9
    print('OK',b.version,'SB3 structure, links and layouts')
    b.close()
