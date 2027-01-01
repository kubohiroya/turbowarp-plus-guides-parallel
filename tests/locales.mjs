// 英語版：手順ページ、用語索引、実験シート、システム実験室が、日本語版と同じ中身か。
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {unzipSync,strFromU8} from 'fflate';
import {hasJapanese} from '@kubohiroya/turbowarp-plus-guides-template/src/i18n.mjs';
import * as ja from '../docs/systems/model.mjs';
import * as en from '../docs/en/systems/model.mjs';
const text=file=>fs.readFile(file,'utf8'),json=async file=>JSON.parse(await text(file));
const strip=html=>html.replace(/<(a|span)\b[^>]*\blang="ja"[^>]*>.*?<\/\1>/g,'');
const units=(await json('story/course.json')).lessons.map(l=>l.id);
const project=async file=>JSON.parse(strFromU8(unzipSync(await fs.readFile(file))['project.json']));
test('en: the unit pages keep the lines, tables and choices of the Japanese pages',async()=>{
 const count=(html,re)=>(html.match(re)??[]).length;
 for(const id of units){
  const n=id.slice(-2),a=await text(`docs/talk-lessons/${n}.html`),b=await text(`docs/en/talk-lessons/${n}.html`);
  assert.ok(!hasJapanese(strip(b)),n);
  const anchors=html=>[...html.matchAll(/class="term-line" id="([^"]+)"/g)].map(m=>m[1]);
  assert.ok(anchors(a).length);assert.deepEqual(anchors(b),anchors(a));
  for(const re of [/<tr>/g,/<aside>/g,/<li>/g,/<h2>/g,/<details/g,/class="term-note"/g])assert.equal(count(b,re),count(a,re),n+' '+re);
  assert.match(b,new RegExp(`lang=en&amp;screen=editor&amp;project_url=https%3A%2F%2Fkubohiroya\\.github\\.io%2Fturbowarp-plus-guides-parallel%2Fen%2Ftalk-lessons%2F${id}\\.sb3`));
 }
});
test('en: every term is explained once, and the glossary leads there',async()=>{
 const page=await text('docs/en/glossary.html'),terms=(await text('story/terms.tsv')).trimEnd().split('\n').map(r=>r.split('\t')[0]);
 const notes=(await Promise.all(units.map(id=>text(`docs/en/talk-lessons/${id.slice(-2)}.html`)))).join('');
 for(const id of terms){assert.ok(page.includes(`id="term-${id}"`),id);assert.equal(notes.split(`<small class="term-note"><b><a href="../glossary.html#term-${id}"`).length,2,id)}
});
test('en: the lab sheet has the same fields and reference values',async()=>{
 const a=await text('docs/sheet.html'),b=await text('docs/en/sheet.html'),cells=html=>[...html.matchAll(/<td>([\d.]+)<\/td>/g)].map(m=>m[1]);
 assert.ok(cells(a).length>20);assert.deepEqual(cells(b),cells(a));
 assert.equal(b.split('<textarea').length,a.split('<textarea').length);
 const csv=(await text('docs/en/sheet.csv')).trimEnd().split('\r\n');assert.equal(csv.length,units.length+1);assert.ok(!hasJapanese(csv.join('')));
});
test('en: the systems lab calculates the same values, and the page has the same parts',async()=>{
 const numbers=x=>JSON.parse(JSON.stringify(x),(k,v)=>typeof v==='string'?v.replace(/[^\d.\sAB]/g,'').trim():v);
 const same=(name,...args)=>{const [a,b]=[ja,en].map(m=>m[name](...args));assert.ok(!hasJapanese(JSON.stringify(b)));return [a,b]};
 for(const [name,args] of [['cpu',[14]],['cpu',[15]],['cache',[2]],['cache',[4]],['paging',[2]],['paging',[3]],['schedule',[3]],['schedule',[1]],['sync',[false]],['sync',[true]]]){
  const [a,b]=same(name,...args);assert.deepEqual(numbers(b.map(r=>r.filter(v=>typeof v==='number'))),numbers(a.map(r=>r.filter(v=>typeof v==='number'))),name);
 }
 assert.deepEqual(en.schedule(1).map(r=>r[1]),ja.schedule(1).map(r=>r[1]));
 for(const delay of [1,3])for(const fault of ['request','reply','offline','none'])for(const retry of [true,false])for(const dedup of [true,false]){
  const [a,b]=same('delivery',delay,fault,retry,dedup),rest=({events,...r})=>[r,events.map(([t,n,,c])=>[t,n,c])];assert.deepEqual(rest(b),rest(a));
 }
 const [a,b]=await Promise.all(['docs/systems.html','docs/en/systems.html'].map(text)),ids=html=>[...html.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]),values=html=>[...html.matchAll(/<option[^>]*?(?: value="([^"]*)")?>([^<]*)/g)].map(m=>m[1]??m[2]);
 assert.deepEqual(ids(b),ids(a));assert.deepEqual(values(b),values(a));assert.ok(!hasJapanese(strip(b)));
});
test('en: names of the practice and of the reception project are translated',async()=>{
 for(const file of [...units.map(id=>`talk-lessons/${id}.sb3`),'systems/counter.sb3']){
  const a=await project('docs/'+file),b=await project('docs/en/'+file);
  for(const [i,t] of b.targets.entries()){
   for(const group of ['variables','lists'])for(const v of Object.values(t[group]))assert.ok(!hasJapanese(JSON.stringify(v)),`${file} ${v[0]}`);
   assert.deepEqual(Object.keys(t.blocks),Object.keys(a.targets[i].blocks));
   for(const block of Object.values(t.blocks))for(const [name] of Object.values(block.fields))assert.ok(!hasJapanese(String(name)),file+' '+name);
  }
 }
});
test('en: result figures come from the English editor',async()=>{
 for(const [id,steps] of Object.entries(await json('story/guide.json')))for(const i of steps.keys())
  assert.ok(!hasJapanese(await text(`story/locales/en/figures/guide/${id}-${i+1}.svg`)),`npm run figures:guide -- ${id} --locale=en`);
});
