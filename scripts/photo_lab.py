"""Build the exercises that read and change a photo as an array of numbers."""
import hashlib
import json
from zipfile import ZipFile, ZipInfo, ZIP_STORED
from labs import panel

ARRAYS,COMPUTE,FUNCTIONS='kubohiroyaarrays','kubohiroyacompute','kubohiroyanamedfunctions'
VALUES,PARALLEL='kubohiroyanamedvalues','kubohiroyaparallel'
# Exact published versions: the Editor opens a project without a question when these are official releases.
# Named Functions 0.30.0 or later needs Compute 0.6.1 and Parallel 0.5.1, or later.
URLS={id:f'https://cdn.jsdelivr.net/npm/@kubohiroya/{file}' for id,file in {
    ARRAYS:'turbowarp-arrays@0.1.1/dist/turbowarp-arrays.js',
    COMPUTE:'turbowarp-compute@0.6.1/dist/compute.js',
    FUNCTIONS:'turbowarp-named-functions@0.31.0/dist/turbowarp-named-functions.js',
    VALUES:'turbowarp-named-values@0.11.1/dist/turbowarp-named-values.js',
    PARALLEL:'turbowarp-parallel@0.5.1/dist/parallel.js'
}.items()}

PHOTO='''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="150" viewBox="0 0 200 150"><rect width="200" height="150" fill="#8fd3ff"/><circle cx="155" cy="35" r="18" fill="#ffd94a"/><path d="M0 105 50 45 95 105Z" fill="#5b7f95"/><path d="M60 110 115 55 175 110Z" fill="#4a6a7e"/><path d="M50 45 62 61 50 66 39 58Z" fill="#ffffff"/><rect y="100" width="200" height="50" fill="#5fae57"/><rect x="28" y="92" width="34" height="28" fill="#c8553d"/><path d="M22 94 45 74 68 94Z" fill="#7a2f1f"/><rect x="40" y="104" width="10" height="16" fill="#3b2314"/></svg>'''

FUNCTION_ICON='data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA0OCA0OCI+PHJlY3QgeD0iNCIgeT0iOCIgd2lkdGg9IjQwIiBoZWlnaHQ9IjMyIiByeD0iNiIgZmlsbD0iIzhBNTVENyIvPjx0ZXh0IHg9IjI0IiB5PSIzMSIgZm9udC1mYW1pbHk9Im1vbm9zcGFjZSIgZm9udC1zaXplPSIxNiIgZm9udC13ZWlnaHQ9ImJvbGQiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiNmZmYiPmYoeCk8L3RleHQ+PC9zdmc+'

# Not the name alone: a costume can have the same name, and translations leave IDs as they are.
variable_id=lambda name:'v-'+name

