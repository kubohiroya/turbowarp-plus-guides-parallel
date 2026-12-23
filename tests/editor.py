"""Open the published works in the published Editor, over the real network.

TurboWarp Plus never asks about an official extension unless its version was revoked, so every
work here must open by itself. A review screen, or anything else that holds a work back, fails.
"""
from urllib.parse import quote
from playwright.sync_api import sync_playwright

site='https://kubohiroya.github.io/'
folder=site+'turbowarp-plus-guides-parallel/'
works=['talk-lessons/parallel-%02d.sb3'%n for n in range(2,16)]+['work/parallel-%02d-4.0.sb3'%n for n in range(2,16)]
loaded="()=>window.vm?.extensionManager?.isExtensionLoaded('kubohiroyaparallel')"

failed=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
    for name in works:
        page=browser.new_page(locale='ja-JP',viewport={'width':1440,'height':900})
        page.goto(site+'turbowarp-plus-editor/editor.html?lang=ja&screen=editor&project_url='+quote(folder+name,safe=''),
                  wait_until='domcontentloaded',timeout=90000)
        try:
            page.wait_for_function(loaded,timeout=60000)
            print('opens',name,flush=True)
        except Exception:
            asks=page.get_by_role('button',name='すべて有効にして実行').count()>0
            print('ASKS' if asks else 'FAILS',name,'' if asks else page.locator('body').inner_text()[:300],flush=True)
            failed.append(name)
        page.close()
    browser.close()
assert not failed,failed
print('All',len(works),'works open without a question')
