#!/usr/bin/env node
import {cp,mkdir,readFile,writeFile} from 'node:fs/promises';
import {join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {readCourse} from './src/lesson-dsl.mjs';
import {buildTalkAssets} from './src/build-talk-assets.mjs';
import {buildDslLessons} from './src/build-dsl-lessons.mjs';
const root=process.cwd();
const [command='build',target]=process.argv.slice(2);
if(command==='init'){
    if(!target || !/^[a-z][a-z0-9-]*$/.test(target)) throw Error('init <course-id>');
    await mkdir(target);
    await cp(fileURLToPath(new URL('./starter',import.meta.url)),target,{recursive:true});
    const pkg=join(target,"package.json");
    const config=JSON.parse(await readFile(pkg,"utf8"));
    config.dependencies["@kubohiroya/turbowarp-plus-guides-template"]="file:"+relative(target,import.meta.dirname).split("\\").join("/");
    await writeFile(pkg,JSON.stringify(config,null,2)+"\n");
    const file=join(target,'story/course.json');
    const course=JSON.parse(await readFile(file,'utf8'));
    course.id=target;
    await writeFile(file,JSON.stringify(course,null,2)+'\n');
} else if(command==='prepare'){
    await import('./src/prepare.mjs');
} else if(command==='build'){
    const {course,lessons}=await readCourse(root);
    await buildTalkAssets(root,course,lessons);
    await buildDslLessons();
    const {render}=await import('./src/pages.mjs');
    await render(root,course,lessons);
} else throw Error('Use init, prepare or build');
