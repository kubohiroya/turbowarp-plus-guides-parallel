// SPDX-License-Identifier: MPL-2.0
// 英語版のうち、この講座だけのもの：単元の手順ページ、用語索引、学習パスの実験条件、実験シートのCSV、システム実験室。
// 会話、実習作品、目次は共通テンプレートが作る。訳は story/locales/<言語>/practice/ にある。
//   node scripts/locales.mjs   finish.mjs の後に docs/<言語>/ を仕上げる（日本語の完成したページを元にする）
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import YAML from 'yaml';
import {addGuideNavigation} from '@kubohiroya/turbowarp-plus-guides-template/src/guide-navigation.mjs';
import {Catalog,current,hasJapanese,readLocales} from '@kubohiroya/turbowarp-plus-guides-template/src/i18n.mjs';
import {translatePractice} from '@kubohiroya/turbowarp-plus-guides-template/src/locale-course.mjs';
import {experimentPlan} from './learning-path.mjs';
const json=async file=>JSON.parse(await fs.readFile(file,'utf8'));
const text=file=>fs.readFile(file,'utf8');
const read=async file=>YAML.parse(await text(file),{uniqueKeys:true});
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const plain=s=>s.replaceAll('&quot;','"').replaceAll('&#x27;',"'").replaceAll('&gt;','>').replaceAll('&lt;','<').replaceAll('&amp;','&');
const folder=locale=>'story/locales/'+locale;
const say=line=>typeof line==='string'?esc(line):line.map(run=>typeof run==='string'?esc(run):'<strong>'+esc(run.span.text)+'</strong>').join('');
/** 操作結果の図（figures:guide）に使う訳。 */
export async function resultWords(locale,id){
 assert.ok((await readLocales('.')).includes(locale),'No translation: '+locale);
 const at=folder(locale),{strings,lines}=await read(`${at}/${id}.yml`),figures=Object.values(lines).flatMap(l=>l.figure?[l.figure.alt,l.figure.caption]:[]);
 return new Catalog(`${locale}/${id}`,(await read(at+'/common.yml')).strings,strings,figures,(await read(at+'/practice/figures.yml')).results);
}
/** 用語と、日本語版の手順ページで初めて説明する台詞。英語版も同じ台詞で説明する。 */
async function readTerms(locale,course){
 const words=(await read(folder(locale)+'/practice/glossary.yml')).terms;
 const rows=(await text('story/terms.tsv')).trimEnd().split(/\r?\n/).map(row=>row.split('\t'));
 assert.deepEqual(Object.keys(words),rows.map(([id])=>id),locale+': glossary terms');
 const terms=rows.map(([id,name,,definition])=>({id,ja:name,name:current(locale+' '+id,words[id].name,name),definition:current(locale+' '+id,words[id].definition,definition)}));
 for(const [i,{id}] of course.lessons.entries())
  for(const [,anchor,,notes] of (await text(`docs/talk-lessons/${id.slice(-2)}.html`)).matchAll(/<span class="term-line" id="([^"]+)">(.*?)<\/span>((?:<small class="term-note">.*?<\/small>)*)<\/p>/gs))
   for(const [,name] of notes.matchAll(/<b>(.*?)<\/b>/g)){
    const term=terms.find(t=>esc(t.ja)===name);
    assert.ok(term&&!term.anchor,name);Object.assign(term,{anchor,unit:i});
   }
 for(const t of terms)assert.ok(t.anchor,locale+': no line for '+t.id);
 return terms;
}
/** 単元の手順ページ。日本語のページの文だけを差し替えるので、手順や表は一致する。 */
async function unitPages(locale,docs,course,terms){
 const at=folder(locale),wording=await read(at+'/practice/pages.yml'),common=(await read(at+'/common.yml')).strings,used=new Set(),lines=new Set();
 let records=0;
 for(const {id} of course.lessons){
  const n=id.slice(-2),unit=await read(`${at}/${id}.yml`),words=new Catalog(`${locale} ${n}.html`,common,unit.strings,wording.strings,Object.values(unit.lines).flatMap(l=>l.figure?[l.figure.alt]:[]));
  let html=await text(`docs/talk-lessons/${n}.html`);
  // 共通のナビゲーションは最後に英語で付け直す。
  html=html.replace(/<div role="navigation" aria-label="[^"]*" data-guide-up[^>]*>.*?<\/div>/gs,'').replace(/<turbowarp-plus-header family-only.*?<\/turbowarp-plus-header><script type="module" data-guide-family[^>]*><\/script>/gs,'').replace(/<a data-language[^>]*>.*?<\/a>/g,'');
  html=html.replace(/<nav class="term-index">.*?<\/nav>/,`<nav class="term-index"><a href="../glossary.html">Glossary (${terms.length} terms)</a></nav>`);
  const kept=[],keep=value=>`\u0000${kept.push(value)-1}\u0000`;
  html=html.replace(/<style>.*?<\/style>|<script>.*?<\/script>/gs,keep);
  html=html.replace(/<\/b>　<span class="term-line" id="([^"]+)">(.*?)<\/span>(?:<small class="term-note">.*?<\/small>)*<\/p>/gs,(_,anchor,body)=>{
   const ja=plain(body.replace(/<[^>]+>/g,'')),own=wording.lines[anchor],entry=own??unit.lines[anchor.slice(id.length+2)];
   if(own)lines.add(anchor);
   const notes=terms.filter(t=>t.anchor===anchor).map(t=>`<small class="term-note"><b><a href="../glossary.html#term-${t.id}">${esc(t.name)}</a></b> ${esc(t.definition)}</small>`).join('');
   return '</b> '+keep(`<span class="term-line" id="${anchor}">${say(current(`${locale} ${anchor}`,entry,ja))}</span>${notes}`)+'</p>';
  });
  const phrase=value=>{
   const inner=value.trim();
   if(!hasJapanese(inner))return value.replaceAll('　',' ');
   if(plain(inner)===wording.record.ja){records++;return keep(wording.record.en)}
   let match;
   const result=(match=/^(\d\d?)　(.+)$/s.exec(inner))?match[1]+'. '+esc(words.text(plain(match[2]))):
    (match=/^(.+)　／　(.+)$/s.exec(inner))?match.slice(1).map(x=>esc(words.text(plain(x)))).join(' / '):
    (match=/^(.+)｜(.+)$/s.exec(inner))?match.slice(1).map(x=>esc(words.text(plain(x)))).join(' | '):
    (match=/^← (.+)$/s.exec(inner))&&inner!=='← 前の単元'?'← '+esc(words.text(plain(match[1]))):
    (match=/^確かめよう　(.+)$/s.exec(inner))?words.text('確かめよう')+' '+esc(words.text(plain(match[1]))):esc(words.text(plain(inner)));
   return value.replace(value.trim(),()=>result);
  };
  html=html.replace(/>([^<]+)</g,(_,value)=>'>'+phrase(value)+'<').replace(/ alt="([^"]*)"/g,(_,alt)=>` alt="${esc(words.text(plain(alt)))}"`);
  // 台本と説明図は、会話付き作品のために作ったものを使う。
  html=html.replaceAll(`href="${n}.k4.yml"`,`href="../work/${id}.k4.yml"`).replace(/(href|src)="(schedule|\d\d(?:-[a-z-]+)?)\.svg"/g,'$1="../work/figures/$2.svg"')
   .replace('<html lang="ja">',`<html lang="${locale}">`).replace('editor.html?lang=ja','editor.html?lang='+locale).replaceAll('turbowarp-plus-guides-parallel%2Ftalk-lessons',`turbowarp-plus-guides-parallel%2F${locale}%2Ftalk-lessons`)
   .replace('</nav></header>',`<a href="../../talk-lessons/${n}.html" hreflang="ja" lang="ja">日本語</a></nav></header>`);
  // 日本語では詰めて並べるリンクも、英語では語の間を空ける。
  html=html.replace(/<\/(a|b)>(?=<a\b)/g,'</$1> ');
  html=html.replace(/\u0000(\d+)\u0000/g,(_,i)=>kept[i]);
  assert.ok(!html.includes('\u0000')&&!hasJapanese(html.replace(/<(a|span)\b[^>]*\blang="ja"[^>]*>.*?<\/\1>/g,'')),`${locale}: Japanese left in ${n}.html`);
  for(const {ja} of wording.strings)if(words.used.has(ja))used.add(ja);
  await fs.writeFile(`${docs}/talk-lessons/${n}.html`,html);
 }
 assert.deepEqual(wording.strings.map(x=>x.ja).filter(ja=>!used.has(ja)),[],at+'/practice/pages.yml: unused');
 assert.deepEqual([...lines].sort(),Object.keys(wording.lines).sort());assert.ok(records,'record');
}
async function glossary(docs,course,terms){
 const index=await text(docs+'/index.html'),titles=await Promise.all(course.lessons.map(async({id})=>(await json(`${docs}/talk-lessons/${id}.json`)).title));
 const title=index.match(/<title>(.*?)<\/title>/)[1];
 await fs.writeFile(docs+'/glossary.html',`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Glossary | ${title}</title><link rel="stylesheet" href="guide.css"><main><header><h1>Glossary</h1><p>${terms.length} terms.</p><nav><a href="talk-lessons/index.html">Units</a> · <a href="learning-path.html">Learning path</a> · <a href="https://kubohiroya.github.io/turbowarp-plus-packages/glossary.html">Glossary of all courses (Japanese)</a> · <a href="../glossary.html" hreflang="ja" lang="ja">日本語</a></nav></header>`+
  terms.map(t=>`<article id="term-${t.id}"><h3>${esc(t.name)}</h3><p>${esc(t.definition)}</p><ul><li>Unit ${t.unit+1}, "${esc(titles[t.unit])}": <a href="talk-lessons/${course.lessons[t.unit].id.slice(-2)}.html#${t.anchor}">read it in the conversation</a></li></ul></article>`).join('')+'</main></html>\n');
 for(const file of ['index.html','talk-lessons/index.html']){
  const html=await text(`${docs}/${file}`),up=file.includes('/')?'../':'';
  assert.match(html,/<h1\b[^>]*>.*?<\/h1>/s);
  await fs.writeFile(`${docs}/${file}`,html.replace(/<nav class="term-index">.*?<\/nav>/g,'').replace(/<h1\b[^>]*>.*?<\/h1>/s,m=>`${m}<nav class="term-index"><a href="${up}glossary.html">Glossary (${terms.length} terms)</a></nav>`));
 }
}
/** 実験シートのCSVと、システム実験室の動く表・受付作品。 */
async function experiments(locale,docs){
 const sheet=await text(docs+'/sheet.html'),fields=[...sheet.matchAll(/<label>([^<]+)<textarea/g)].map(m=>plain(m[1]));
 const rows=(await text('docs/sheet.csv')).trimEnd().split(/\r?\n/);
 assert.equal(fields.length,rows[0].split(',').length);
 await fs.writeFile(docs+'/sheet.csv','\ufeff'+[fields.map(f=>/[",]/.test(f)?'"'+f.replaceAll('"','""')+'"':f).join(','),...rows.slice(1)].join('\r\n')+'\r\n');
 const {scripts,project}=await read(folder(locale)+'/practice/systems.yml'),words=new Map(scripts.map(({ja,en})=>[ja,en])),used=new Set();
 assert.equal(words.size,scripts.length);
 await fs.mkdir(docs+'/systems',{recursive:true});
 for(const file of ['lab.mjs','model.mjs','work.mjs','worker.mjs','style.css']){
  const source=(await text('docs/systems/'+file)).replace(/'([^'\n]*)'/g,(all,value)=>{
   if(!hasJapanese(value)&&!words.has(value))return all;
   assert.ok(words.has(value),`${locale} ${file}: no translation for: ${value}`);used.add(value);
   return "'"+words.get(value).replaceAll('\\','\\\\').replaceAll("'","\\'")+"'";
  });
  assert.ok(!hasJapanese(source),`${locale}: Japanese left in ${file}`);
  await fs.writeFile(`${docs}/systems/${file}`,source);
 }
 assert.deepEqual([...words.keys()].filter(x=>!used.has(x)),[],'systems.yml: unused');
 const catalog=new Catalog(locale+' counter.sb3',project);
 await fs.writeFile(docs+'/systems/counter.sb3',translatePractice(await fs.readFile('docs/systems/counter.sb3'),catalog));
 assert.deepEqual(catalog.unused(project),[],'systems.yml: unused names');
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)for(const locale of await readLocales('.')){
 assert.equal(locale,'en');
 const docs='docs/'+locale,course=await json('story/course.json'),at=folder(locale);
 const terms=await readTerms(locale,course);
 await fs.copyFile('docs/course.css',docs+'/course.css');
 await unitPages(locale,docs,course,terms);await glossary(docs,course,terms);await experiments(locale,docs);
 const plan=(await read(at+'/practice/pages.yml')).plan,labels=new Catalog(locale+' plan',plan);
 const source=await Promise.all(course.lessons.map(l=>json('story/'+l.presentation)));
 await experimentPlan(docs+'/learning-path.html',await Promise.all(course.lessons.map(async(l,i)=>({...await json(`${docs}/talk-lessons/${l.id}.json`),device:source[i].device}))),ja=>labels.text(ja));
 assert.deepEqual(labels.unused(plan),[],'pages.yml: unused plan');
 await addGuideNavigation('.',course.id,{includeScripts:true,locale});
 const file=docs+'/talk-lessons/build-manifest.json',data=await json(file),digest=async p=>createHash('sha256').update(await fs.readFile(p)).digest('hex');
 for(const p of ['story/terms.tsv','scripts/locales.mjs',...['glossary','pages','systems','figures'].map(n=>`${at}/practice/${n}.yml`),at+'/pages/sheet.html',at+'/pages/systems.html'])data.sources[p]=await digest(p);
 for(const n of ['glossary.html','course.css','sheet.csv',...course.lessons.map(l=>`talk-lessons/${l.id.slice(-2)}.html`),...['lab.mjs','model.mjs','work.mjs','worker.mjs','style.css','counter.sb3'].map(x=>'systems/'+x)])data.files[docs+'/'+n]='';
 for(const n of Object.keys(data.files))data.files[n]=await digest(n);
 await fs.writeFile(file,JSON.stringify(data,null,2)+'\n');
}
