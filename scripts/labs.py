"""Build editable stage scripts with the pinned Parallel extension."""
import base64
import hashlib
import json
from zipfile import ZipFile, ZipInfo, ZIP_STORED

EXT='kubohiroyaparallel'
PREFIX='data:application/javascript;base64,'
def bundle(target, path):
    if path:
        # Embed the file npm publishes as it is: the Editor opens a project without a question
        # only when its extension matches an official release byte for byte.
        raw=path.read_text()
        assert '// ID: '+EXT+'\n' in raw
        assert all(field in raw for field in ['gpuUpload','wasmInit','panel','firstMismatch'])
        url=PREFIX+base64.b64encode(raw.encode()).decode()
    else:
        with ZipFile(target/'parallel-02.sb3') as z:
            url=json.loads(z.read('project.json'))['extensionURLs'][EXT]
    code=base64.b64decode(url.removeprefix(PREFIX),validate=True)
    sha=hashlib.sha256(code).hexdigest()
    lock=target/'extension.sha256'
    if path:
        lock.write_text(sha+'\n')
    assert lock.read_text().strip()==sha
    return url

def panel(monitors):
    """Show the variables in Plus Editor's variable panel, which leaves the stage uncovered."""
    chosen=[dict(sprite=m['spriteName'],id=m['id']) for m in monitors]
    state=dict(version=1,savedAt=0,slices=dict(variablePanel=dict(variables=chosen,open=True)))
    return 'tw-plus/workspace.json',json.dumps(state,ensure_ascii=False).encode()

def lab(target,n,title,url):
    size={2:400,3:256,6:81,8:800,10:81,13:257,14:128}.get(n,320)
    iterations={2:1024,8:128}.get(n,512)
    schedule={
      2:['main'],3:['yield'],4:['dynamic'],5:['cancel','dynamic'],
      6:['static'],7:['static'],8:['static','dynamic'],9:['copy','dynamic'],
      10:['static'],11:['dynamic','wasm-dynamic'],12:['one','two','dynamic'],
      13:['gpu'],14:['gpu'],15:['static','dynamic']
    }[n]
    backdrop=f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360">
