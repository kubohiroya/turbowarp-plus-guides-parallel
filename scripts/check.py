from pathlib import Path
import os
from verify import verify
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parents[1]/'docs'
verify(out)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    page=b.new_page()
    for w in [320,768,1280]:
        page.set_viewport_size({'width':w,'height':800})
        for file in out.rglob('*.html'):
            page.goto(file.as_uri())
            if file.stem.isnumeric():
                assert page.locator('.answer').count()==1
                page.locator('.answer summary').click()
                assert page.locator('.answer[open]').count()==1
                assert 'project_url=' in page.locator('a.action').get_attribute('href')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(file,w)
            assert page.evaluate('[...document.images].every(i=>i.naturalWidth>0)')
            for link in page.locator("a").all():
                url=link.get_attribute("href")
                if url.startswith("https:"):continue
                path,_,fragment=url.partition('#')
                dest=file.parent/path if path else file
                assert dest.is_file(),url
                if fragment: assert f'id="{fragment}"' in dest.read_text(),(file,url)
        page.goto((out/'learning-path.html').as_uri())
        assert page.locator('article').count()==15
        page.locator('article summary').first.click()
        assert page.locator('details[open]').count()==1
        page.goto((out/'sheet.html').as_uri())
        assert page.locator('textarea').count()==9
    print('OK',b.version,'SB3 structure, links and layouts')
    b.close()
