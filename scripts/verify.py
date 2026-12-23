"""Validate the generated projects and references without executing arbitrary SB3 code."""
from pathlib import Path
from zipfile import ZipFile
import base64, hashlib, json
from labs import EXT, PREFIX

def verify(out):
    folder=out/'talk-lessons'
    lock=(folder/'extension.sha256').read_text().strip()
    assert len(list(folder.glob('parallel-*.sb3')))==15
    for n in range(1,16):
        unit=f'{n:02}'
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
        if n==1:
            assert len(data['targets'])==3 and not data['extensions']
            for sprite in data['targets'][1:]:
                assert sprite['blocks']['wait']['opcode']=='control_wait'
            continue
        assert data['extensions']==[EXT]
        url=data['extensionURLs'][EXT]
        assert url.startswith(PREFIX)
        bundle=base64.b64decode(url[len(PREFIX):],validate=True)
        assert hashlib.sha256(bundle).hexdigest()==lock
        assert b'// Unsandboxed: required' in bundle[:1024]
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
        if n in (6,7,8):assert any(b['opcode']==EXT+'_inspect' for b in blocks.values())
        if n==11:assert 'wasm-dynamic' in modes
        if n in (13,14):assert 'gpu' in modes
