"""Two scheduled increments and a retried request, shown as ordinary Scratch blocks."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from labs import panel

root=Path(__file__).resolve().parents[1]/'docs/systems'
blocks={}
variables={k:[k,0] for k in ['実験','受付数','Aの控え','Bの控え','受理済み']}
lists={'events':['操作と受付数',[]]}
def block(op,fields=None,**args):
    key = 'b'+str(len(blocks))
    slots = {}
    blocks[key] = dict(opcode=op,inputs=slots,fields=fields or {},parent=None,next=None,shadow=False,topLevel=False)
    for name,v in args.items():
        if isinstance(v,tuple):
            child, = v
            blocks[child]['parent'] = key
            slots[name] = [2,child] if name.startswith('SUBSTACK') or name in ('CONDITION','OPERAND') else [3,child,[10,'']]
        elif v in variables:
            slots[name] = [3,[12,v,v],[10,'']]
        else:
            slots[name] = [1,[4 if isinstance(v,int) else 10,str(v)]]
    return (key,)


def chain(*nodes):
    for (a,),(b,) in zip(nodes,nodes[1:]):
        blocks[a]['next'] = b
        blocks[b]['parent'] = a
    return nodes[0]


def put(k,v):
    return block('data_setvariableto',{'VARIABLE':[k,k]},VALUE=v)


def compare(op,x,y):
    return block('operator_'+op,OPERAND1=x,OPERAND2=y)


def script(x,*nodes):
    blocks[chain(*nodes)[0]].update(topLevel=True,x=x,y=30)


def field(k):
    return {'LIST':[lists[k][0],k]}

def item(k,i):
    return block('data_itemoflist',field(k),INDEX=i)

def inc(k,v=1):
    return block('data_changevariableby',{'VARIABLE':[k,k]},VALUE=v)

def add(k,v):
    return block('data_addtolist',field(k),ITEM=v)

def record(action):
    return add('events',block('operator_join',STRING1=action+' → ',STRING2='受付数'))

def reset(name):
    return [put('実験',name),*[put(k,0) for k in list(variables)[1:]],
            block('data_deletealloflist',field('events'))]

script(20,block('event_whenflagclicked'),*reset('数字1〜4で開始'))
for key,name,order in [('1','競合','ABAB'),('2','排他','AABB')]:
    commands=[]
    for i,p in enumerate(order):
        k=p+'の控え'
        if p not in order[:i]:
            commands.extend([put(k,'受付数'),record(p+' 読む')])
        else:
            commands.extend([put('受付数',block('operator_add',NUM1=k,NUM2=1)),record(p+' 書く')])
    script(int(key)*490,block('event_whenkeypressed',{'KEY_OPTION':[key,None]}),*reset(name),*commands)
for key,name in [('3','再送'),('4','重複排除')]:
    retry=[inc('受付数'),record('再送分を加算')]
    if key=='4':
        retry=[block('control_if_else',CONDITION=compare('equals','受理済み','R1'),
                    SUBSTACK=record('同じIDを確認'),SUBSTACK2=chain(*retry))]
    script(int(key)*490,block('event_whenkeypressed',{'KEY_OPTION':[key,None]}),
           *reset(name),inc('受付数'),put('受理済み','R1'),record('R1を受理'),
           record('応答消失'),record('R1を再送'),*retry,record('応答到着'))
svg="""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360">
<rect width="480" height="360" fill="#153d49"/>
<g fill="white" font-size="16" font-family="sans-serif">
<text x="12" y="29">上映会の受付　数字キーで実験</text>
<text x="14" y="120">別の2人を受付　1 競合 ／ 2 排他</text>
<text x="14" y="165">同じ1人を受付　3 再送 ／ 4 重複排除</text>
<text x="14" y="225">各回の初期値は0。矢印の右は操作後の受付数。</text>
<text x="14" y="265">数と記録は、メニューの「パネル」→「変数一覧」で見る。</text>
</g></svg>""".encode()
asset = hashlib.md5(svg,usedforsecurity=False).hexdigest()
stage = dict(isStage=True,name='Stage',variables=variables,lists=lists,broadcasts={},blocks=blocks,
             comments={},currentCostume=0,sounds=[],volume=100,layerOrder=0,tempo=60,
             videoTransparency=50,videoState='off',textToSpeechLanguage=None,
             costumes=[dict(name='受付',dataFormat='svg',assetId=asset,md5ext=asset+'.svg',
                            bitmapResolution=1,rotationCenterX=240,rotationCenterY=180)])
monitors = [dict(id=k,mode='default',opcode='data_variable',params={'VARIABLE':k},
                 spriteName=None,value=variables[k][1],width=0,height=0,x=12,y=43+i*31,visible=False,
                 sliderMin=0,sliderMax=100,isDiscrete=True) for i,k in enumerate(variables)]
for i,(key,(title,values)) in enumerate((k,lists[k]) for k in ['events']):
    monitors.append(dict(id=key,mode='list',opcode='data_listcontents',params={'LIST':title},
                         spriteName=None,value=values,width=242,height=188,x=223,y=48,visible=False))
project = dict(targets=[stage],monitors=monitors,extensions=[],
               meta=dict(semver='3.0.0',vm='0.2.0',agent='TurboWarp Plus Guides'))
with ZipFile(root/'counter.sb3','w') as z:
    z.writestr(ZipInfo('project.json'),json.dumps(project,ensure_ascii=False).encode())
    z.writestr(ZipInfo(asset+'.svg'),svg)
    name,data=panel(monitors)
    z.writestr(ZipInfo(name),data)
