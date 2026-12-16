(function (global) {
    'use strict';

    // Find marker boundaries only in prose. An unclosed formula stops all
    // candidate markers inside it; no attempted repair to the source formula.
    function proseMask(text) {
        const excluded = new Uint8Array(text.length);
        let close = '';
        for (let i = 0; i < text.length; i += 1) {
            const ch = text[i];
            const pair = text.slice(i, i + 2);
            if (close && text.startsWith(close, i)) {
                excluded.fill(1, i, i + close.length);
                i += close.length - 1;
                close = '';
                continue;
            }
            if (close) { excluded[i] = 1; continue; }
            if (pair === '\\(' || pair === '\\[' || pair === '$$') {
                close = pair === '\\(' ? '\\)' : pair === '\\[' ? '\\]' : '$$';
                excluded.fill(1, i, i + 2);
                i += 1;
            } else if (ch === '$' && (i === 0 || text[i - 1] !== '\\')) {
                close = '$';
                excluded[i] = 1;
            }
        }
        return excluded;
    }

    function splitMultipart(text, enabled) {
        if (!enabled) return { stem: text, items: [] };
        const mask = proseMask(text);
        const markers = [];
        for (const match of text.matchAll(/[（(][ \t]*(\d{1,2})[ \t]*[)）]/g)) {
            if (mask[match.index] || (match.index && !/[\s，。；：？！、:;!?]/.test(text[match.index - 1]))) continue;
            markers.push({ n: Number(match[1]), start: match.index, end: match.index + match[0].length, marker: match[0] });
        }
        // Repeated, interrupted or nested numbering is not safe to rearrange.
        if (markers.length < 2 || markers.some((it, i) => it.n !== i + 1)) {
            return { stem: text, items: [] };
        }
        const items = markers.map((m, i) => ({
            marker: m.marker,
            body: text.slice(m.end, markers[i + 1]?.start ?? text.length).trim(),
        }));
        if (items.some(it => !it.body)) return { stem: text, items: [] };
        return { stem: text.slice(0, markers[0].start).trimEnd(), items };
    }

    function shortIndependent(body) {
        return !/[\r\n]|承上|依上|由上|前一|上述結果|第\s*[（(]?\s*\d+\s*[）)]?\s*(?:小題|題)|先[求算].*再/.test(body)
            && [...body.replace(/\\(?:left|right)\b/g, '')].length <= 40;
    }

    function pairItems(items) {
        const rows = [];
        for (let i = 0; i < items.length; i += 1) {
            const row = [items[i]];
            if (shortIndependent(items[i].body) && items[i + 1] && shortIndependent(items[i + 1].body)) {
                row.push(items[i + 1]);
                i += 1;
            }
            rows.push(row);
        }
        return rows;
    }

    // Markdown tables from legacy generators: accept only a complete,
    // rectangular block with an explicit delimiter row; never interpret HTML.
    function tableCells(line) {
        const raw = line.trim();
        if (!raw.startsWith('|') || !raw.endsWith('|')) return null;
        const mask = proseMask(raw);
        const cells = [];
        let start = 1;
        for (let i = 1; i < raw.length; i += 1) {
            if (raw[i] === '|' && !mask[i] && raw[i - 1] !== '\\') {
                cells.push(raw.slice(start, i).trim());
                start = i + 1;
            }
        }
        return cells.length >= 2 && start === raw.length ? cells : null;
    }

    function blocks(text) {
        const lines = text.split(/\r?\n/);
        const result = [];
        let pending = [];
        const flush = () => {
            if (pending.some(line => line.trim())) result.push({ text: pending.join('\n').trim() });
            pending = [];
        };
        for (let i = 0; i < lines.length; i += 1) {
            const headers = tableCells(lines[i]);
            const separators = tableCells(lines[i + 1] || '');
            if (headers && separators?.length === headers.length && separators.every(cell => /^:?-{3,}:?$/.test(cell))) {
                const rows = [];
                let j = i + 2;
                for (; j < lines.length; j += 1) {
                    const row = tableCells(lines[j]);
                    if (!row || row.length !== headers.length) break;
                    rows.push(row);
                }
                const interrupted = j < lines.length && lines[j].trim().startsWith('|');
                if (rows.length && !interrupted) {
                    flush();
                    result.push({ headers, rows });
                    i = j - 1;
                    continue;
                }
            }
            pending.push(lines[i]);
        }
        flush();
        return result;
    }

    function appendTextOrTable(parent, text, normalize) {
        const doc = parent.ownerDocument;
        for (const block of blocks(text)) {
            if (block.text !== undefined) {
                const p = doc.createElement('div');
                p.className = 'gh-compact-prose';
                p.textContent = normalize(block.text);
                parent.appendChild(p);
                continue;
            }
            const scroller = doc.createElement('div');
            scroller.className = 'gh-stem-table-scroll';
            const table = doc.createElement('table');
            table.className = 'gh-stem-table';
            const head = table.createTHead().insertRow();
            for (const header of block.headers) {
                const cell = doc.createElement('th');
                cell.scope = 'col';
                cell.textContent = normalize(header);
                head.appendChild(cell);
            }
            const body = table.createTBody();
            for (const values of block.rows) {
                const row = body.insertRow();
                for (const value of values) row.insertCell().textContent = normalize(value);
            }
            scroller.appendChild(table);
            parent.appendChild(scroller);
        }
    }

    function render(element, text, isMultipart, normalize = String) {
        const doc = element.ownerDocument;
        const wrap = doc.createElement('div');
        wrap.className = 'gh-compact-stem';
        const { stem, items } = splitMultipart(text, isMultipart);
        appendTextOrTable(wrap, stem, normalize);
        for (const row of pairItems(items)) {
            const line = doc.createElement('div');
            line.className = 'gh-stem-row' + (row.length === 2 ? ' gh-stem-pair' : '');
            for (const item of row) {
                const node = doc.createElement('div');
                node.className = 'gh-stem-item';
                const marker = doc.createElement('span');
                marker.className = 'gh-stem-marker';
                marker.textContent = item.marker;
                const body = doc.createElement('div');
                body.className = 'gh-stem-body';
                appendTextOrTable(body, item.body, normalize);
                node.append(marker, body);
                line.appendChild(node);
            }
            wrap.appendChild(line);
        }
        element.replaceChildren(wrap);
    }

    const api = { proseMask, splitMultipart, pairItems, blocks, render };
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
    if (global) global.GeneralHighCompactStem = api;
})(typeof window !== 'undefined' ? window : null);