class Script:
    """Blocks from nested calls: a string names a variable, a tuple is a reporter (opcode, inputs, fields)."""
    def __init__(self):
        self.blocks,self.variables,self.last={}, {}, None

    def value(self,value,parent):
        if isinstance(value,tuple):
            condition=value[0] in ('operator_equals','operator_lt')
            key=self.make(*value,parent=parent)
            return [2,key] if condition else [3,key,[10,'']]
        if isinstance(value,Text):return [1,[10,value]]
        if isinstance(value,str) and value:
            self.variables.setdefault(variable_id(value),[value,''])
            return [3,[12,value,variable_id(value)],[10,'']]
        return [1,[10 if value=='' else 4,str(value)]]

    def make(self,opcode,inputs,fields=None,mutation=None,*,parent=None,shadow=False):
        key='n'+str(len(self.blocks))
        block=self.blocks[key]=dict(opcode=opcode,next=None,parent=parent,inputs={},shadow=shadow,topLevel=False,
                                    fields={k:[v,None] for k,v in (fields or {}).items()})
        if mutation:block['mutation']=dict(tagName='mutation',children=[],blockInfo=mutation)
        for name,value in inputs.items():
            if isinstance(value,dict):
                # A menu of the extension that has the block.
                (menu,chosen),=value.items()
                owner=opcode.split('_')[0]
                block['inputs'][name]=[1,self.make(f'{owner}_menu_{menu}',{},{menu:chosen},parent=key,shadow=True)]
            elif isinstance(value,list):
                # A branch: each item is a command (opcode, inputs).
                last,outer=key,self.last
                for i,command in enumerate(value):
                    made=self.make(*command,parent=last)
                    if i:self.blocks[last]['next']=made
                    else:block['inputs'][name]=[2,made]
                    last=made
                self.last=outer
            else:
                block['inputs'][name]=self.value(value,key)
        return key

    def run(self,opcode,inputs=None,fields=None,mutation=None,y=40):
        key=self.make(opcode,inputs or {},fields,mutation,parent=self.last)
        if self.last:self.blocks[self.last]['next']=key
        else:self.blocks[key].update(topLevel=True,x=32,y=y)
        self.last=key
        return key

    def put(self,name,value=''):
        self.variables.setdefault(variable_id(name),[name,''])
        self.blocks[self.run('data_setvariableto',{'VALUE':value})]['fields']={'VARIABLE':[name,variable_id(name)]}

    def define(self,name,description,arguments,returns,y,mode='instant'):
        """A function hat with its arguments as blocks, and the function for using one of them below it."""
        self.last=None
        info=dict(opcode='defineFunctionWithArguments',blockType='hat',isDynamic=True,isEdgeActivated=False,
            text=' '.join(['[ICON] 関数',name,*(f'[ARG{i}]' for i in range(1,len(arguments)+1)),'を定義する']),
            arguments=dict(ICON=dict(type='image',dataURI=FUNCTION_ICON),**{f'ARG{i}':dict(type='string') for i in range(1,len(arguments)+1)}),
            namedDefinition=dict(name=name,scope='sprite',description=description,returns=returns,exportAs='none',runMode=mode,
                schema=json.dumps(dict(type='object',properties={k:dict(type=v) for k,v in arguments.items()},required=list(arguments)),ensure_ascii=False)))
        hat=self.run(FUNCTIONS+'_defineFunctionWithArguments',mutation=info,y=y)
        use=lambda argument:(FUNCTIONS+'_namedArgument',{},{},dict(opcode='namedArgument',blockType='reporter',isDynamic=True,
            disableMonitor=True,text=argument,arguments={},argumentName=argument))
        for i,argument in enumerate(arguments,1):
            self.blocks[hat]['inputs'][f'ARG{i}']=[1,self.make(*use(argument),parent=hat,shadow=True)]
        return use

class Text(str):
    """Typed text, where a plain string would name a variable."""

picture=lambda opcode,**inputs:(f'{ARRAYS}_{opcode}',inputs)

def read_photo(target,n,title):
    info=lambda name:picture('info',ARRAY='写真')+({'INFO':name},)
    color=lambda name:picture('pixel',PICTURE='写真',X='調べるx',Y='調べるy')+({'CHANNEL':name},)
    results=['行数','列数','長さ','赤','緑','青','不透明度','番号','番号の数','理由']
    s=Script()
    s.run('event_whenflagclicked')
    s.put('調べるx',10)
    s.put('調べるy',10)
    s.put('写真',picture('costume',COSTUME={'costumes':'写真'},WIDTH=200))
    s.put('理由',picture('lastError'))
    s.run(f'{ARRAYS}_show',{'PICTURE':'写真','TOP':0})
    for name,key in [('行数','rows'),('列数','columns'),('長さ','length')]:s.put(name,info(key))
    for name,key in [('赤','red'),('緑','green'),('青','blue'),('不透明度','opacity')]:s.put(name,color(key))
    point=('operator_add',{'NUM1':('operator_multiply',{'NUM1':'調べるy','NUM2':'列数'}),'NUM2':'調べるx'})
    s.put('番号',('operator_multiply',{'NUM1':point,'NUM2':4}))
    s.put('番号の数',picture('item',ARRAY='写真',INDEX='番号'))
    save(target,n,title,s,['調べるx','調べるy',*results],[ARRAYS])

