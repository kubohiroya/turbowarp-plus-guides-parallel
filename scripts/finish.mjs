// Keep the pinned cross-course glossary generator responsible for annotated transcripts.
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {addGuideNavigation} from '@kubohiroya/turbowarp-plus-guides-template/src/guide-navigation.mjs';
import {addExperimentPlan} from './learning-path.mjs';
addExperimentPlan();
for (const script of ['sync-glossary','load-specialist']) {
    execFileSync(process.execPath,['scripts/'+script+'.mjs'],{stdio:'inherit'});
}
// The glossary and the annotated transcripts are written after the template added its navigation.
await addGuideNavigation('.','parallel',{includeScripts:true});
const path='docs/talk-lessons/build-manifest.json';
const manifest=JSON.parse(readFileSync(path,'utf8'));
// Record the exact published template used to generate this course.
const template = '@kubohiroya/turbowarp-plus-guides-template';
const installed = JSON.parse(readFileSync(new URL(import.meta.resolve(template + '/package.json')), 'utf8'));
const locked = JSON.parse(readFileSync('package-lock.json', 'utf8')).packages['node_modules/' + template];
if (installed.version !== locked.version) throw Error('Template version differs from package-lock.json');
manifest.template = {name: template, version: installed.version, integrity: locked.integrity};
for(const file of Object.keys(manifest.files)) {
    manifest.files[file]=createHash('sha256').update(readFileSync(file)).digest('hex');
}
writeFileSync(path,JSON.stringify(manifest,null,2)+'\n');
