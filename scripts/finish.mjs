// Keep the pinned cross-course glossary generator responsible for annotated transcripts.
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
for (const script of ['sync-glossary','load-specialist']) {
    execFileSync(process.execPath,['scripts/'+script+'.mjs'],{stdio:'inherit'});
}
const path='docs/talk-lessons/build-manifest.json';
const manifest=JSON.parse(readFileSync(path,'utf8'));
for(const file of Object.keys(manifest.files)) {
    manifest.files[file]=createHash('sha256').update(readFileSync(file)).digest('hex');
}
writeFileSync(path,JSON.stringify(manifest,null,2)+'\n');