def change_photo(target,n,title):
    color=lambda variable,name:picture('pixel',PICTURE=variable,X=10,Y=10)+({'CHANNEL':name},)
    info=lambda name:(COMPUTE+'_taskInfo',{'INFO':{'taskInfo':name},'TASK':(COMPUTE+'_lastTask',{})})
    s=Script()
    s.run('event_whenflagclicked')
    s.put('写真',picture('costume',COSTUME={'costumes':'写真'},WIDTH=200))
    s.run(COMPUTE+'_startInto',dict(FUNCTION=Text('change'),ITEMS='写真',ARGS=Text('{}'),ENGINE={'engines':'auto'},
                                    BUFFER=Text('結果'),THEN=Text('show')))
    s.put('理由',(COMPUTE+'_lastError',{}))
    use=s.define('change','写真の1つの数を変える',{'数':'number','番号':'number'},'{"type":"number"}',820)
    give=lambda value:(FUNCTIONS+'_returnValue',{'VALUE':value})
    s.run('control_if_else',dict(
        # 4 never matches: finding out why is the exercise.
        CONDITION=('operator_equals',{'OPERAND1':('operator_mod',{'NUM1':use('番号'),'NUM2':4}),'OPERAND2':4}),
        SUBSTACK=[give(use('数'))],
        SUBSTACK2=[give(('operator_add',{'NUM1':('operator_multiply',{'NUM1':use('数'),'NUM2':-1}),'NUM2':255}))]))
    use=s.define('show','計算が終わると呼ばれる',{'result':'string','error':'string','task':'number'},'',1270)
    s.put('理由',use('error'))
    s.put('実行先',info('engine'))
    s.put('計算 ms',info('time'))
    s.put('計算後の写真',picture('convert',ARRAY=(COMPUTE+'_bufferArray',{'BUFFER':Text('結果')}),TYPE={'types':'color'}))
    s.run(f'{ARRAYS}_show',{'PICTURE':'計算後の写真','TOP':0})
    s.put('個数',picture('info',ARRAY='計算後の写真')+({'INFO':'length'},))
    s.put('元の赤',color('写真','red'))
    s.put('計算後の赤',color('計算後の写真','red'))
    s.put('計算後の不透明度',color('計算後の写真','opacity'))
    save(target,n,title,s,['個数','元の赤','計算後の赤','計算後の不透明度','実行先','計算 ms','理由'],[ARRAYS,COMPUTE,FUNCTIONS])

CLOCK='''<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80"><circle cx="40" cy="40" r="37" fill="#ffffff" stroke="#123950" stroke-width="4"/><path d="M40 40V12" stroke="#d6336c" stroke-width="6" stroke-linecap="round"/><circle cx="40" cy="40" r="5" fill="#123950"/></svg>'''

def pass_photo(target,n,title):
    """Blurs what Compute made in a Worker of Parallel, while the hand of a clock keeps turning."""
    color=lambda variable:picture('pixel',PICTURE=variable,X=30,Y=110)+({'CHANNEL':'red'},)
    task=lambda name:(PARALLEL+'_taskInfo',{'TASK':'処理'},{'INFO':name})
    s=Script()
    s.run('event_whenflagclicked')
    s.put('段階',Text('計算中'))
    s.put('写真',picture('costume',COSTUME={'costumes':'写真'},WIDTH=200))
    s.run(COMPUTE+'_startInto',dict(FUNCTION=Text('change'),ITEMS='写真',ARGS=Text('{}'),ENGINE={'engines':'auto'},
                                    BUFFER=Text('結果'),THEN=Text('blur')))
    s.put('理由',(COMPUTE+'_lastError',{}))
    s.last=None
    s.run('event_whenflagclicked',y=740)
    s.put('針が動いた回数',0)
    s.run('control_repeat_until',dict(CONDITION=('operator_equals',{'OPERAND1':'段階','OPERAND2':Text('完了')}),
        SUBSTACK=[('motion_turnright',{'DEGREES':6}),('data_changevariableby',{'VALUE':1},{'VARIABLE':'針が動いた回数'})]))
    for b in s.blocks.values():
        if b['opcode']=='data_changevariableby':b['fields']['VARIABLE'][1]=variable_id(b['fields']['VARIABLE'][0])
    use=s.define('change','写真の1つの数を明るくする',{'数':'number','番号':'number'},'{"type":"number"}',1260)
    give=lambda value:(FUNCTIONS+'_returnValue',{'VALUE':value})
    s.run('control_if_else',dict(
        CONDITION=('operator_equals',{'OPERAND1':('operator_mod',{'NUM1':use('番号'),'NUM2':4}),'OPERAND2':3}),
        SUBSTACK=[give(use('数'))],SUBSTACK2=[give(('operator_add',{'NUM1':use('数'),'NUM2':60}))]))
    s.define('blur','計算が終わると呼ばれる。写真を次の処理に渡す',{'result':'string','error':'string','task':'number'},'',1720,'frames')
    s.put('計算後の写真',picture('convert',ARRAY=(COMPUTE+'_bufferArray',{'BUFFER':Text('結果')}),TYPE={'types':'color'}))
    scope=s.run(VALUES+'_scope',dict(v1=(PARALLEL+'_passArray',{'ARRAY':'計算後の写真'},{'MODE':'move'}),
        SUBSTACK=[(PARALLEL+'_startTask',dict(TASK={'tasks':'parallel/average'},DATA=Text('{"times":3}'),EVENT={'taskEvents':'none'}))]))
    s.blocks[scope]['mutation']=dict(tagName='mutation',children=[],ids='["v1"]',names='["pixels"]')
    s.put('処理',(PARALLEL+'_lastTask',{}))
    s.run(PARALLEL+'_waitTask',{'TASK':'処理'})
    s.put('ぼかした写真',(PARALLEL+'_taskArray',{'TASK':'処理','NAME':Text('pixels')}))
    s.run(f'{ARRAYS}_show',{'PICTURE':'ぼかした写真','TOP':0})
    s.put('ぼかした写真の赤',color('ぼかした写真'))
    s.put('渡した写真の赤',color('計算後の写真'))
    s.put('理由',picture('lastError'))
    s.put('処理 ms',task('time'))
    s.put('段階',Text('完了'))
    save(target,n,title,s,['渡した写真の赤','ぼかした写真の赤','理由','針が動いた回数','処理 ms','段階'],[ARRAYS,COMPUTE,FUNCTIONS,VALUES,PARALLEL],'時計')

