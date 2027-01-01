// SPDX-License-Identifier: MPL-2.0
// 会話で操作箇所を指し、操作した結果の図を見せる。定義は story/guide.json、書き方は README。
//   node scripts/guide.mjs   台本（story/lessons/*.k4.yml、JSON形式）の「使い方」に台詞を入れ直す
import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {unzipSync,strFromU8} from 'fflate';
export const readProject=async file=>JSON.parse(strFromU8(unzipSync(await fs.readFile(file))['project.json']));
/** 変数パネルに出す変数とリスト。 */
export const panelVariables=async file=>{const state=unzipSync(await fs.readFile(file))['tw-plus/workspace.json'];return state?JSON.parse(strFromU8(state)).slices.variablePanel.variables:[]};
const order=id=>Number(id.replace(/^\D+/,''));
const literals=b=>Object.values(b.inputs).map(i=>i[1]).filter(Array.isArray).map(v=>String(v[1]));
/** {block, field, name, has, nth, sprite}：命令、変数やリストの名前、呼び出すブロック名、書かれた値、何番目（0から）で一つに決める。 */
export function select(project,want){
 // ステージだけの実習では、ステージのブロックを使う（会話用の作品では「実習」になる）。
 const some=project.targets.some(t=>!t.isStage);
 const sprite=project.targets.find(t=>t.isStage!==some&&(!want.sprite||t.name===want.sprite));
 const found=Object.entries(sprite.blocks).filter(([,b])=>!b.shadow&&b.opcode===want.block&&
  (want.field===undefined||Object.values(b.fields).some(f=>f[0]===want.field))&&
  (want.name===undefined||b.mutation?.proccode?.split(' %')[0]===want.name)&&
  (want.has===undefined||literals(b).includes(String(want.has)))).sort(([a],[b])=>order(a)-order(b))[want.nth??0];
 if(!found)throw Error('Guide block not found: '+JSON.stringify(want));
 return {sprite,id:found[0],block:found[1]};
}
/** 図のための「変更後」の作品を作る。set＝値を変える、remove＝外す、open＝入れたブロックを外して中の keep だけを残す、add＝すぐ下に、同じリストへの追加（item）か「秒待つ」（wait）を足す。 */
export function edit(project,edits=[]){
 // 先にすべて選んでから変えるので、順番に左右されない。
 for(const [e,{sprite,id,block}] of edits.map(e=>[e,select(project,e.set??e.remove??e.open??e.add)])){
  if(e.set){
   const value=block.inputs[e.set.input][1];
   if(!Array.isArray(value))throw Error('Not a value: '+JSON.stringify(e));
   if(value[0]===12||value[0]===13)block.inputs[e.set.input]=[1,[10,String(e.to)]];else value[1]=String(e.to);
  }else if(e.open){
   const inner=block.inputs[e.keep],up=sprite.blocks[block.parent];
   for(const [k,i] of Object.entries(up.inputs))if(i[1]===id)up.inputs[k]=inner;
   if(typeof inner[1]==='string')sprite.blocks[inner[1]].parent=block.parent;
   delete sprite.blocks[id];
  }else if(e.remove){
   const {parent,next}=block,up=sprite.blocks[parent];
   if(up.next===id)up.next=next;
   else for(const [k,i] of Object.entries(up.inputs))if(i[1]===id){if(next)i[1]=next;else delete up.inputs[k]}
   if(next)sprite.blocks[next].parent=parent;
   const drop=k=>{const b=sprite.blocks[k];delete sprite.blocks[k];for(const i of Object.values(b.inputs))for(const v of i.slice(1))if(typeof v==='string'&&sprite.blocks[v]){let n=v;while(n){const m=sprite.blocks[n].next;drop(n);n=m}}};
   drop(id);
  }else{
   const key='b'+(Math.max(...Object.keys(sprite.blocks).map(order).filter(Number.isFinite))+1);
   sprite.blocks[key]={...(e.wait!==undefined?{opcode:'control_wait',inputs:{DURATION:[1,[5,String(e.wait)]]},fields:{}}:
    {opcode:'data_addtolist',inputs:{ITEM:[1,[10,String(e.item)]]},fields:structuredClone(block.fields)}),next:block.next,parent:id,shadow:false,topLevel:false};
   if(block.next)sprite.blocks[block.next].parent=key;
   block.next=key;
  }
 }
 return project;
}
/** 台詞の point。名前と「実習スタートを送る」はそのまま、ブロックは実習作品のIDにする。 */
export async function resolvePoint(file,point){
 if(typeof point==='string'||point.block==='puraSend')return point;
 return {block:select(await readProject(file),point).id,...(point.input?{input:point.input}:{})};
}
export async function speeches(id,steps,project){
 const assets={},lines=[];
 for(const [i,step] of steps.entries()){
  const n=i+1,say=(actor,part,text,rest)=>({[actor+'.say']:{text,waitFor:'advance',anchor:`${id}-guide-${n}-${part}`,styles:[actor.toLowerCase()],...rest}});
  let figure;
  if(step.figure){
   const file=`figures/guide/${id}-${n}.svg`,asset='guideResult'+n;
   await fs.access('story/lessons/'+file).catch(()=>{throw Error('Missing '+file+': npm run figures:guide -- '+id)});
   assets[asset]={kind:'image',file};figure={asset,alt:step.figure.alt,caption:step.figure.title};
  }
  lines.push(say('Pura','ask',step.ask,{point:await resolvePoint(project,step.point)}),say('Moko','result',step.see,figure&&{figure}));
 }
 return {assets,lines};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const guide=JSON.parse(await fs.readFile('story/guide.json','utf8'));
 for(const [id,steps] of Object.entries(guide)){
  const base='story/lessons/'+id,d=JSON.parse(await fs.readFile(base+'.k4.yml','utf8'));
  const {project}=JSON.parse(await fs.readFile(base+'.presentation.json','utf8'));
  const {assets,lines}=await speeches(id,steps,'docs/'+project);
  const own=a=>String(Object.values(a)[0]?.anchor).includes('-guide-');
  const kept=d.scenes.practice.filter(a=>!own(a)),end=kept.findIndex(a=>a.goto);
  kept.splice(end<0?kept.length:end,0,...lines);d.scenes.practice=kept;
  for(const k of Object.keys(d.assets))if(k.startsWith('guideResult'))delete d.assets[k];
  Object.assign(d.assets,assets);
  await fs.writeFile(base+'.k4.yml',JSON.stringify(d,null,2)+'\n');
 }
}
