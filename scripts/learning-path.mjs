import { readFileSync, writeFileSync } from 'node:fs';

const devices = {
    '標準': '標準ブロックだけで実習できます。',
    '主': '拡張機能を使い、画面と同じメインスレッドで計算します。Worker は不要です。',
    Worker: '拡張機能と Web Worker を使えるブラウザーが必要です。',
    Wasm: '拡張機能、Web Worker、WebAssembly を使えるブラウザーが必要です。',
    GPU: '拡張機能と WebGPU を使います。非対応なら実験手順の保存記録を使いましょう。'
};
const escape = value => value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');

// Keep the template's chapter links, summaries, and self-checks. Add the experiment
// conditions before the build manifest is finalized. Never match by title or position.
export function addExperimentPlan() {
    const path = 'docs/learning-path.html';
    const course = JSON.parse(readFileSync('story/course.json', 'utf8'));
    experimentPlan(path, course.lessons.map(lesson => JSON.parse(readFileSync('story/' + lesson.presentation, 'utf8'))));
}

// The translated page has the same cards; `label` translates the headings and device notes.
export function experimentPlan(path, lessons, label = text => text) {
    const units = new Map(lessons.map(lesson => [lesson.id, lesson]));
    const html = readFileSync(path, 'utf8').replace(/<article>.*?<\/article>/gs, card => {
        const number = card.match(/href="talk-lessons\/index.html#chapter-(\d+)"/)?.[1];
        const lesson = units.get('parallel-' + number);
        if (!lesson || !Object.hasOwn(devices, lesson.device)) throw Error('Check learning path chapter ' + number);
        units.delete(lesson.id);
        const fields = [
            ['前提知識', lesson.requires], ['目標', lesson.goal], ['注目するブロックと設定', lesson.focus],
            ['操作', lesson.practice], ['問い', lesson.question], ['端末条件', label(devices[lesson.device])]
        ];
        const plan = fields.map(([key, value]) => {
            if (!value?.trim()) throw Error(lesson.id + ' missing ' + key);
            return '<dt>' + label(key) + '</dt><dd>' + escape(value) + '</dd>';
        }).join('');
        const practice = '<p>' + escape(lesson.practice) + '</p>';
        if (!card.includes(practice)) throw Error('Missing practice for ' + lesson.id);
        const link = '<a href="' + escape(lesson.page) + '">' + label('実験手順・解答例') + '</a>';
        return card.replace('<p>' + escape(lesson.goal) + '</p>', '').replace(practice, () => '<dl>' + plan + '</dl>' + link);
    });
    if (units.size) throw Error('Missing learning path chapters ' + [...units.keys()].join(', '));
    writeFileSync(path, html);
}