def save(target,n,title,s,shown,extensions,sprite=None,urls=URLS,photo=True,note='写真を数にして、画面いっぱいに表示'):
    backdrop=f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360">
<rect width="480" height="360" fill="#eff5fc"/>
<text x="14" y="26" fill="#123950" font-family="sans-serif" font-size="16">実験 {n:02}　{title}</text>
<text x="14" y="49" font-size="12" font-family="sans-serif" fill="#206c61">緑の旗で開始　／　{note}</text>
</svg>'''
    costumes,files=[],[]
    for name,svg,w,h in [('実験',backdrop,480,360),*([(sprite,CLOCK,80,80)] if sprite else []),*([('写真',PHOTO,200,150)] if photo else [])]:
        asset=hashlib.md5(svg.encode()).hexdigest()
        files.append((asset+'.svg',svg.encode()))
        costumes.append(dict(assetId=asset,name=name,bitmapResolution=1,md5ext=asset+'.svg',dataFormat='svg',
                             rotationCenterX=w/2,rotationCenterY=h/2))
    monitors=[dict(id=variable_id(name),mode='default',opcode='data_variable',params={'VARIABLE':name},spriteName=None,value='',
                   width=0,height=0,x=10,y=56+23*i,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True)
              for i,name in enumerate(shown)]
    stage=dict(isStage=True,name='Stage',variables=s.variables,lists={},broadcasts={},blocks=s.blocks,
               comments={},currentCostume=0,costumes=costumes,sounds=[],volume=100,layerOrder=0,
               tempo=60,videoTransparency=50,videoState='on',textToSpeechLanguage=None)
    targets=[stage]
    if sprite:
        # The scripts are in the sprite; its variables stay on the stage, for the panel.
        targets.append({**{k:stage[k] for k in ['lists','broadcasts','comments','currentCostume','sounds','volume']},
            'isStage':False,'name':sprite,'variables':{},'blocks':s.blocks,'costumes':costumes[1:],'layerOrder':1,
            'visible':True,'x':-190,'y':130,'size':100,'direction':90,'draggable':False,'rotationStyle':'all around'})
        stage.update(blocks={},costumes=costumes[:1])
    doc=dict(targets=targets,monitors=monitors,extensions=extensions,extensionURLs={id:urls[id] for id in extensions},
             meta=dict(semver='3.0.0',vm='0.2.0',agent='parallel-lessons'))
    with ZipFile(target/f'parallel-{n:02}.sb3','w') as z:
        for name,data in [*files,('project.json',json.dumps(doc,ensure_ascii=False).encode()),panel(monitors)]:
            z.writestr(ZipInfo(name),data,compress_type=ZIP_STORED)

photo_labs={16:read_photo,17:change_photo,18:pass_photo}
