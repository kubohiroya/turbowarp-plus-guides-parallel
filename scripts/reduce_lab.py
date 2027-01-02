"""Build the exercise that reduces many results to one value."""
from photo_lab import COMPUTE,FUNCTIONS,Script,Text,save

# Reducing needs Compute 0.10.0 or later. The exercises with the photo keep the versions they were checked with.
URLS={id:f'https://cdn.jsdelivr.net/npm/@kubohiroya/{file}' for id,file in {
    COMPUTE:'turbowarp-compute@0.10.0/dist/compute.js',
    FUNCTIONS:'turbowarp-named-functions@0.32.0/dist/turbowarp-named-functions.js'
}.items()}
NUMBER='{"type":"number"}'

def operator(name,a,b):return ('operator_'+name,{'NUM1':a,'NUM2':b})

def reduce_sticks(target,n,title):
    def reduce(function,items,arguments,combine,initial):
        return (FUNCTIONS+'_awaitResult',{'PROMISE':(COMPUTE+'_promiseReduce',dict(FUNCTION=Text(function),ITEMS=items,
            ARGS=Text(arguments),COMBINE=Text(combine),INITIAL=initial,ENGINE={'engines':'wasm'}))})
    give=lambda value:(FUNCTIONS+'_returnValue',{'VALUE':value})
    s=Script()
    s.run('event_whenflagclicked')
    s.put('円周率',reduce('area',10,'{"n":10}','add',0))
    s.put('順番に引く',operator('subtract',operator('subtract',operator('subtract',operator('subtract',100,1),2),3),4))
    # Not 90: finding out why is the exercise.
    s.put('まとめて引く',reduce('value',Text('[1,2,3,4]'),'{}','gather',100))
    s.put('理由',(FUNCTIONS+'_lastError',{}))
    use=s.define('area','円の4分の1を n 本に分けた、棒1本の面積の4倍',{'番号':'number','n':'number'},NUMBER,1350)
    place=lambda:operator('divide',operator('add',use('番号'),0.5),use('n'))
    height=('operator_mathop',{'NUM':operator('subtract',1,operator('multiply',place(),place()))},{'OPERATOR':'sqrt'})
    s.run(*give(operator('divide',operator('multiply',4,height),use('n'))))
    use=s.define('add','2つの数を足す',{'これまで':'number','次':'number'},NUMBER,1900)
    s.run(*give(operator('add',use('これまで'),use('次'))))
    use=s.define('value','1つの数を、まとめる前に変える',{'数':'number'},NUMBER,2250)
    s.run(*give(operator('multiply',use('数'),1)))
    use=s.define('gather','2つの数をまとめる',{'これまで':'number','次':'number'},NUMBER,2550)
    s.run(*give(operator('add',use('これまで'),operator('multiply',use('次'),-1))))
    save(target,n,title,s,['円周率','順番に引く','まとめて引く','理由'],[COMPUTE,FUNCTIONS],
         urls=URLS,photo=False,note='たくさんの答えを1つにまとめる')

reduce_labs={19:reduce_sticks}