<rect width="480" height="360" fill="#eff5fc"/>
<text x="14" y="26" fill="#123950" font-family="sans-serif" font-size="16">実験 {n:02}　{title}</text>
<text x="14" y="49" font-size="12" font-family="sans-serif" fill="#206c61">緑の旗で開始　／　時間の単位は ms　／　空欄は未計測</text>
</svg>'''.encode()
    asset=hashlib.md5(backdrop).hexdigest()
    blocks={}
    variables={}
    monitors=[]
    lists={}
    previous=None
    def inp(v):
        if isinstance(v,tuple):return [3,v[0],[10,'']]
        return [1,[10 if isinstance(v,str) else 4,str(v)]]
    def add(op,inputs=None,fields=None,parent=None,x=32):
        nonlocal previous
        key='n'+str(len(blocks))
        b=dict(opcode=op,next=None,parent=parent or previous,inputs=inputs or {},
               fields=fields or {},shadow=False,topLevel=False)
        blocks[key]=b
        if parent is None:
            if previous:blocks[previous]['next']=key
            else:b.update(x=x,y=40,topLevel=True)
            previous=key
        return key
    def command(op,**kw):
        return add(EXT+'_'+op,{k:inp(v) for k,v in kw.items()})
    def report(parent,op,**kw):
        return (add(EXT+'_'+op,{k:inp(v) for k,v in kw.items()},parent=parent),)
    def put(name,field=None,value='',op='metric'):
        if name not in variables:
            variables[name]=[name,'']
            monitors.append(dict(id=name,mode='default',opcode='data_variable',
                params={'VARIABLE':name},spriteName=None,value='',width=0,height=0,
                x=10,y=56+23*len(monitors),visible=False,sliderMin=0,sliderMax=100,isDiscrete=True))
        b=add('data_setvariableto',fields={'VARIABLE':[name,name]})
        if field:
            value=report(b,op,ID='last',FIELD=field)
        elif op=='last':
            value=report(b,op)
        elif op=='clock':
            value=(add('sensing_timer',parent=b),)
        blocks[b]['inputs']['VALUE']=inp(value)
    def submit(mode,count=4,send='transfer'):
        command('submit',SIZE=size,ITER=iterations,FROM=0,TO=-1,MODE=mode,COUNT=count,ROWS=10,SEND=send)
    add('event_whenflagclicked')
    submit('main',1)
    command('waitJob',ID='last')
    put('基準 ms','ms')
    if n in (2,3,4):
        put('基準 最大間隔','frame')
    for step in schedule:
        mode={'copy':'dynamic','cancel':'dynamic','one':'dynamic','two':'dynamic'}.get(step,step)
        count=1 if n==4 or step=='one' else 2 if step=='two' else 4
        submit(mode,count,'copy' if step=='copy' else 'transfer')
        if n==5:
            put('取消ID' if step=='cancel' else '再投入ID',op='last')
        if step=='cancel':
            command('abort',ID='last')
        command('waitJob',ID='last')
        if step=='cancel':
            put('取消結果','state')
        else:
            put(step+' ms','ms')
            if n==9:put(step+' 往復計','roundtrip')
    for label,field in [('状態','state'),('理由','error'),('画素一致','match')]:
        put(label,field)
    extra={2:['frame'],3:['frame'],4:['frame'],6:['tasks'],7:['tasks','wait'],8:['tasks','wait'],
           9:['bytes'],11:['compute','wasmInit','wasmCopy'],12:['speedup','efficiency'],13:['mismatch','firstMismatch'],
           14:['mismatch','gpuInit','gpuUpload','gpuCompute','gpuReadback'],15:['tasks','frame']}
    for field in extra.get(n,[]):put(field,field)
    if n==10:
        lists['bands']=['担当行数',[]]
        fields={'LIST':['担当行数','bands']}
        monitors.append(dict(id='bands',mode='list',opcode='data_listcontents',params={'LIST':'担当行数'},
                             spriteName=None,value=[],width=130,height=120,x=10,y=220,visible=False))
        add('data_deletealloflist',fields=fields)
        put('行の合計',value=0)
        for i in [4,2,3,1]:
            b=add('data_addtolist',fields=fields)
            sub=add('operator_subtract',parent=b)
            blocks[sub]['inputs']={k:inp(report(sub,'task',ID='last',TASK=i,FIELD=f))
                                   for k,f in [('NUM1','end'),('NUM2','start')]}
            blocks[b]['inputs']['ITEM']=inp((sub,))
            change=add('data_changevariableby',fields={'VARIABLE':['行の合計','行の合計']})
            item=add('data_itemoflist',inputs={'INDEX':inp('last')},fields=fields,parent=change)
            blocks[change]['inputs']['VALUE']=[3,item,[4,'1']]
    command('panel' if n in (6,7,8) else 'show',ID='last')
    previous=None
    if n in (2,3,4):
        add('event_whenflagclicked',x=1250)
        add('sensing_resettimer')
        loop=add('control_forever')
        put('時計 秒',op='clock')
        blocks[loop]['inputs']={'SUBSTACK':[2,previous]}
        blocks[loop]['next']=None
        previous=None
    # Clear the monitors before every green flag, including failed runs.
    first=blocks['n0']['next']
    previous='n0'
    for name in variables:
        if name!='時計 秒':put(name)
    blocks[previous]['next']=first
    blocks[first]['parent']=previous
    costume=dict(assetId=asset,name='実験',bitmapResolution=1,md5ext=asset+'.svg',
                 dataFormat='svg',rotationCenterX=240,rotationCenterY=180)
    stage=dict(isStage=True,name='Stage',variables=variables,lists=lists,broadcasts={},blocks=blocks,
               comments={},currentCostume=0,costumes=[costume],sounds=[],volume=100,layerOrder=0,
               tempo=60,videoTransparency=50,videoState='on',textToSpeechLanguage=None)
    doc=dict(targets=[stage],monitors=monitors,extensions=[EXT],extensionURLs={EXT:url},
             meta=dict(semver='3.0.0',vm='0.2.0',agent='parallel-lessons'))
    with ZipFile(target/f'parallel-{n:02}.sb3','w') as z:
        for name,data in [(asset+'.svg',backdrop),('project.json',json.dumps(doc,ensure_ascii=False).encode()),panel(monitors)]:
            z.writestr(ZipInfo(name),data,compress_type=ZIP_STORED)
