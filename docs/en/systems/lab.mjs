import {cpu,cache,paging,schedule,sync,delivery} from './model.mjs';
import {sum} from './work.mjs';
const $=id=>document.getElementById(id);
const value=id=>Number($(id).value);
function trace(id,head,rows,caption){
  const target=$(id);
  target.replaceChildren();
  const nav=document.createElement('div');
  const table=document.createElement('table');
  const body=document.createElement('tbody');
  const out=document.createElement('output');
  const msg=document.createElement('span');
  const scroll=document.createElement('div');
  scroll.className='scroll';
  scroll.tabIndex=0;
  table.innerHTML='<thead><tr>'+head.map(h=>'<th scope="col">'+h+'</th>').join('')+'</tr></thead>';
  table.append(body);
  scroll.append(table);
  target.append(nav,scroll,out);
  let i=0;
  const controls=['Back','1 step','To the end'].map((text,j)=>{
    const button=document.createElement('button');
    button.textContent=text;
    button.onclick=()=>{i=j===0?0:j===1?i+1:rows.length;render();};
    nav.append(button);
    return button;
  });
  nav.append(msg);
  function render(){
    body.replaceChildren();
    for(const row of rows.slice(0,i)){
      const tr=body.insertRow();
      for(const v of row)tr.insertCell().textContent=v;
    }
    msg.textContent=' '+i+' / '+rows.length;
    controls[0].disabled=!i;
    controls[1].disabled=controls[2].disabled=i===rows.length;
    out.textContent=i===rows.length?caption:'';
  }
  render();
}
function bind(ids,fn){for(const id of ids)$(id).onchange=fn;fn();}
bind(['initial'],()=>{
  const rows=cpu(value('initial'));
  trace('cpu',['PC','instruction','R','memory 0','next PC'],rows,'Memory 0 at the end = '+rows.at(-1)[3]);
});
bind(['slots'],()=>{
  const rows=cache(value('slots')),t=rows.at(-1)[4];
  trace('cache',['address','slot','hit or miss','stored addresses','total'],rows,
    'Hits: '+rows.filter(r=>r[2]==='hit').length+' / 6, average '+t+' ÷ 6 ≈ '+(t/6).toFixed(2)+' time units');
});
bind(['frames'],()=>{
  const rows=paging(value('frames'));
  trace('paging',['virtual address','page / position','action','pages in frames','physical address','page faults'],
    rows,'Page faults: '+rows.at(-1)[5]+'');
});
bind(['quantum'],()=>{
  const rows=schedule(value('quantum'));
  const at=p=>rows.find(r=>r[1]===p)[0]-1;
  trace('scheduler',['time','running','A left','B left','state'],rows,
    'Wait until the first run: A '+at('A')+', B '+at('B')+', switches: '+rows.slice(1).filter((r,i)=>r[1]!==rows[i][1]).length+'');
});
bind(['lock'],()=>{
  const rows=sync($('lock').checked);
  trace('sync',['step','who','action','A\'s note','B\'s note','count'],rows,'2 people came → recorded: '+rows.at(-1)[5]+'');
});
const records=new Map();
function network(){
  const delay=value('delay'),fault=$('fault').value,retry=$('retry').checked,dedup=$('dedup').checked;
  const r=delivery(delay,fault,retry,dedup);
  const result='Requests: '+r.sent+' / at time '+r.done+': '+(r.confirmed?'confirmed':'not known')+' / received in the end: '+r.count+'';
  trace('net',['time','try','event','count'],r.events,result);
  $('keep').onclick=()=>{
    const label='delay '+delay+', '+$('fault').selectedOptions[0].text+', send again: '+(retry?'yes':'no')+', ignore repeats: '+(dedup?'yes':'no');
    records.set(label,result);
    $('records').replaceChildren();
    for(const [k,v] of records){
      const li=document.createElement('li');
      li.textContent=k+' → '+v;
      $('records').append(li);
    }
  };
}
bind(['delay','fault','retry','dedup'],network);
$('clear').onclick=()=>{records.clear();$('records').replaceChildren();};
$('measure').disabled=false;
$('measure').onclick=async()=>{
  const workers=[],n=4000000;
  $('measure').disabled=true;
  $('times').textContent='Measuring…';
  let timer;
  try{
    const start=performance.now(),single=sum(0,n),mid=performance.now();
    const jobs=[0,1].map(i=>new Promise((resolve,reject)=>{
      const w=new Worker(new URL('./worker.mjs',import.meta.url),{type:'module'});
      workers.push(w);
      w.onmessage=e=>resolve(e.data);
      w.onerror=reject;
      w.postMessage([i*n/2,(i+1)*n/2]);
    }));
    const [a,b]=await Promise.race([Promise.all(jobs),new Promise((_,reject)=>{timer=setTimeout(reject,15000);})]);
    const end=performance.now();
    $('times').textContent='In order '+(mid-start).toFixed(2)+' ms / 2 Workers '+(end-mid).toFixed(2)+' ms, totals '+single+' and '+(a+b)+' ('+(single===a+b?'same':'different')+')';
  }catch{
    $('times').textContent='Not measured. Check whether Workers can be used on the published page. If not, go on to the simulation below.';
  }finally{
    clearTimeout(timer);
    for(const w of workers)w.terminate();
    $('measure').disabled=false;
  }
};
