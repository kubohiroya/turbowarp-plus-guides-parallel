"""Validate the generated projects and references without executing arbitrary SB3 code."""
from pathlib import Path
from zipfile import ZipFile
import base64, hashlib, json
from labs import EXT, PREFIX
from photo_lab import URLS
from reduce_lab import URLS as REDUCE_URLS
from heat_lab import URLS as HEAT_URLS

def verify(out):
    folder=out/'talk-lessons'
    lock=(folder/'extension.sha256').read_text().strip()
    assert len(list(folder.glob('parallel-*.sb3')))==20
    work=out/'work'
    manifest=json.loads((work/'dsl-build-manifest.json').read_text())
    artifacts={item['filename']:item for item in manifest['artifacts']}
    assert len(artifacts)==len(manifest['artifacts'])==20
    assert set(artifacts)=={p.name for p in work.glob('*.sb3')}
    for n in range(1,21):
        unit=f'{n:02}'
        # Exercise the template's output contract without importing its private tests.
        filename=f'parallel-{unit}-4.0.sb3'
        record=artifacts[filename]
        assert record['sections']==4
        assert hashlib.sha256((work/filename).read_bytes()).hexdigest()==record['sha256']
        with ZipFile(work/filename) as chat:
            assert 'tw-plus/workspace.json' in chat.namelist()
            project=json.loads(chat.read('project.json'))
            assert {'Pura','Moko'} <= {t['name'] for t in project['targets']}
            marker=' // _twconfig_'
            chat_config=next(json.loads(line[:-len(marker)])['plusPresentation']
                             for c in project['targets'][0]['comments'].values()
                             for line in c['text'].splitlines() if line.endswith(marker))
            assert chat_config['guideAutoPopout'] is True
            practice=chat_config['guidePractices']['parallel-'+unit]
            target=next(t for t in project['targets'][1:] if t['name']==practice['name'])
            assert target['blocks'][practice['prefix']+'puraSend']['opcode']=='event_broadcast'
            runtime=next(e for e in project['turboWarpPlus']['extensions'] if e['id']=='kubohiroyakamishibai4')
            assert runtime['sha256']==manifest['app']['runtimeSha256']
            blocks=[b for t in project['targets'][1:] for b in t['blocks'].values()]
            assert any(b['opcode']=='event_broadcast' for b in blocks)
            assert any(b['opcode']=='event_whenbroadcastreceived' for b in blocks)
        lesson=json.loads((folder/f'{unit}.k4.yml').read_text())
        assert lesson['kamishibai']=='4.0'
        assert (folder/lesson['assets']['schedule']['file']).is_file()
        assert len(lesson['scenes'])==4
        for scene in lesson['scenes'].values():
            assert any(list(a)[0].endswith('.say') for a in scene)
        with ZipFile(folder/f'parallel-{unit}.sb3') as z:
            data=json.loads(z.read('project.json'))
            for t in data['targets']:
                for costume in t['costumes']:
                    assert hashlib.md5(z.read(costume['md5ext'])).hexdigest()==costume['assetId']
                scripts=t['blocks']
                reached=set()
                def visit(key,parent=None):
                    assert key not in reached,(n,key)
                    reached.add(key)
                    block=scripts[key]
                    assert block['parent']==parent and block['topLevel']==(parent is None)
                    if block['next']:visit(block['next'],key)
                    for val in block['inputs'].values():
                        for ref in val[1:]:
                            if isinstance(ref,str):visit(ref,key)
                for key,block in scripts.items():
                    if block['topLevel']:visit(key)
                assert reached==set(scripts)
        for ext in (EXT,*URLS):
            assert project.get('extensionURLs',{}).get(ext)==data.get('extensionURLs',{}).get(ext)
        if n==1:
            assert len(data['targets'])==3 and not data['extensions']
            for sprite in data['targets'][1:]:
                assert sprite['blocks']['wait']['opcode']=='control_wait'
            continue
        if n>15:
            used={b['opcode'].split('_')[0] for t in data['targets'] for b in t['blocks'].values()}&set(URLS)
            assert set(data['extensions'])==used and len(data['extensions'])=={16:1,17:3,18:5,19:2,20:3}[n]
            assert data['extensionURLs']=={id:{19:REDUCE_URLS,20:HEAT_URLS}.get(n,URLS)[id] for id in data['extensions']}
            continue
        assert data['extensions']==[EXT]
        url=data['extensionURLs'][EXT]
        assert url.startswith(PREFIX)
        bundle=base64.b64decode(url[len(PREFIX):],validate=True)
        assert hashlib.sha256(bundle).hexdigest()==lock
        blocks=data['targets'][0]['blocks']
        modes=[]
        for b in blocks.values():
            code=b['opcode']
            if code.startswith(EXT+'_'):
                assert code[len(EXT)+1:].encode() in bundle
            if code==EXT+'_submit':
                modes.append(b['inputs']['MODE'][1][1])
                assert set(b['inputs'])==set('SIZE ITER FROM TO MODE COUNT ROWS SEND'.split())
            if code==EXT+'_metric':
                assert b['inputs']['FIELD'][1][1].encode() in bundle
        assert modes[0]=='main' and len(modes)>1
        if n in (6,7,8):assert any(b['opcode']==EXT+'_panel' for b in blocks.values())
        if n==11:assert 'wasm-dynamic' in modes
        if n in (13,14):assert 'gpu' in modes
