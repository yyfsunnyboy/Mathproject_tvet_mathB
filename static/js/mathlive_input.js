/* MathLive WYSIWYG Input + Yes/No Tap Buttons + Bottom Drawer Virtual Math Keyboard
 * Non-invasive architecture: native <input> remains single source of truth.
 */
(function (global) {
    'use strict';

    // -------------------------------------------------------------------------
    // 1. Shared LaTeX <-> Plain Math String Converters (unit-tested)
    // -------------------------------------------------------------------------

    function readBracedGroup(str, startIndex) {
        if (startIndex >= str.length || str[startIndex] !== '{') {
            return null;
        }
        let depth = 0;
        let i = startIndex;
        for (; i < str.length; i++) {
            const ch = str[i];
            if (ch === '\\') {
                i += 1;
                continue;
            }
            if (ch === '{') {
                depth += 1;
            } else if (ch === '}') {
                depth -= 1;
                if (depth === 0) {
                    return {
                        content: str.slice(startIndex + 1, i),
                        end: i + 1,
                    };
                }
            }
        }
        return null;
    }

    function readOptionalBracketGroup(str, startIndex) {
        if (startIndex >= str.length || str[startIndex] !== '[') {
            return null;
        }
        let depth = 0;
        let i = startIndex;
        for (; i < str.length; i++) {
            const ch = str[i];
            if (ch === '[') depth += 1;
            else if (ch === ']') {
                depth -= 1;
                if (depth === 0) {
                    return {
                        content: str.slice(startIndex + 1, i),
                        end: i + 1,
                    };
                }
            }
        }
        return null;
    }

    function isSimpleNumber(s) {
        return /^[+-]?\d+(?:\.\d+)?$/.test(s);
    }

    function isPositiveNumber(s) {
        return /^\d+(?:\.\d+)?$/.test(s);
    }

    function isSimpleAtom(s) {
        return /^(?:\d+(?:\.\d+)?|[a-zA-Z])$/.test(s);
    }

    function replaceFractions(str) {
        let out = '';
        let i = 0;
        while (i < str.length) {
            const m = str.slice(i).match(/^\\(?:d|t)?frac(?![a-zA-Z])/);
            if (m) {
                let pos = i + m[0].length;
                while (pos < str.length && str[pos] === ' ') pos += 1;
                const numGrp = readBracedGroup(str, pos);
                if (numGrp) {
                    let pos2 = numGrp.end;
                    while (pos2 < str.length && str[pos2] === ' ') pos2 += 1;
                    const denGrp = readBracedGroup(str, pos2);
                    if (denGrp) {
                        const num = mathliveLatexToPlain(numGrp.content).trim();
                        const den = mathliveLatexToPlain(denGrp.content).trim();
                        if (isSimpleNumber(num) && isPositiveNumber(den)) {
                            out += `${num}/${den}`;
                        } else {
                            out += `(${num})/(${den})`;
                        }
                        i = denGrp.end;
                        continue;
                    }
                }
            }
            out += str[i];
            i += 1;
        }
        return out;
    }

    function replaceRoots(str) {
        let out = '';
        let i = 0;
        while (i < str.length) {
            if (str.startsWith('\\sqrt', i) && !/[a-zA-Z]/.test(str[i + 5] || '')) {
                let pos = i + 5;
                while (pos < str.length && str[pos] === ' ') pos += 1;
                const optGrp = readOptionalBracketGroup(str, pos);
                if (optGrp) {
                    pos = optGrp.end;
                    while (pos < str.length && str[pos] === ' ') pos += 1;
                }
                const argGrp = readBracedGroup(str, pos);
                if (argGrp) {
                    const inner = mathliveLatexToPlain(argGrp.content).trim();
                    if (optGrp) {
                        const deg = mathliveLatexToPlain(optGrp.content).trim();
                        out += `(${inner})^(1/${deg})`;
                    } else {
                        out += `sqrt(${inner})`;
                    }
                    i = argGrp.end;
                    continue;
                }
            }
            out += str[i];
            i += 1;
        }
        return out;
    }

    function replaceExponents(str) {
        let out = '';
        let i = 0;
        while (i < str.length) {
            if (str[i] === '^') {
                let pos = i + 1;
                while (pos < str.length && str[pos] === ' ') pos += 1;
                const expGrp = readBracedGroup(str, pos);
                if (expGrp) {
                    const exp = mathliveLatexToPlain(expGrp.content).trim();
                    if (isSimpleAtom(exp)) {
                        out += `^${exp}`;
                    } else {
                        out += `^(${exp})`;
                    }
                    i = expGrp.end;
                    continue;
                }
            }
            out += str[i];
            i += 1;
        }
        return out;
    }

    function mathliveLatexToPlain(latex) {
        if (latex == null) return '';
        let s = String(latex).trim();
        if (!s) return '';

        // Strip placeholders and display directives
        s = s.replace(/\\placeholder\{[^}]*\}/g, '');
        s = s.replace(/\\(?:displaystyle|textstyle|scriptstyle|scriptscriptstyle)\b/g, '');
        s = s.replace(/\\(?:quad|qquad|,|;|!|:|\s)/g, ' ');
        s = s.replace(/~/g, ' ');

        // Normalize delimiters
        s = s.replace(/\\left\s*\(/g, '(').replace(/\\right\s*\)/g, ')');
        s = s.replace(/\\left\s*\[/g, '[').replace(/\\right\s*\]/g, ']');
        s = s.replace(/\\left\s*\|/g, '|').replace(/\\right\s*\|/g, '|');
        s = s.replace(/\\left\s*\\\{/g, '{').replace(/\\right\s*\\\}/g, '}');
        s = s.replace(/\\left\s*\./g, '').replace(/\\right\s*\./g, '');

        // Recursively handle fractions, roots, exponents
        s = replaceFractions(s);
        s = replaceRoots(s);
        s = replaceExponents(s);

        // Operators, constants, functions, relations
        s = s.replace(/\\(?:cdot|times)\b/g, '*');
        s = s.replace(/\\div\b/g, '/');
        s = s.replace(/\\pm\b/g, '+-');
        s = s.replace(/\\(?:leq|le)\b/g, '<=');
        s = s.replace(/\\(?:geq|ge)\b/g, '>=');
        s = s.replace(/\\(?:neq|ne)\b/g, '!=');
        s = s.replace(/\\infty\b/g, 'oo');
        s = s.replace(/\\(?:emptyset|varnothing)\b/g, '∅');
        s = s.replace(/\\pi\b/g, 'pi');
        s = s.replace(/\\theta\b/g, 'theta');
        s = s.replace(/\\(sin|cos|tan|cot|sec|csc|log|ln)\b/g, '$1');
        s = s.replace(/\\operatorname\{([^}]*)\}/g, '$1');
        s = s.replace(/\\mathrm\{([^}]*)\}/g, '$1');
        s = s.replace(/\\text\{([^}]*)\}/g, '$1');

        // Normalize unicode minus and spaces
        s = s.replace(/[−－]/g, '-').replace(/＋/g, '+').replace(/，/g, ',');
        // Clean stray grouping braces when no LaTeX commands remain
        s = s.replace(/\{([^{}]+)\}/g, '$1');
        s = s.replace(/\s+/g, '');
        return s;
    }

    function plainToMathliveLatex(plain) {
        if (plain == null) return '';
        let s = String(plain).trim();
        if (!s) return '';
        s = s.replace(/\bpi\b/g, '\\pi');
        s = s.replace(/∅/g, '\\emptyset ');
        s = s.replace(/\btheta\b/g, '\\theta');
        s = s.replace(/sqrt\(([^()]+)\)/g, '\\sqrt{$1}');
        s = s.replace(/\^\(([^()]+)\)/g, '^{$1}');
        s = s.replace(/\^([0-9a-zA-Z]+)/g, '^{$1}');
        s = s.replace(/<=/g, '\\le ').replace(/>=/g, '\\ge ').replace(/!=/g, '\\ne ');
        s = s.replace(/\+-/g, '\\pm ');
        s = s.replace(/\*/g, '\\cdot ');
        return s;
    }

    global.mathliveLatexToPlain = mathliveLatexToPlain;
    global.plainToMathliveLatex = plainToMathliveLatex;

    // Allow CommonJS import in tests if present
    if (typeof module !== 'undefined' && module.exports) {
        module.exports = { mathliveLatexToPlain, plainToMathliveLatex };
    }

    if (typeof document === 'undefined' || typeof window === 'undefined') {
        return;
    }

    // -------------------------------------------------------------------------
    // 2. Runtime Controller: MathLive Overlay + Yes/No Buttons + Bottom Drawer
    // -------------------------------------------------------------------------

    const STATE = {
        plainMode: false,
        drawerOpen: false,
        activeTab: 'poly',
        activeInput: null,
        activeMathField: null,
        lastFocusedInput: null,
        inputToField: new WeakMap(),
        inputToYesNo: new WeakMap(),
        fieldToInput: new WeakMap(),
        isSyncingFromField: false,
        drawerEl: null,
        smartBarEl: null,
        primaryVarKeyBtn: null,
        primaryVar: 'x',
        observer: null,
        initialized: false,
    };

    function isTouchDevice() {
        try {
            if (window.matchMedia && window.matchMedia('(pointer: coarse)').matches) return true;
        } catch (_e) { /* ignore */ }
        return ('ontouchstart' in window) || (navigator.maxTouchPoints > 0);
    }

    function isMathLiveAvailable() {
        return typeof window.customElements !== 'undefined' && Boolean(window.customElements.get('math-field'));
    }

    function getCurrentQuestionPayload() {
        return window.currentQuestion || null;
    }

    function getQuestionStemText() {
        const cq = getCurrentQuestionPayload();
        const raw = (cq && (cq.question_text || cq.question)) || '';
        const domEl = document.getElementById('question-text');
        const domTxt = domEl ? (domEl.innerText || domEl.textContent || '') : '';
        return `${raw}\n${domTxt}`;
    }

    function isSingleChoiceQuestion() {
        const cq = getCurrentQuestionPayload();
        if (!cq) return false;
        const mode = String(cq.presentation_mode || cq.response_mode || cq.interaction_type || '').toLowerCase();
        if (mode === 'single_choice' || mode === 'multiple_choice') return true;
        const choicesContainer = document.getElementById('choices-container');
        if (choicesContainer && choicesContainer.style.display !== 'none' && choicesContainer.children.length > 0) {
            return true;
        }
        return false;
    }

    function isYesNoQuestion(inputEl) {
        const cq = getCurrentQuestionPayload();
        if (cq) {
            const ptid = String(cq.problem_type_id || '').toLowerCase();
            if (ptid === 'factor_theorem_check_linear') return true;
            const ac = cq.answer_contract || {};
            if (Array.isArray(ac.parts) && ac.parts.length > 0) {
                const fieldKey = inputEl && inputEl.dataset ? inputEl.dataset.fieldKey : '';
                const matched = fieldKey
                    ? ac.parts.find((p) => String(p.key || p.field_key || '') === fieldKey)
                    : ac.parts[0];
                if (matched) {
                    const exp = String(matched.expected_answer || '').trim();
                    if (exp === '是' || exp === '否') return true;
                }
            }
            const ans = cq.answer;
            if (ans === '是' || ans === '否') return true;
            if (ans && typeof ans === 'object') {
                const vals = Object.values(ans).map((v) => String(v || '').trim());
                if (vals.length > 0 && vals.every((v) => v === '是' || v === '否')) return true;
            }
        }
        const stem = getQuestionStemText();
        if (/判斷下列各式是否為|是否為.{0,12}因式|是否正確/.test(stem)) {
            return true;
        }
        return false;
    }

    function isManagedInput(el) {
        if (!el || el.tagName !== 'INPUT') return false;
        if (el.id === 'answer-input') return true;
        if (el.classList.contains('multi-part-input')) return true;
        if (el.classList.contains('table-fill-input')) return true;
        return false;
    }

    function getAllActiveAnswerInputs() {
        const list = [];
        const single = document.getElementById('answer-input');
        if (single && !single.disabled && single.style.display !== 'none') {
            list.push(single);
        }
        const sq = document.getElementById('subquestions-container');
        if (sq && sq.style.display !== 'none') {
            sq.querySelectorAll('input.multi-part-input, input.table-fill-input').forEach((inp) => {
                if (!inp.disabled) list.push(inp);
            });
        }
        const qmc = document.getElementById('question-media-container');
        if (qmc) {
            qmc.querySelectorAll('input.table-fill-input').forEach((inp) => {
                if (!inp.disabled && list.indexOf(inp) === -1) list.push(inp);
            });
        }
        return list;
    }

    function setNativeInputValue(input, nextVal) {
        const strVal = nextVal == null ? '' : String(nextVal);
        if (input.value !== strVal) {
            const desc = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
            if (desc && desc.set) {
                desc.set.call(input, strVal);
            } else {
                input.value = strVal;
            }
        }
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.dispatchEvent(new Event('change', { bubbles: true }));
    }

    // -------------------------------------------------------------------------
    // 3. Smart Context Scanner (extracts variables/functions from question stem)
    // -------------------------------------------------------------------------

    function detectSmartChipsFromStem() {
        const stem = getQuestionStemText();
        const chips = [];
        const seen = new Set();
        const add = (label, latex, plain) => {
            if (seen.has(label)) return;
            seen.add(label);
            chips.push({ label, latex, plain });
        };

        if (/f\s*(?:\\left)?\s*\(/.test(stem)) add('f(', 'f(#0)', 'f(');
        if (/g\s*(?:\\left)?\s*\(/.test(stem)) add('g(', 'g(#0)', 'g(');
        if (/P\s*(?:\\left)?\s*\(/.test(stem)) add('P(', 'P(#0)', 'P(');

        // Scan for common secondary variables beyond x
        const varCandidates = ['y', 't', 'a', 'b', 'c', 'k', 'n', 'm'];
        let primaryVar = 'x';
        const hasX = /(?<![a-zA-Z\\])x(?![a-zA-Z])/.test(stem);
        const hasY = /(?<![a-zA-Z\\])y(?![a-zA-Z])/.test(stem);
        const hasT = /(?<![a-zA-Z\\])t(?![a-zA-Z])/.test(stem);
        if (!hasX && hasY) primaryVar = 'y';
        else if (!hasX && hasT) primaryVar = 't';

        varCandidates.forEach((v) => {
            if (v === primaryVar) return;
            const re = new RegExp(`(?<![a-zA-Z\\\\])${v}(?![a-zA-Z])`);
            if (re.test(stem)) {
                add(v, v, v);
            }
        });

        if (/\\pi|π/.test(stem)) add('π', '\\pi', 'pi');
        if (/\\sqrt|√/.test(stem)) add('√', '\\sqrt{#0}', 'sqrt(');

        return { primaryVar, chips: chips.slice(0, 6) };
    }

    function refreshSmartBar() {
        if (!STATE.smartBarEl) return;
        const { primaryVar, chips } = detectSmartChipsFromStem();
        STATE.primaryVar = primaryVar;

        // Only rebuild when the stem-derived content actually changed.
        const key = `${primaryVar}|${chips.map((c) => c.label).join(',')}`;
        if (STATE.smartKey === key) return;
        STATE.smartKey = key;

        if (STATE.primaryVarKeyBtn) {
            STATE.primaryVarKeyBtn.textContent = primaryVar;
            STATE.primaryVarKeyBtn.dataset.latex = primaryVar;
            STATE.primaryVarKeyBtn.dataset.plain = primaryVar;
        }

        STATE.smartBarEl.innerHTML = '';
        chips.forEach((item) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'ml-smart-chip';
            btn.textContent = item.label;
            btn.dataset.latex = item.latex;
            btn.dataset.plain = item.plain;
            btn.addEventListener('pointerdown', (e) => {
                e.preventDefault();
                insertIntoActiveTarget(item.latex, item.plain);
            });
            STATE.smartBarEl.appendChild(btn);
        });
    }

    // -------------------------------------------------------------------------
    // 4. Yes / No Tap Buttons Mounting
    // -------------------------------------------------------------------------

    function syncYesNoSelection(input) {
        const group = STATE.inputToYesNo.get(input);
        if (!group) return;
        const val = String(input.value || '').trim();
        group.querySelectorAll('.ml-yesno-btn').forEach((btn) => {
            btn.classList.toggle('selected', btn.dataset.val === val);
        });
    }

    function mountYesNoButtons(input) {
        // Clean any math-field if previously attached
        unmountMathField(input);

        let group = STATE.inputToYesNo.get(input);
        if (!group) {
            group = document.createElement('div');
            group.className = 'ml-yesno-group';
            ['是', '否'].forEach((label) => {
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'ml-yesno-btn';
                btn.textContent = label;
                btn.dataset.val = label;
                btn.addEventListener('click', () => {
                    setNativeInputValue(input, label);
                    syncYesNoSelection(input);
                });
                group.appendChild(btn);
            });
            STATE.inputToYesNo.set(input, group);
        }

        if (!group.isConnected && input.parentNode) {
            input.parentNode.insertBefore(group, input.nextSibling);
        }
        setClassIfChanged(input, 'ml-source-hidden', true);
        syncYesNoSelection(input);
    }

    function unmountYesNoButtons(input) {
        const group = STATE.inputToYesNo.get(input);
        if (group && group.parentNode) {
            group.parentNode.removeChild(group);
        }
        STATE.inputToYesNo.delete(input);
    }

    // -------------------------------------------------------------------------
    // 5. MathLive <math-field> Overlay Mounting & Two-Way Sync
    // -------------------------------------------------------------------------

    // classList.add/toggle of an already-present class still queues a DOM mutation record,
    // so every write must be guarded or MutationObserver callbacks will loop every frame.
    function setClassIfChanged(el, cls, on) {
        if (!el) return;
        const want = Boolean(on);
        if (el.classList.contains(cls) === want) return;
        if (want) el.classList.add(cls);
        else el.classList.remove(cls);
    }

    function syncFieldClassesFromInput(input, mf) {
        if (!input || !mf) return;
        ['table-fill-input-wide', 'table-fill-correct', 'table-fill-incorrect', 'table-fill-missing'].forEach((cls) => {
            setClassIfChanged(mf, cls, input.classList.contains(cls));
        });
    }

    function mountMathField(input) {
        unmountYesNoButtons(input);
        if (STATE.plainMode || !isMathLiveAvailable() || input.disabled) {
            unmountMathField(input);
            return;
        }

        let mf = STATE.inputToField.get(input);
        if (!mf) {
            mf = document.createElement('math-field');
            mf.className = 'ml-practice-field';
            if (input.id === 'answer-input') {
                mf.classList.add('ml-variant-single');
            } else if (input.classList.contains('table-fill-input')) {
                mf.classList.add('ml-variant-table');
            } else {
                mf.classList.add('ml-variant-multipart');
            }

            // Disable MathLive's built-in virtual keyboard & suppress iOS native keyboard
            mf.mathVirtualKeyboardPolicy = 'manual';
            mf.setAttribute('math-virtual-keyboard-policy', 'manual');
            if (isTouchDevice()) {
                mf.setAttribute('inputmode', 'none');
            }
            if (input.placeholder) {
                mf.setAttribute('placeholder', input.placeholder);
            }
            if (input.dataset.fieldKey) {
                mf.dataset.fieldKey = input.dataset.fieldKey;
            }

            mf.addEventListener('input', () => {
                STATE.isSyncingFromField = true;
                try {
                    const plain = mathliveLatexToPlain(mf.value || '');
                    setNativeInputValue(input, plain);
                } finally {
                    STATE.isSyncingFromField = false;
                }
            });

            mf.addEventListener('focus', () => {
                setActiveTarget(input, mf);
                if (isTouchDevice()) {
                    openDrawer();
                }
            });

            mf.addEventListener('pointerdown', () => {
                setActiveTarget(input, mf);
                if (isTouchDevice()) {
                    openDrawer();
                }
            });

            mf.addEventListener('keydown', (e) => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    triggerSubmit();
                }
            });

            // Observe class changes on native input (e.g., grading green/red borders)
            const clsObserver = new MutationObserver(() => syncFieldClassesFromInput(input, mf));
            clsObserver.observe(input, { attributes: true, attributeFilter: ['class', 'disabled', 'style'] });
            mf._mlClsObserver = clsObserver;

            STATE.inputToField.set(input, mf);
            STATE.fieldToInput.set(mf, input);
        }

        syncFieldClassesFromInput(input, mf);
        if (!mf.isConnected && input.parentNode) {
            input.parentNode.insertBefore(mf, input.nextSibling);
        }
        setClassIfChanged(input, 'ml-source-hidden', true);

        // Compare in PLAIN space (native input is the source of truth).
        // Comparing LaTeX here would rewrite e.g. "x^2" -> "x^{2}" and reset the caret.
        const currentPlain = String(input.value || '').trim();
        if (mathliveLatexToPlain(mf.value || '') !== currentPlain) {
            try {
                mf.setValue(plainToMathliveLatex(currentPlain), { silenceNotifications: true });
            } catch (_e) {
                mf.value = plainToMathliveLatex(currentPlain);
            }
        }
    }

    function unmountMathField(input) {
        const mf = STATE.inputToField.get(input);
        if (mf) {
            if (mf._mlClsObserver) {
                try { mf._mlClsObserver.disconnect(); } catch (_e) { /* ignore */ }
            }
            if (mf.parentNode) {
                mf.parentNode.removeChild(mf);
            }
            if (STATE.activeMathField === mf) {
                STATE.activeMathField = null;
            }
            STATE.inputToField.delete(input);
            STATE.fieldToInput.delete(mf);
        }
        setClassIfChanged(input, 'ml-source-hidden', false);
    }

    function setActiveTarget(input, mf) {
        if (STATE.activeMathField && STATE.activeMathField !== mf) {
            STATE.activeMathField.classList.remove('ml-active-field');
        }
        STATE.activeInput = input || null;
        STATE.lastFocusedInput = input || STATE.lastFocusedInput;
        STATE.activeMathField = mf || (input ? STATE.inputToField.get(input) || null : null);
        if (STATE.activeMathField) {
            STATE.activeMathField.classList.add('ml-active-field');
        }
    }

    function ensureActiveTarget() {
        if (STATE.activeInput && STATE.activeInput.isConnected && !STATE.activeInput.disabled) {
            return { input: STATE.activeInput, mf: STATE.inputToField.get(STATE.activeInput) || null };
        }
        const inputs = getAllActiveAnswerInputs();
        if (inputs.length > 0) {
            const first = inputs[0];
            const mf = STATE.inputToField.get(first) || null;
            setActiveTarget(first, mf);
            return { input: first, mf };
        }
        return { input: null, mf: null };
    }

    function focusNextField() {
        const inputs = getAllActiveAnswerInputs();
        if (inputs.length === 0) return;
        const idx = STATE.activeInput ? inputs.indexOf(STATE.activeInput) : -1;
        const nextIdx = (idx + 1) % inputs.length;
        const nextInput = inputs[nextIdx];
        const nextMf = STATE.inputToField.get(nextInput) || null;
        setActiveTarget(nextInput, nextMf);
        if (nextMf) {
            try { nextMf.focus(); } catch (_e) { /* ignore */ }
        } else {
            try { nextInput.focus(); } catch (_e) { /* ignore */ }
        }
    }

    function triggerSubmit() {
        closeDrawer();
        const btn = document.getElementById('submit-button');
        if (btn && !btn.disabled) {
            btn.click();
        }
    }

    // -------------------------------------------------------------------------
    // 6. Insert / Command Helpers (works in both MathLive & Plain modes)
    // -------------------------------------------------------------------------

    function insertPlainIntoInput(input, token) {
        if (!input || input.disabled) return;
        const start = input.selectionStart == null ? input.value.length : input.selectionStart;
        const end = input.selectionEnd == null ? start : input.selectionEnd;
        const before = input.value.slice(0, start);
        const after = input.value.slice(end);
        const nextVal = before + token + after;
        setNativeInputValue(input, nextVal);
        const caret = start + token.length;
        try {
            input.focus();
            input.setSelectionRange(caret, caret);
        } catch (_e) { /* ignore */ }
    }

    function insertIntoActiveTarget(latexSnippet, plainSnippet) {
        const { input, mf } = ensureActiveTarget();
        if (!input) return;
        if (mf && !STATE.plainMode && isMathLiveAvailable()) {
            try {
                mf.focus();
                mf.executeCommand(['insert', latexSnippet, { insertionMode: 'replaceSelection', selectionMode: 'placeholder' }]);
                // Sync immediately in case executeCommand doesn't fire input synchronously
                const plain = mathliveLatexToPlain(mf.value || '');
                setNativeInputValue(input, plain);
            } catch (_e) {
                insertPlainIntoInput(input, plainSnippet != null ? plainSnippet : mathliveLatexToPlain(latexSnippet));
            }
        } else {
            insertPlainIntoInput(input, plainSnippet != null ? plainSnippet : mathliveLatexToPlain(latexSnippet));
        }
    }

    function runDrawerCommand(cmd) {
        const { input, mf } = ensureActiveTarget();
        if (cmd === 'next') {
            focusNextField();
            return;
        }
        if (cmd === 'submit') {
            triggerSubmit();
            return;
        }
        if (cmd === 'collapse') {
            closeDrawer();
            return;
        }
        if (!input) return;

        if (mf && !STATE.plainMode && isMathLiveAvailable()) {
            try {
                mf.focus();
                if (cmd === 'backspace') {
                    mf.executeCommand('deleteBackward');
                } else if (cmd === 'left') {
                    mf.executeCommand('moveToPreviousChar');
                } else if (cmd === 'right') {
                    mf.executeCommand('moveToNextChar');
                }
                const plain = mathliveLatexToPlain(mf.value || '');
                setNativeInputValue(input, plain);
            } catch (_e) { /* ignore */ }
            return;
        }

        // Plain input fallback
        if (cmd === 'backspace') {
            const start = input.selectionStart == null ? input.value.length : input.selectionStart;
            const end = input.selectionEnd == null ? start : input.selectionEnd;
            if (start !== end) {
                setNativeInputValue(input, input.value.slice(0, start) + input.value.slice(end));
                try { input.setSelectionRange(start, start); } catch (_e) { /* ignore */ }
            } else if (start > 0) {
                setNativeInputValue(input, input.value.slice(0, start - 1) + input.value.slice(end));
                try { input.setSelectionRange(start - 1, start - 1); } catch (_e) { /* ignore */ }
            }
        } else if (cmd === 'left' || cmd === 'right') {
            const pos = input.selectionStart == null ? input.value.length : input.selectionStart;
            const nextPos = cmd === 'left' ? Math.max(0, pos - 1) : Math.min(input.value.length, pos + 1);
            try {
                input.focus();
                input.setSelectionRange(nextPos, nextPos);
            } catch (_e) { /* ignore */ }
        }
    }

    // -------------------------------------------------------------------------
    // 7. Build Fixed Bottom Drawer (3 Tabs + Smart Bar + Fixed Actions)
    // -------------------------------------------------------------------------

    function makeKeyButton(spec) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'ml-key' + (spec.cls ? ` ${spec.cls}` : '');
        btn.textContent = spec.label;
        if (spec.title) btn.title = spec.title;
        if (spec.isPrimaryVar) {
            STATE.primaryVarKeyBtn = btn;
        }
        btn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            if (spec.cmd) {
                runDrawerCommand(spec.cmd);
            } else {
                const latex = btn.dataset.latex != null ? btn.dataset.latex : spec.latex;
                const plain = btn.dataset.plain != null ? btn.dataset.plain : spec.plain;
                insertIntoActiveTarget(latex, plain);
            }
        });
        return btn;
    }

    function buildKeyRows(container, rows) {
        rows.forEach((row) => {
            const rowEl = document.createElement('div');
            rowEl.className = 'ml-key-row';
            row.forEach((spec) => rowEl.appendChild(makeKeyButton(spec)));
            container.appendChild(rowEl);
        });
    }

    function ensureDrawerBuilt() {
        if (STATE.drawerEl) return STATE.drawerEl;

        const drawer = document.createElement('div');
        drawer.id = 'ml-math-drawer';
        drawer.className = 'ml-math-drawer';
        drawer.setAttribute('role', 'region');
        drawer.setAttribute('aria-label', '虛擬數學鍵盤');

        const inner = document.createElement('div');
        inner.className = 'ml-drawer-inner';

        // Top bar: tabs + smart bar + fixed actions (下一格, 提交, 收合)
        const topbar = document.createElement('div');
        topbar.className = 'ml-drawer-topbar';

        const leftBar = document.createElement('div');
        leftBar.className = 'ml-drawer-left-bar';

        const tabs = document.createElement('div');
        tabs.className = 'ml-drawer-tabs';
        const tabDefs = [
            { id: 'poly', label: '多項式' },
            { id: 'abc', label: 'ABC' },
            { id: 'fn', label: '函數/符號' },
        ];
        tabDefs.forEach((td) => {
            const tb = document.createElement('button');
            tb.type = 'button';
            tb.className = 'ml-drawer-tab' + (td.id === STATE.activeTab ? ' active' : '');
            tb.textContent = td.label;
            tb.dataset.tab = td.id;
            tb.addEventListener('pointerdown', (e) => {
                e.preventDefault();
                switchDrawerTab(td.id);
            });
            tabs.appendChild(tb);
        });
        leftBar.appendChild(tabs);

        const smartBar = document.createElement('div');
        smartBar.className = 'ml-smart-bar';
        smartBar.setAttribute('aria-label', '本題快捷變數');
        STATE.smartBarEl = smartBar;
        leftBar.appendChild(smartBar);

        const actions = document.createElement('div');
        actions.className = 'ml-drawer-actions';
        [
            { label: '下一格 ⇥', cls: 'ml-action-next', cmd: 'next' },
            { label: '提交 ✓', cls: 'ml-action-submit', cmd: 'submit' },
            { label: '收合 ▾', cls: '', cmd: 'collapse' },
        ].forEach((act) => {
            const b = document.createElement('button');
            b.type = 'button';
            b.className = `ml-action-btn ${act.cls}`.trim();
            b.textContent = act.label;
            b.addEventListener('pointerdown', (e) => {
                e.preventDefault();
                runDrawerCommand(act.cmd);
            });
            actions.appendChild(b);
        });

        topbar.appendChild(leftBar);
        topbar.appendChild(actions);
        inner.appendChild(topbar);

        // Panel 1: Polynomial / Numbers (default)
        const panelPoly = document.createElement('div');
        panelPoly.className = 'ml-drawer-panel active';
        panelPoly.dataset.panel = 'poly';
        buildKeyRows(panelPoly, [
            [
                { label: '7', latex: '7', plain: '7' },
                { label: '8', latex: '8', plain: '8' },
                { label: '9', latex: '9', plain: '9' },
                { label: 'x', latex: 'x', plain: 'x', cls: 'ml-key-op', isPrimaryVar: true },
                { label: 'x²', latex: 'x^{2}', plain: 'x^2', cls: 'ml-key-op' },
                { label: 'x³', latex: 'x^{3}', plain: 'x^3', cls: 'ml-key-op' },
                { label: '□ⁿ', latex: '^{#0}', plain: '^', cls: 'ml-key-op' },
                { label: '⌫', cmd: 'backspace', cls: 'ml-key-danger' },
            ],
            [
                { label: '4', latex: '4', plain: '4' },
                { label: '5', latex: '5', plain: '5' },
                { label: '6', latex: '6', plain: '6' },
                { label: '+', latex: '+', plain: '+', cls: 'ml-key-op' },
                { label: '−', latex: '-', plain: '-', cls: 'ml-key-op' },
                { label: 'a/b', latex: '\\frac{#@}{#0}', plain: '/', cls: 'ml-key-op' },
                { label: '√', latex: '\\sqrt{#0}', plain: 'sqrt(', cls: 'ml-key-op' },
                { label: '(', latex: '(', plain: '(', cls: 'ml-key-fn' },
            ],
            [
                { label: '1', latex: '1', plain: '1' },
                { label: '2', latex: '2', plain: '2' },
                { label: '3', latex: '3', plain: '3' },
                { label: '0', latex: '0', plain: '0' },
                { label: ',', latex: ',', plain: ',', cls: 'ml-key-fn' },
                { label: ')', latex: ')', plain: ')', cls: 'ml-key-fn' },
                { label: '←', cmd: 'left', cls: 'ml-key-fn' },
                { label: '→', cmd: 'right', cls: 'ml-key-fn' },
            ],
        ]);
        inner.appendChild(panelPoly);

        // Panel 2: Full ABC Variables (a-z + f(, g()
        const panelAbc = document.createElement('div');
        panelAbc.className = 'ml-drawer-panel';
        panelAbc.dataset.panel = 'abc';
        buildKeyRows(panelAbc, [
            ['q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'].map((ch) => ({ label: ch, latex: ch, plain: ch })),
            ['a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l'].map((ch) => ({ label: ch, latex: ch, plain: ch })),
            [
                ...['z', 'x', 'c', 'v', 'b', 'n', 'm'].map((ch) => ({ label: ch, latex: ch, plain: ch })),
                { label: 'f(', latex: 'f(#0)', plain: 'f(', cls: 'ml-key-op' },
                { label: 'g(', latex: 'g(#0)', plain: 'g(', cls: 'ml-key-op' },
                { label: '⌫', cmd: 'backspace', cls: 'ml-key-danger' },
            ],
        ]);
        inner.appendChild(panelAbc);

        // Panel 3: Functions / Symbols
        const panelFn = document.createElement('div');
        panelFn.className = 'ml-drawer-panel';
        panelFn.dataset.panel = 'fn';
        buildKeyRows(panelFn, [
            [
                { label: 'π', latex: '\\pi', plain: 'pi', cls: 'ml-key-op' },
                { label: 'θ', latex: '\\theta', plain: 'theta', cls: 'ml-key-op' },
                { label: 'sin', latex: '\\sin(#0)', plain: 'sin(', cls: 'ml-key-fn' },
                { label: 'cos', latex: '\\cos(#0)', plain: 'cos(', cls: 'ml-key-fn' },
                { label: 'tan', latex: '\\tan(#0)', plain: 'tan(', cls: 'ml-key-fn' },
                { label: 'log', latex: '\\log(#0)', plain: 'log(', cls: 'ml-key-fn' },
            ],
            [
                { label: '≤', latex: '\\le', plain: '<=', cls: 'ml-key-op' },
                { label: '≥', latex: '\\ge', plain: '>=', cls: 'ml-key-op' },
                { label: '≠', latex: '\\ne', plain: '!=', cls: 'ml-key-op' },
                { label: '±', latex: '\\pm', plain: '+-', cls: 'ml-key-op' },
                { label: '∞', latex: '\\infty', plain: 'oo', cls: 'ml-key-op' },
                { label: '∅', title: '空集合（無解）', latex: '\\emptyset', plain: '∅', cls: 'ml-key-op' },
                { label: '⌫', cmd: 'backspace', cls: 'ml-key-danger' },
            ],
            [
                { label: 'a/b', latex: '\\frac{#@}{#0}', plain: '/', cls: 'ml-key-op' },
                { label: '√', latex: '\\sqrt{#0}', plain: 'sqrt(', cls: 'ml-key-op' },
                { label: '□ⁿ', latex: '^{#0}', plain: '^', cls: 'ml-key-op' },
                { label: '(', latex: '(', plain: '(', cls: 'ml-key-fn' },
                { label: ')', latex: ')', plain: ')', cls: 'ml-key-fn' },
                { label: '←', cmd: 'left', cls: 'ml-key-fn' },
                { label: '→', cmd: 'right', cls: 'ml-key-fn' },
            ],
        ]);
        inner.appendChild(panelFn);

        drawer.appendChild(inner);
        document.body.appendChild(drawer);
        STATE.drawerEl = drawer;
        if (typeof ResizeObserver === 'function') {
            STATE.drawerSizeObserver = new ResizeObserver(syncDrawerSpace);
            STATE.drawerSizeObserver.observe(drawer);
        } else {
            window.addEventListener('resize', syncDrawerSpace);
        }
        return drawer;
    }

    function switchDrawerTab(tabId) {
        STATE.activeTab = tabId;
        if (!STATE.drawerEl) return;
        STATE.drawerEl.querySelectorAll('.ml-drawer-tab').forEach((tb) => {
            tb.classList.toggle('active', tb.dataset.tab === tabId);
        });
        STATE.drawerEl.querySelectorAll('.ml-drawer-panel').forEach((p) => {
            p.classList.toggle('active', p.dataset.panel === tabId);
        });
    }

    function syncDrawerSpace() {
        if (STATE.drawerOpen && STATE.drawerEl) {
            document.body.style.setProperty('--ml-drawer-space', STATE.drawerEl.offsetHeight + 'px');
        } else {
            document.body.style.removeProperty('--ml-drawer-space');
        }
    }

    function openDrawer() {
        ensureDrawerBuilt();
        refreshSmartBar();
        STATE.drawerOpen = true;
        STATE.drawerEl.classList.add('ml-drawer-open');
        syncDrawerSpace();
        updateToolbarState();
    }

    function closeDrawer() {
        STATE.drawerOpen = false;
        if (STATE.drawerEl) {
            STATE.drawerEl.classList.remove('ml-drawer-open');
        }
        syncDrawerSpace();
        updateToolbarState();
    }

    function toggleDrawer() {
        if (STATE.drawerOpen) closeDrawer();
        else openDrawer();
    }

    function setPlainMode(enabled) {
        STATE.plainMode = Boolean(enabled);
        if (STATE.plainMode) {
            closeDrawer();
        }
        refreshAllInputs();
        updateToolbarState();
    }

    // -------------------------------------------------------------------------
    // 8. Compact Trigger Bar in #answer-math-hints + Plain Hints Focus Tracking
    // -------------------------------------------------------------------------

    function setupToolbar() {
        const hints = document.getElementById('answer-math-hints');
        if (!hints || hints.dataset.mlUpgraded === '1') return;
        hints.dataset.mlUpgraded = '1';

        // Wrap existing plain chips so they show when in plain mode or degraded
        const plainWrap = document.createElement('span');
        plainWrap.className = 'ml-plain-chips-wrap';
        while (hints.firstChild) {
            plainWrap.appendChild(hints.firstChild);
        }

        const controls = document.createElement('span');
        controls.className = 'ml-toolbar-controls';

        const kbBtn = document.createElement('button');
        kbBtn.type = 'button';
        kbBtn.id = 'ml-toggle-drawer-btn';
        kbBtn.className = 'ml-toolbar-btn';
        kbBtn.textContent = '⌨️ 數學鍵盤';
        kbBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            ensureActiveTarget();
            toggleDrawer();
        });

        const modeBtn = document.createElement('button');
        modeBtn.type = 'button';
        modeBtn.id = 'ml-toggle-plain-btn';
        modeBtn.className = 'ml-toolbar-btn';
        modeBtn.textContent = '純文字切換';
        modeBtn.addEventListener('click', () => {
            setPlainMode(!STATE.plainMode);
        });

        controls.appendChild(kbBtn);
        controls.appendChild(modeBtn);
        hints.appendChild(controls);
        hints.appendChild(plainWrap);
    }

    function updateToolbarState() {
        const hints = document.getElementById('answer-math-hints');
        if (!hints) return;

        const inputs = getAllActiveAnswerInputs();
        const allYesNo = inputs.length > 0 && inputs.every((inp) => isYesNoQuestion(inp));
        if (isSingleChoiceQuestion() || allYesNo || inputs.length === 0) {
            hints.style.display = 'none';
            if (STATE.drawerOpen) {
                STATE.drawerOpen = false;
                if (STATE.drawerEl) STATE.drawerEl.classList.remove('ml-drawer-open');
                syncDrawerSpace();
            }
            return;
        }

        hints.style.display = '';
        const mlReady = isMathLiveAvailable();
        const kbBtn = document.getElementById('ml-toggle-drawer-btn');
        const modeBtn = document.getElementById('ml-toggle-plain-btn');
        const plainWrap = hints.querySelector('.ml-plain-chips-wrap');

        if (kbBtn) {
            kbBtn.style.display = (!STATE.plainMode) ? '' : 'none';
            kbBtn.classList.toggle('ml-btn-active', STATE.drawerOpen);
        }
        if (modeBtn) {
            modeBtn.style.display = mlReady ? '' : 'none';
            modeBtn.textContent = STATE.plainMode ? '數學模式' : '純文字切換';
            modeBtn.classList.toggle('ml-btn-active', STATE.plainMode);
        }
        if (plainWrap) {
            plainWrap.style.display = (STATE.plainMode || !mlReady) ? '' : 'none';
        }
    }

    // -------------------------------------------------------------------------
    // 9. Refresh & Lifecycle Hooks
    // -------------------------------------------------------------------------

    function refreshAllInputs() {
        const single = document.getElementById('answer-input');
        const candidates = [];
        if (single) candidates.push(single);
        document.querySelectorAll('#subquestions-container input.multi-part-input, #subquestions-container input.table-fill-input, #question-media-container input.table-fill-input').forEach((inp) => {
            if (candidates.indexOf(inp) === -1) candidates.push(inp);
        });

        candidates.forEach((inp) => {
            const hiddenByPage = inp.style.display === 'none' || inp.disabled;
            if (hiddenByPage) {
                unmountMathField(inp);
                unmountYesNoButtons(inp);
                return;
            }
            if (isYesNoQuestion(inp)) {
                mountYesNoButtons(inp);
            } else {
                mountMathField(inp);
            }
        });

        refreshSmartBar();
        updateToolbarState();
    }

    function syncFromInputs() {
        if (STATE.isSyncingFromField) return;
        const inputs = getAllActiveAnswerInputs();
        inputs.forEach((inp) => {
            if (STATE.inputToYesNo.has(inp)) {
                syncYesNoSelection(inp);
                return;
            }
            const mf = STATE.inputToField.get(inp);
            if (!mf) return;
            const targetLatex = plainToMathliveLatex(inp.value || '');
            if (mathliveLatexToPlain(mf.value || '') !== String(inp.value || '').trim()) {
                try {
                    mf.setValue(targetLatex, { silenceNotifications: true });
                } catch (_e) {
                    mf.value = targetLatex;
                }
            }
        });
    }

    function getLastFocusedInput() {
        if (STATE.lastFocusedInput && STATE.lastFocusedInput.isConnected && !STATE.lastFocusedInput.disabled && STATE.lastFocusedInput.style.display !== 'none') {
            return STATE.lastFocusedInput;
        }
        const inputs = getAllActiveAnswerInputs();
        return inputs[0] || document.getElementById('answer-input');
    }

    function attachCanvasAutoCollapse() {
        const targets = [
            document.getElementById('handwriting-canvas'),
            document.getElementById('scratchpad-container'),
        ].filter(Boolean);
        targets.forEach((el) => {
            if (el.dataset.mlCollapseBound === '1') return;
            el.dataset.mlCollapseBound = '1';
            el.addEventListener('pointerdown', () => {
                if (STATE.drawerOpen) closeDrawer();
            }, { passive: true });
        });
    }

    function attachGlobalListeners() {
        document.addEventListener('focusin', (e) => {
            if (isManagedInput(e.target)) {
                STATE.lastFocusedInput = e.target;
                STATE.activeInput = e.target;
            }
        });

        // Observe dynamic rendering of subquestions / tables / question text
        const watchIds = ['subquestions-container', 'question-media-container', 'question-text', 'choices-container'];
        let scheduled = false;
        const scheduleRefresh = () => {
            if (scheduled) return;
            scheduled = true;
            requestAnimationFrame(() => {
                scheduled = false;
                refreshAllInputs();
                syncFromInputs();
            });
        };

        const observer = new MutationObserver(scheduleRefresh);
        watchIds.forEach((id) => {
            const el = document.getElementById(id);
            if (el) observer.observe(el, { childList: true, subtree: true, attributes: true, attributeFilter: ['style', 'class', 'disabled'] });
        });
        const single = document.getElementById('answer-input');
        if (single) {
            observer.observe(single, { attributes: true, attributeFilter: ['style', 'disabled', 'class'] });
        }
        STATE.observer = observer;

        // Lightweight periodic sync for programmatic .value updates (e.g., handwriting AI fill / question reset)
        setInterval(() => {
            if (!STATE.isSyncingFromField) {
                syncFromInputs();
            }
        }, 400);
    }

    function init() {
        if (STATE.initialized) {
            refreshAllInputs();
            return;
        }
        STATE.initialized = true;

        // Point MathLive fonts to local vendored directory (zero CDN dependency)
        try {
            if (window.MathfieldElement) {
                window.MathfieldElement.fontsDirectory = '/static/vendor/mathlive/fonts';
                window.MathfieldElement.soundsDirectory = null;
            }
        } catch (_e) { /* ignore */ }

        setupToolbar();
        ensureDrawerBuilt();
        attachCanvasAutoCollapse();
        attachGlobalListeners();
        refreshAllInputs();

        // If custom element upgrades asynchronously, refresh once defined
        if (window.customElements && typeof window.customElements.whenDefined === 'function') {
            window.customElements.whenDefined('math-field').then(() => {
                try {
                    if (window.MathfieldElement) {
                        window.MathfieldElement.fontsDirectory = '/static/vendor/mathlive/fonts';
                        window.MathfieldElement.soundsDirectory = null;
                    }
                } catch (_e) { /* ignore */ }
                refreshAllInputs();
            }).catch(() => {});
        }
    }

    global.PracticeMathLive = {
        init,
        refreshAllInputs,
        syncFromInputs,
        openDrawer,
        closeDrawer,
        toggleDrawer,
        setPlainMode,
        getLastFocusedInput,
        insertPlainIntoInput,
        mathliveLatexToPlain,
        plainToMathliveLatex,
        isYesNoQuestion,
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})(typeof window !== 'undefined' ? window : globalThis);
