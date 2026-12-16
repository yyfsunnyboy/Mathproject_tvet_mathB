const assert = require('node:assert/strict');
const test = require('node:test');
const { normalizeReferenceText } = require('../static/js/math_display_normalizer.js');
const inventory = require('../configs/general_high_math2_late_verified_solutions.json').entries;
const chapters = require('../configs/general_high_math2_late_isolated_preview.json').units;
const spans = /\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|\$[^$\n]*?\$/g;

test('Math 2 reference formulas do not leak TeX when a preceding radical is typeset', () => {
    const example = '斜邊為 √74，故比例是 7/5。';
    const normalized = normalizeReferenceText(example);
    assert.match(normalized, /\\\(\\sqrt\{74\}\\\)/);
    assert.match(normalized, /\\\(\\frac\{7\}\{5\}\\\)/);
    assert.equal(normalizeReferenceText(normalized), normalized);
});

test('all reviewed late solutions contain no bare commands after display normalization', () => {
    for (const { reference_solution } of Object.values(inventory)) {
        for (const line of reference_solution) {
            const normalized = normalizeReferenceText(line);
            assert.doesNotMatch(normalized.replace(spans, ''), /\\(?:frac|sqrt|pi)\b/, line);
        }
    }
    for (const [unitIndex, question] of [[0, 6], [1, 13]]) {
        const slot = chapters[unitIndex].worksheet[question - 1];
        assert.ok(inventory[slot.example].reference_solution.length);
    }
});

const fs = require('node:fs');
const vm = require('node:vm');
const mathlive = fs.readFileSync(require.resolve('../static/js/mathlive_input.js'), 'utf8');
const keep = mathlive.match(/function keepAnswerAboveDrawer\(input, mf\) \{[\s\S]*?(?=\n    function ensureActiveTarget)/)[0];

function simulatedDrawer({ width, submitBottom, math2 = true }) {
    const scroller = {scrollTop: 0};
    const pane = {
        classList: {contains: name => math2 && name === 'math2-chapter-layout'},
        querySelector: () => ({getBoundingClientRect: () => ({top: submitBottom - 40, bottom: submitBottom, height: 40})})
    };
    const input = {isConnected: true, closest: () => pane,
        getBoundingClientRect: () => ({top: 300, bottom: 340, height: 40})};
    const context = {
        input, document: {scrollingElement: scroller}, window: {innerWidth: width, innerHeight: 768},
        STATE: {drawerOpen: true, activeInput: input, drawerEl: {getBoundingClientRect: () => ({top: 470})}},
        requestAnimationFrame: fn => fn(), getComputedStyle: () => ({overflowY: 'visible'}),
    };
    vm.runInNewContext(keep + '\nkeepAnswerAboveDrawer(input, null);', context);
    return scroller.scrollTop;
}

test('Math 2 keyboard moves both active field and page submit above the tablet drawer when they fit', () => {
    for (const width of [390, 1024]) {
        assert.equal(simulatedDrawer({width, submitBottom: 495}), 37);
    }
    assert.equal(simulatedDrawer({width: 1024, submitBottom: 790}), 0);
    assert.equal(simulatedDrawer({width: 1024, submitBottom: 495, math2: false}), 0);
});
