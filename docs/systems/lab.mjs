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
  const controls=['戻す','1手進む','最後まで'].map((text,j)=>{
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
  trace('cpu',['PC','命令','R','メモリ0','次のPC'],rows,'終了時のメモリ0 ＝ '+rows.at(-1)[3]);
});
bind(['slots'],()=>{
  const rows=cache(value('slots')),t=rows.at(-1)[4];
  trace('cache',['番地','枠','判定','格納番地','累計'],rows,
    'ヒット '+rows.filter(r=>r[2]==='ヒット').length+' / 6　平均 '+t+' ÷ 6 ≈ '+(t/6).toFixed(2)+' 時間単位');
});
bind(['frames'],()=>{
  const rows=paging(value('frames'));
  trace('paging',['仮想番地','ページ / 位置','処理','枠内のページ','物理番地','不在累計'],
    rows,'ページ不在 '+rows.at(-1)[5]+'回');
});
bind(['quantum'],()=>{
  const rows=schedule(value('quantum'));
  const at=p=>rows.find(r=>r[1]===p)[0]-1;
  trace('scheduler',['時刻','実行','残りA','残りB','状態'],rows,
    '初回実行まで A '+at('A')+'、B '+at('B')+'　切替 '+rows.slice(1).filter((r,i)=>r[1]!==rows[i][1]).length+'回');
});
bind(['lock'],()=>{
  const rows=sync($('lock').checked);
  trace('sync',['順','担当','操作','控えA','控えB','受付数'],rows,'2人を受付 → 記録 '+rows.at(-1)[5]+'人');
});
const records=new Map();
function network(){
  const delay=value('delay'),fault=$('fault').value,retry=$('retry').checked,dedup=$('dedup').checked;
  const r=delivery(delay,fault,retry,dedup);
  const result='要求 '+r.sent+'回 ／ '+r.done+'時点で'+(r.confirmed?'確認済み':'成否不明')+' ／ 最終受付 '+r.count+'人';
  trace('net',['時刻','試行','出来事','受付数'],r.events,result);
  $('keep').onclick=()=>{
    const label='片道'+delay+'・'+$('fault').selectedOptions[0].text+'・再送'+(retry?'有':'無')+'・重複排除'+(dedup?'有':'無');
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
  $('times').textContent='計測中…';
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
    $('times').textContent='逐次 '+(mid-start).toFixed(2)+' ms ／ Worker 2個 '+(end-mid).toFixed(2)+' ms　合計 '+single+' と '+(a+b)+'（'+(single===a+b?'一致':'不一致')+'）';
  }catch{
    $('times').textContent='未計測。公開ページでWorkerが使えるかを確認し、使えない場合は下の模擬実験に進もう。';
  }finally{
    clearTimeout(timer);
    for(const w of workers)w.terminate();
    $('measure').disabled=false;
  }
};
