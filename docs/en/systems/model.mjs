// All times here are model units. Real Worker measurements live in lab.mjs.
export function cpu(start){
  let r=0,m=start;
  return ['LOAD 0','ADD 1','STORE 0','HALT'].map((op,pc)=>{
    if(pc===0)r=m;
    if(pc===1)r=(r+1)%16;
    if(pc===2)m=r;
    return [pc,op,r,m,pc===3?'stop':pc+1];
  });
}
export function cache(size){
  const slots=Array(size).fill('–');
  let time=0;
  return [0,1,0,2,0,1].map(address=>{
    const i=address%size,hit=slots[i]===address;
    slots[i]=address;
    time+=hit?1:6;
    return [address,i,hit?'hit':'miss',slots.join(' '),time];
  });
}
export function paging(size){
  const frames=Array(size).fill('–'),used=Array(size).fill(-1);
  let faults=0;
  return [0,1,4,0,2,4,0].map((address,t)=>{
    const p=Math.floor(address/2),offset=address%2;
    let f=frames.indexOf(p),result='in a frame';
    if(f===-1){
      faults++;
      f=used.indexOf(Math.min(...used));
      result=frames[f]==='–'?'load':frames[f]+' replaced';
      frames[f]=p;
    }
    used[f]=t;
    return [address,p+' / '+offset,result,frames.join(' '),2*f+offset,faults];
  });
}
export function schedule(quantum){
  const q=['A','B'],remaining={A:3,B:2},trace=[];
  while(q.length){
    const p=q.shift();
    for(let i=0;i<quantum&&remaining[p];i++){
      remaining[p]--;
      trace.push([trace.length+1,p,remaining.A,remaining.B,remaining[p]?'running':p+' ends']);
    }
    if(remaining[p])q.push(p);
  }
  return trace;
}
export function sync(lock){
  let shared=0;
  const local={A:null,B:null};
  return [...(lock?'AABB':'ABAB')].map((p,i)=>{
    const read=local[p]===null;
    if(read)local[p]=shared;
    else shared=local[p]+1;
    return [i+1,p,read?'read':'add 1, write',local.A??'–',local.B??'–',shared];
  });
}
export function delivery(delay,fault,retry,dedup){
  // Timeout at 5, maximum two attempts. Continue tracking late messages after the client stops.
  const events=[],pending=[{t:0,kind:'send',n:1}];
  let count=0,done=null,sent=0,confirmed=false;
  while(pending.length){
    pending.sort((a,b)=>a.t-b.t);
    const {t,kind,n}=pending.shift();
    const push=(kind,at,nr=n)=>pending.push({kind,t:at,n:nr});
    let action='';
    if(kind==='send'){
      sent++;
      action='send the request';
      push('timeout',t+5);
      if(fault==='request'&&n===1)action+=' → request lost';
      else push('receive',t+delay);
    }else if(kind==='receive'){
      if(fault==='offline')action='the receiver is down';
      else{
        if(dedup&&count)action='same ID: reply without adding';
        else {count++;action='add 1 to the count and reply';}
        if(fault==='reply'&&n===1)action+=' → reply lost';
        else push('ack',t+delay);
      }
    }else if(kind==='timeout'){
      if(done!==null)continue;
      if(retry&&n===1){action='timeout: send again';push('send',t,2);}
      else{action='timeout: not known';done=t;}
    }else if(done!==null) action='ignore the late reply';
    else{confirmed=true;done=t;action='confirmed';}
    events.push([t,n,action,count]);
  }
  return {events,count,done,sent,confirmed};
}
