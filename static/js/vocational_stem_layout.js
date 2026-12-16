(function (global) {
    'use strict';
    const compact = typeof module !== 'undefined' && module.exports
        ? require('./general_high_compact_stem.js') : global.GeneralHighCompactStem;

    function sectionBreaks(text) {
        const excluded = compact.proseMask(text);
        // Keep each setup sentence intact. Break only at clear prose transitions,
        // never at a comma, inside math, or within a numbered item.
        return text.replace(/([。；！？])[ \t　]*(?=(?:已知|若|請問|試求|試問|求(?:出)?|請(?:計算|寫出|列出|判斷|說明)|下列(?:何者|哪一)))/g,
            (matched, punctuation, offset) => excluded[offset] ? matched : punctuation + '\n');
    }

    function layout(text, { multipart = false, structured = null, choice = false } = {}) {
        const source = String(text ?? '');
        // Leave specialized typography, embedded tables and existing markup to
        // their original renderer. This feature only adds whitespace and layout.
        if (!compact || !source.trim() || /[*]{2}|^\s*\|.*\|\s*$|<\/?[a-z][^>]*>/im.test(source)) return null;

        let stem = source;
        let items = [];
        if (structured) {
            // Use the display text only if every authored marker and detail
            // survived resolution (e.g. no embedded choices were removed).
            const expected = [structured.prompt, ...structured.items.map(
                item => (item.group_label + ' ' + item.text).trim())].filter(Boolean).join('\n');
            if (expected === source && structured.items.length > 1) {
                stem = structured.prompt;
                items = structured.items.map(item => ({marker: item.group_label, body: item.text}));
            } else {
                return null;
            }
        } else if (multipart && !choice) {
            ({ stem, items } = compact.splitMultipart(source, true));
        }
        // Preserve authored newlines. Don't rewrite an existing sequence of
        // numbered clauses when we couldn't prove it represents separate items.
        const prose = !items.length && /[（(]\s*\d+\s*[)）]/.test(stem) && multipart
            ? stem : sectionBreaks(stem);
        if (!items.length && prose === source && !source.includes('\n')) return null;
        return { prose, rows: compact.pairItems(items) };
    }

    function render(element, text, options, normalize = String) {
        const plan = layout(text, options);
        if (!plan) return false;
        const doc = element.ownerDocument;
        const make = (css, value) => {
            const el = doc.createElement('span');
            el.className = 'voc-stem-' + css;
            if (value != null) el.textContent = normalize(value);
            return el;
        };
        const wrap = make('layout');
        if (plan.prose) wrap.appendChild(make('prose', plan.prose));
        for (const row of plan.rows) {
            const line = make('row');
            for (const { marker, body } of row) {
                const part = make('item');
                part.append(make('marker', marker), doc.createTextNode(' '), make('body', body));
                line.appendChild(part);
            }
            wrap.appendChild(line);
        }
        element.replaceChildren(wrap);
        return true;
    }

    const api = { layout, render };
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
    if (global) global.VocationalStemLayout = api;
})(typeof window !== 'undefined' ? window : null);
