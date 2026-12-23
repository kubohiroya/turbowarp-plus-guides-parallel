import assert from 'node:assert/strict';
import {cpu,cache,paging,schedule,sync,delivery} from '../docs/systems/model.mjs';
import {sum} from '../docs/systems/work.mjs';
assert.deepEqual(cpu(15).map(r=>r[3]),[15,15,0,0]);
assert.equal(cpu(14).at(-1)[3],15);
assert.deepEqual(cache(2).map(r=>r[4]),[6,12,13,19,25,26]);
assert.equal(cache(4).at(-1)[4],21);
assert.deepEqual(paging(2).map(r=>r[4]),[0,1,2,0,2,0,2]);
assert.deepEqual([2,3].map(n=>paging(n).at(-1)[5]),[5,3]);
assert.deepEqual([3,1].map(q=>schedule(q).map(r=>r[1]).join('')),['AAABB','ABABA']);
assert.deepEqual([false,true].map(v=>sync(v).at(-1)[5]),[1,2]);
assert.equal(sum(0,4000000),191999527);
for(const delay of [1,3])for(const fault of ['request','reply','offline','none'])
for(const retry of [true,false])for(const dedup of [true,false]){
  const {events,count,done,sent,confirmed}=delivery(delay,fault,retry,dedup);
  assert.ok(events.every(([t],i)=>!i||t>=events[i-1][0]));
  const attempts=retry&&(delay===3||fault!=='none')?2:1;
  assert.equal(sent,attempts);
  const received=fault==='offline'?0:attempts-Number(fault==='request');
  assert.equal(count,dedup?Math.min(received,1):received);
  const ack=fault==='none'?delay*2:fault==='offline'?Infinity:5+delay*2;
  assert.equal(confirmed,ack<attempts*5);
  assert.equal(done,Math.min(ack,attempts*5));
}
