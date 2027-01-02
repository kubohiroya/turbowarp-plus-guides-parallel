"""Build the exercise that steps through a table of warmth until it settles."""
from photo_lab import ARRAYS,COMPUTE,FUNCTIONS,Script,Text,picture,save
from reduce_lab import NUMBER,operator

# Ending when the cells settle needs Compute 0.11.0 or later.
URLS={id:f'https://cdn.jsdelivr.net/npm/@kubohiroya/{file}' for id,file in {
    ARRAYS:'turbowarp-arrays@0.1.1/dist/turbowarp-arrays.js',
    COMPUTE:'turbowarp-compute@0.11.0/dist/compute.js',
    FUNCTIONS:'turbowarp-named-functions@0.32.0/dist/turbowarp-named-functions.js'
}.items()}
SIZE=64

def settle_heat(target,n,title):
    give=lambda value:(FUNCTIONS+'_returnValue',{'VALUE':value})
    wait=lambda opcode,**inputs:(FUNCTIONS+'_awaitResult',{'PROMISE':(f'{COMPUTE}_{opcode}',dict(inputs,ARGS=Text('{}'),ENGINE={'engines':'wasm'}))})
    buffer=lambda name:(COMPUTE+'_bufferArray',{'BUFFER':Text(name)})
    near=lambda right,down:(COMPUTE+'_neighbor',{'RIGHT':right,'DOWN':down})
    s=Script()
    s.run('event_whenflagclicked')
    for name in ['進めた回数','真ん中の温度','理由']:s.put(name)
    s.put('板',picture('filled',ROWS=SIZE,COLUMNS=SIZE,TYPE={'types':'f64'},VALUE=0))
    # 1 degree and 1000 steps are both too rough: finding out why is the exercise.
    s.put('計算',wait('promiseSettle',FUNCTION=Text('heat'),ITEMS='板',TIMES=1000,BACK={'backs':'previous'},WITHIN=1,
                      AROUND=1,EDGE={'edges':'zero'},BUFFER=Text('熱')))
    s.put('進めた回数',(COMPUTE+'_taskInfo',{'INFO':{'taskInfo':'steps'},'TASK':(COMPUTE+'_lastTask',{})}))
    s.put('理由',(FUNCTIONS+'_lastError',{}))
    s.put('板',buffer('熱'))
    s.put('計算',wait('promiseInto',FUNCTION=Text('paint'),ITEMS=SIZE*SIZE*4,BUFFER=Text('色')))
    s.put('絵',picture('convert',ARRAY=buffer('色'),TYPE={'types':'color'}))
    s.run(f'{ARRAYS}_reshape',{'ARRAY':'絵','ROWS':SIZE,'COLUMNS':SIZE})
    s.run(f'{ARRAYS}_show',{'PICTURE':'絵','TOP':0})
    s.put('真ん中の温度',picture('at',ARRAY='板',ROW=SIZE//2,COLUMN=SIZE//2))
    use=s.define('heat','1つのマスの、次の温度',{'温度':'number','番号':'number'},NUMBER,2250)
    s.run('control_if',{'CONDITION':('operator_lt',{'OPERAND1':use('番号'),'OPERAND2':SIZE}),'SUBSTACK':[give(100)]})
    s.run(*give(operator('divide',operator('add',operator('add',near(1,0),near(-1,0)),operator('add',near(0,1),near(0,-1))),4)))
    use=s.define('paint','温度を、色の数に変える',{'番号':'number'},NUMBER,2900)
    warmth=lambda:operator('multiply',picture('item',ARRAY='板',INDEX=('operator_mathop',{'NUM':operator('divide',use('番号'),4)},{'OPERATOR':'floor'})),2.55)
    for channel,value in [(0,warmth()),(1,40),(3,255)]:
        s.run('control_if',{'CONDITION':('operator_equals',{'OPERAND1':('operator_mod',{'NUM1':use('番号'),'NUM2':4}),'OPERAND2':channel}),'SUBSTACK':[give(value)]})
    s.run(*give(operator('subtract',255,warmth())))
    save(target,n,title,s,['進めた回数','真ん中の温度','理由'],[ARRAYS,COMPUTE,FUNCTIONS],urls=URLS,photo=False,note='板の熱が落ち着くまで計算する')

heat_labs={20:settle_heat}
