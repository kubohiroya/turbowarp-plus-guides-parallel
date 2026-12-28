"""Run the lesson and check the counter in the published Editor.
LOCALE=en checks the English page and project."""
import http.server
import os
import threading
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright, expect

LOCALE=os.environ.get('LOCALE','ja')
EN={'最後まで':'To the end','1手進む':'1 step','＝ 0':'= 0','5回':'Page faults: 5','3回':'Page faults: 3','B 3':'B 3','B 1':'B 1',
    '記録 1人':'recorded: 1','記録 2人':'recorded: 2','191999527 と 191999527（一致）':'191999527 and 191999527 (same)',
    '最終受付 2人':'received in the end: 2','最終受付 1人':'received in the end: 1','成否不明':'not known','受付数':'count',
    '再送分を加算 → 2':'add for the repeat → 2','同じIDを確認 → 1':'same ID found → 1'}
t=(lambda s:EN.get(s,s)) if LOCALE=='en' else (lambda s:s)
docs='docs/' if LOCALE=='ja' else 'docs/'+LOCALE+'/'

server=http.server.ThreadingHTTPServer(('127.0.0.1',0),http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(locale='en-US' if LOCALE=='en' else 'ja-JP')
    for width in (320,1366):
        page.set_viewport_size({'width':width,'height':850})
        page.goto('http://127.0.0.1:%d/%ssystems.html' % (server.server_port,docs))
        def finish(name,text):
            page.locator('#'+name).get_by_text(t('最後まで'),exact=True).click()
            expect(page.locator('#'+name+' output')).to_contain_text(t(text))
        page.select_option('#initial','15')
        page.locator('#cpu').get_by_text(t('1手進む')).click()
        expect(page.locator('#cpu tbody tr')).to_have_count(1)
        finish('cpu','＝ 0')
        finish('cache','4.33')
        page.select_option('#slots','4')
        finish('cache','3.50')
        finish('paging','5回')
        page.select_option('#frames','3')
        finish('paging','3回')
        finish('scheduler','B 3')
        page.select_option('#quantum','1')
        finish('scheduler','B 1')
        finish('sync','記録 1人')
        page.check('#lock')
        finish('sync','記録 2人')
        page.click('#measure')
        expect(page.locator('#times')).to_contain_text(t('191999527 と 191999527（一致）'),timeout=20000)
        print(width,page.locator('#times').inner_text(),flush=True)
        finish('net','最終受付 2人')
        page.click('#keep')
        page.check('#dedup')
        finish('net','最終受付 1人')
        page.click('#keep')
        expect(page.locator('#records li')).to_have_count(2)
        page.select_option('#fault','offline')
        finish('net','成否不明')
        assert page.evaluate('document.documentElement.scrollWidth')<=width
        page.click('#clear')
        expect(page.locator('#records li')).to_have_count(0)
    editor=page.locator('a.go').get_attribute('href')
    url=unquote(editor.split('project_url=')[1])
    page.route(url+'*',lambda r:r.fulfill(path=Path(docs+'systems/counter.sb3').resolve(),content_type='application/octet-stream'))
    page.goto(editor,wait_until='domcontentloaded',timeout=90000)
    page.wait_for_function("()=>window.vm?.runtime?.getTargetForStage()?.variables.events",timeout=90000)
    page.evaluate('window.vm.greenFlag()')
    idle='()=>!window.vm.runtime.threads.some(t=>!t.updateMonitor)'
    page.wait_for_function(idle)
    for key,expected in [('1',1),('2',2),('3',2),('4',1),('1',1)]:
        page.evaluate("key=>{window.vm.runtime.startHats('event_whenkeypressed',{KEY_OPTION:key})}",key)
        page.wait_for_function(idle)
        count,events=page.evaluate("name=>['受付数','events'].map(k=>window.vm.runtime.getTargetForStage().variables[k]).map(v=>(v.id==='受付数'&&v.name!==name)?null:v.value)",t('受付数'))
        print(key,count,events,flush=True)
        assert count==expected and len(events)==(4 if key in '12' else 5)
        if key in '34':
            assert events[3]==t('再送分を加算 → 2' if key=='3' else '同じIDを確認 → 1')
    browser.close()
