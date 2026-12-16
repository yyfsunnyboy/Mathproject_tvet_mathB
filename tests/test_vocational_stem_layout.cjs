const assert = require('node:assert/strict');
const test = require('node:test');
const { layout } = require('../static/js/vocational_stem_layout.js');

test('splits setup and question without dropping any information', () => {
    const input = '班上有 30 人，其中 8 人參加合唱。求參加合唱的比例。';
    assert.equal(layout(input).prose, '班上有 30 人，其中 8 人參加合唱。\n求參加合唱的比例。');
    assert.equal(layout('計算 $2 + 3$。'), null);
});

test('keeps formula punctuation, inequalities and choice labels untouched', () => {
    const input = '有 $x<2;\\text{已知}$，及 \\(a<b\\)。下列何者正確？';
    assert.equal(layout(input).prose, input.replace('。下列', '。\n下列'));
    for (const source of ['(A) 一 (B) 二', '圖(1)、圖(2) 何者正確？']) assert.equal(layout(source, { choice: true }), null);
    const display = '給定 \\[a\\text{。求解} < b\\]。試求 $b$。';
    assert.equal(layout(display).prose, display.replace('。試求', '。\n試求'));
});

test('pairs two short independent parts but separates long and dependent parts', () => {
    const source = '請作答：(1) 求總數。\n(2) 求比值。\n(3) 承上題，求機率。\n(4) 這一問內容很長。' + '計算過程'.repeat(15);
    const plan = layout(source, { multipart: true });
    assert.equal(plan.prose, '請作答：');
    assert.deepEqual(plan.rows.map(row => row.map(item => item.marker)), [['(1)', '(2)'], ['(3)'], ['(4)']]);
    assert.equal(layout('僅求 $x$。', { multipart: true }), null);
});

test('does not reparse irregular or referenced numbering, or specialize tables and emphasis', () => {
    const irregular = '設定如下：\n(1) 甲\n(1) 乙\n(2) 丙';
    assert.deepEqual(layout(irregular, { multipart: true }), { prose: irregular, rows: [] });
    assert.equal(layout('下列何者**非**正解？'), null);
    assert.equal(layout('資料如下：\n| 項目 | 次數 |'), null);
});

test('author-supplied subquestion labels and order are preserved', () => {
    const structured = { prompt: '資料如下：', items: [{ group_label: '甲', text: '求總和。' }, { group_label: '乙', text: '由上題求比值。' }] };
    const source = '資料如下：\n甲 求總和。\n乙 由上題求比值。';
    const plan = layout(source, { structured });
    assert.deepEqual(plan.rows.map(row => row.map(item => item.marker)), [['甲'], ['乙']]);
    assert.equal(layout('另一題', { structured }), null);
});

test('the remainder-theorem phone report has a true break before (2)', () => {
    const first = '(1) 已知$f(x)$除以$x^2-x$，得商式為$x-1$，餘式為$-4$，試求$f(x)$。';
    const second = '(2) 另設多項式$f(x)$除以$x^2+2x-3$得餘式為$-x-1$，試求$f(-3)$之值。';
    const plan = layout(first + second, { multipart: true });
    assert.deepEqual(plan.rows.map(row => row.map(item => item.marker)), [['(1)'], ['(2)']]);
    assert.equal(plan.rows[1][0].body, second.slice(4));
});
