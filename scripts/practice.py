"""Generate a deterministic Scratch 3 project requiring no extensions."""
from hashlib import md5
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

def project(path):
    with ZipFile(path, 'w') as z:
        def put(name, data):
            z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)

        def target(index, name, svg, x, y):
            data = svg.encode()
            key = md5(data).hexdigest()
            put(key+'.svg', data)
            costume = dict(assetId=key, name=name, bitmapResolution=1, md5ext=key+'.svg',
                           dataFormat='svg', rotationCenterX=x, rotationCenterY=y)
            return dict(isStage=index == 0, name=name, variables={}, lists={}, broadcasts={},
                        blocks={}, comments={}, currentCostume=0, costumes=[costume],
                        sounds=[], volume=100, layerOrder=index)

        stage = target(0, 'Stage', '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360"><rect width="480" height="360" fill="#f3f7ff"/><path d="M40 120H440M40 240H440M420 65V295" stroke="#738aa3" stroke-width="3"/></svg>', 240, 180)
        stage.update(tempo=60, videoTransparency=50, videoState='on', textToSpeechLanguage=None)
        targets = [stage]
        def num(value):
            return [1, [4, str(value)]]

        def block(opcode, parent, nxt, **inputs):
            b = dict(opcode=opcode, next=nxt, parent=parent, inputs=inputs, fields={}, shadow=False, topLevel=parent is None)
            if not parent:
                b.update(x=48, y=52)
            return b

        for n, letter, color, y in [(1,'A','#285db1',60),(2,'B','#08685c',-60)]:
            sprite = target(n, letter, f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48"><circle cx="24" cy="24" r="23" fill="{color}"/><text x="24" y="33" font-size="26" text-anchor="middle" font-family="sans-serif" fill="white">{letter}</text></svg>',24,24)
            sprite.update(visible=True, x=-180, y=y, size=100, direction=90, draggable=False, rotationStyle="all around")
            sprite['blocks'] = {
                'flag': block('event_whenflagclicked', None, 'home'),
                'home': block('motion_gotoxy','flag','loop',X=num(-180),Y=num(y)),
                'loop': block('control_repeat','home',None,TIMES=[1,[6,'12']],SUBSTACK=[2,'wait']),
                'wait': block('control_wait','loop','step',DURATION=[1,[5,'0.2']]),
                'step': block('motion_changexby','wait',None,DX=num(30))}
            targets.append(sprite)
        put('project.json', json.dumps(dict(targets=targets, monitors=[], extensions=[], meta=dict(semver='3.0.0',vm='0.2.0',agent='parallel-01'))))
