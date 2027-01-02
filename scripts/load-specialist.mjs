// SPDX-License-Identifier: MPL-2.0
// 並列処理の講座は、生成済みの作品の台本（docs/talk-lessons）から会話を読む。
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {buildGlossary} from '@kubohiroya/turbowarp-plus-guides-template/src/specialist-glossary.mjs';

const root = fileURLToPath(new URL('../',import.meta.url));
const course = JSON.parse(readFileSync(root+'story/course.json','utf8'));
const lessons = course.lessons.map(entry=>{
    const source = readFileSync(root+'docs/talk-lessons/'+entry.id.slice(-2)+'.k4.yml','utf8');
    const doc = JSON.parse(source);
    const sections = Object.entries(doc.scenes).map(([id,actions])=>({
        id,title:doc.variables[id+'_title'],steps:actions.flatMap(action=>{
            const name = Object.keys(action)[0];
            if (!name.endsWith('.say')) return [];
            const {anchor,text} = action[name];
            return [{id:anchor,text:typeof text==='string'?text:text.map(t=>typeof t==='string'?t:t.span.text).join('')}];
        })
    }));
    return {entry,source,manifest:{title:doc.variables.title,sections}};
});
buildGlossary(root,course,lessons,process.argv.includes('--check'));
