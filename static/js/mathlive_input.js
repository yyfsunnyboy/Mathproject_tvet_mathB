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

    function readFractionArgument(str, startIndex) {
        const grouped = readBracedGroup(str, startIndex);
        if (grouped) return grouped;
        // MathLive serializes lone digit arguments without braces, e.g. \frac27.
        const digit = str[startIndex] || '';
        return /^\d$/.test(digit) ? { content: digit, end: startIndex + 1 } : null;
    }

    function replaceFractions(str) {
        let out = '';
        let i = 0;
        while (i < str.length) {
            const m = str.slice(i).match(/^\\(?:d|t)?frac(?![a-zA-Z])/);
            if (m) {
                let pos = i + m[0].length;
                while (pos < str.length && str[pos] === ' ') pos += 1;
                const numGrp = readFractionArgument(str, pos);
                if (numGrp) {
                    let pos2 = numGrp.end;
                    while (pos2 < str.length && str[pos2] === ' ') pos2 += 1;
                    const denGrp = readFractionArgument(str, pos2);
                    if (denGrp) {
                        const num = mathliveLatexToPlain(numGrp.content).trim();
                        const den = mathliveLatexToPlain(denGrp.content).trim();
                        if (isSimpleNumber(num) && isPositiveNumber(den)) {
                            // A whole number followed immediately by a TeX fraction
                            // is a mixed number in a scalar/list answer. Preserve
                            // the boundary through whitespace cleanup: 1\\frac23
                            // must become "1 2/3", never "12/3". Do not add a space
                            // inside algebraic products or explicit operators.
                            const before = str.slice(0, i);
                            const after = str.slice(denGrp.end);
                            const mixedWhole = /(?:^|[,，;；([=<>\u2264\u2265\uE001]|\\(?:leq?|geq?|lt|gt)(?![A-Za-z]))\s*[+\-−－＋]?\s*\d+\s*$/.test(before);
                            const mixedEnd = /^\s*(?:$|[,，;；)\]=<>\u2264\u2265\uE002]|\\(?:leq?|geq?|lt|gt)(?![A-Za-z]))/.test(after);
                            if (mixedWhole && mixedEnd && /^\d+$/.test(num) && /^\d+$/.test(den)) {
                                out += EXPLICIT_SPACE;
                            }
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
                // MathLive emits \sqrt3 for a one-digit radicand. Consume exactly one TeX token.
                const argGrp = readFractionArgument(str, pos);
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

    const EXPLICIT_SPACE = '\uE000';
    const SPACE_LATEX = '\\enspace';
    const VISIBLE_OPEN_BRACE = '\uE001';
    const VISIBLE_CLOSE_BRACE = '\uE002';

    function mathliveLatexToPlain(latex) {
        if (latex == null) return '';
        let s = String(latex).trim();
        if (!s) return '';

        // Strip placeholders and display directives
        s = s.replace(/\\placeholder\{[^}]*\}/g, '');
        s = s.replace(/\\(?:displaystyle|textstyle|scriptstyle|scriptscriptstyle)\b/g, '');
        s = s.replace(/\\enspace(?![A-Za-z])/g, EXPLICIT_SPACE);
        s = s.replace(/\\(?:quad|qquad|,|;|!|:|\s)/g, ' ');
        s = s.replace(/~/g, ' ');

        // Normalize delimiters
        s = s.replace(/\\left\s*\(/g, '(').replace(/\\right\s*\)/g, ')');
        s = s.replace(/\\left\s*\[/g, '[').replace(/\\right\s*\]/g, ']');
        s = s.replace(/\\left\s*\|/g, '|').replace(/\\right\s*\|/g, '|');
        s = s.replace(/(?:\\left\s*)?\\\{/g, VISIBLE_OPEN_BRACE)
            .replace(/(?:\\right\s*)?\\\}/g, VISIBLE_CLOSE_BRACE);
        s = s.replace(/\\left\s*\./g, '').replace(/\\right\s*\./g, '');

        // Normalize plus/minus before root conversion joins the command to sqrt.
        s = s.replace(/\\pm(?=\\sqrt|\b)/g, '+-');
        // Preserve the exact bounds of a recurring decimal before generic
        // brace cleanup (0.\\overline{09} is 0.(09), not 0.\\overline09).
        s = s.replace(/(\d*\.\d*)\\overline\s*\{\s*(\d+)\s*\}/g, '$1($2)');
        s = s.replace(/(\d*\.\d*)\\overline\s*(\d)(?!\d)/g, '$1($2)');
        // Recursively handle fractions, roots, exponents
        s = replaceFractions(s);
        s = replaceRoots(s);
        s = s.replace(/\^(?:\{\\circ\}|\\circ\b)/g, '°');
        s = replaceExponents(s);

        // Operators, constants, functions, relations
        s = s.replace(/\\(?:cdot|times)\b/g, '*');
        s = s.replace(/\\div(?![A-Za-z])/g, '/');
        s = s.replace(/\\pm\b/g, '+-');
        s = s.replace(/\\(?:leq|le)(?![A-Za-z])|≤/g, '<=');
        s = s.replace(/\\(?:geq|ge)(?![A-Za-z])|≥/g, '>=');
        s = s.replace(/\\lt(?![A-Za-z])/g, '<').replace(/\\gt(?![A-Za-z])/g, '>');
        s = s.replace(/\\(?:neq|ne)\b/g, '!=');
        s = s.replace(/\\(?:infty|infin)(?![A-Za-z])/g, '∞');
        s = s.replace(/\\cup(?![A-Za-z])/g, '∪').replace(/\\cap(?![A-Za-z])/g, '∩');
        s = s.replace(/\\mathbb(?:\{([RZ])\}|([RZ])(?![A-Za-z]))/g, (_, braced, bare) => (braced || bare) === 'R' ? 'ℝ' : 'ℤ').replace(/\\%/g, '%');
        s = s.replace(/\\(?:overrightarrow|vec)\{([A-Za-z]+)\}/g, '$1');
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
        return s.replaceAll(EXPLICIT_SPACE, ' ')
            .replaceAll(VISIBLE_OPEN_BRACE, '{').replaceAll(VISIBLE_CLOSE_BRACE, '}');
    }

    function plainToMathliveLatex(plain) {
        if (plain == null) return '';
        let s = String(plain).replace(/ /g, EXPLICIT_SPACE);
        if (!s) return '';
        s = s.replace(/[{}]/g, brace => '\\' + brace);
        s = s.replace(/\bpi\b/g, '\\pi');
        s = s.replace(/∅/g, '\\emptyset ').replace(/ℝ/g, '\\mathbb{R}').replace(/ℤ/g, '\\mathbb{Z}');
        s = s.replace(/\btheta\b/g, '\\theta');
        s = s.replace(/°/g, '^{\\circ}');
        s = s.replace(/sqrt\(([^()]+)\)/g, '\\sqrt{$1}');
        s = s.replace(/\^\(([^()]+)\)/g, '^{$1}');
        s = s.replace(/\^([0-9a-zA-Z]+)/g, '^{$1}');
        s = s.replace(/<=/g, '\\le ').replace(/>=/g, '\\ge ').replace(/!=/g, '\\ne ');
        s = s.replace(/\+-/g, '\\pm ');
        s = s.replace(/\*/g, '\\cdot ');
        return s.replaceAll(EXPLICIT_SPACE, SPACE_LATEX + ' ');
    }


    // The client only resolves approved groups supplied by the server.
    // It never receives the answer to choose keys itself.
    const squareGroup = { label: '(　)²', latex: '\\left(#0\\right)^{2}', plain: '()^2', plainCaret: 1, title: '插入括號平方，游標在括號內' };
    const symbolKey = (letter) => ({ label: letter, latex: letter, plain: letter });
    const powerKey = (letter, power) => ({
        label: letter + '⁰¹²³⁴⁵⁶'[power], latex: letter + '^{' + power + '}', plain: letter + '^' + power,
    });
    const trigKey = (name) => ({ label: name + '(　)', latex: '\\' + name + '\\left(#0\\right)', plain: name + '()', plainCaret: name.length + 1 });
    const inequalityKeys = [
        symbolKey('<'), symbolKey('>'),
        { label: '≤', latex: '\\le', plain: '<=' },
        { label: '≥', latex: '\\ge', plain: '>=' },
    ];
    const KEYBOARD_SHORTCUTS = {
        inequality: [symbolKey('x'), ...inequalityKeys],
        circle: [symbolKey('x'), symbolKey('y'), powerKey('x', 2), powerKey('y', 2), squareGroup],
        polynomial: [symbolKey('x'), ...[2, 3, 4, 5, 6].map((n) => powerKey('x', n)), squareGroup],
        trig: [trigKey('sin'), trigKey('cos'), trigKey('tan'),
            { label: 'θ', latex: '\\theta', plain: 'theta' }, { label: 'π', latex: '\\pi', plain: 'pi' },
            { label: '°', latex: '^{\\circ}', plain: '°' }],
        general: [symbolKey('x'), symbolKey('y'), powerKey('x', 2), squareGroup],
    };

    const literalKeys = (...values) => values.map(symbolKey);
    const namedKey = (label, latex, plain) => ({ label, latex, plain });
    const QUESTION_GROUPS = {
        junior_ratio: [namedKey('比號 :', ':', ':')],
        junior_proportion: [symbolKey('x'), symbolKey('y'), namedKey('π', '\\pi', 'π'), namedKey('×', '\\times', '*')],
        junior_inequality: [...inequalityKeys, ...literalKeys('x','y','a','m','t')],
        junior_solution_pairs: [{ label: '數對 ( , )', latex: '\\left(#0,#?\\right)', plain: '(,)', plainCaret: 1, title: '插入一組數對，填入 x、y 坐標' }],
        junior_context_age: [namedKey('無解', '\\text{無解}', '無解')],
        junior_context_date: [namedKey('月', '\\text{月}', '月'), namedKey('日', '\\text{日}', '日'), namedKey('無解', '\\text{無解}', '無解')],
        junior_multiply: [namedKey('×', '\\times', '*')],
        junior_scientific: [{ label: '×10ⁿ', latex: '\\times 10^{#0}', plain: '*10^{}', plainCaret: 5 }],
        junior_power: [{ label: '次方 ^', latex: '^{#0}', plain: '^{}', plainCaret: 2 }],
        nth_root: [[3, '∛'], [4, '∜'], [5, '⁵√']].map(([n, label]) => ({
            label, latex: '\\sqrt[' + n + ']{#0}', plain: '\\sqrt[' + n + ']{}', plainCaret: 9,
        })),
        relation: inequalityKeys,
        exponential_x: [symbolKey('x'), { label: 'x^{}', latex: 'x^{#0}', plain: 'x^{}', plainCaret: 3 }],
        exponential_inequality: [symbolKey('x'), ...inequalityKeys, ...literalKeys('[', ']'),
            namedKey('\u221e', '\\infty', 'inf')],
        interval: [...literalKeys('[', ']'), namedKey('∞', '\\infty', '∞'),
            namedKey('∪', '\\cup', '∪'), namedKey('∩', '\\cap', '∩')],
        angle: [namedKey('θ', '\\theta', 'theta'), namedKey('π', '\\pi', 'pi'),
            namedKey('°', '^{\\circ}', '°'), namedKey('rad', '\\mathrm{rad}', 'rad')],
        trig: KEYBOARD_SHORTCUTS.trig.slice(0, 3),
        superposition: [symbolKey('x'), ...KEYBOARD_SHORTCUTS.trig.slice(0, 3), KEYBOARD_SHORTCUTS.trig[4]],
        radian_entry: [KEYBOARD_SHORTCUTS.trig[4]],
        inverse_trig: ['arcsin', 'arccos', 'arctan'].map(trigKey),
        log: ['log', 'ln'].map(trigKey).concat(symbolKey('e')),
        logarithm_unit: [trigKey('log'), { label: 'log\u2090(\u3000)', latex: '\\log_{#0}\\left(\\right)',
            plain: 'log_()', plainCaret: 4 }, ...literalKeys('x', 'y')],
        logarithm_line: [trigKey('log'), ...literalKeys('x', 'y'),
            { label: 'log\u2090(\u3000)', latex: '\\log_{#0}\\left(\\right)', plain: 'log_()', plainCaret: 4 }],
        logarithm_interval: [trigKey('log'), symbolKey('x'), ...inequalityKeys,
            namedKey('\u221e', '\\infty', 'inf'), namedKey('\u222a', '\\cup', '\u222a')],
        vector_pair: [{ label: '(', latex: '\\left(#0\\right)', plain: '()', plainCaret: 1 },
            ...literalKeys(')', ',', '-', '/'), { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 }].filter(Boolean),
        vector_degrees: [namedKey('\u00b0', '^{\\circ}', '\u00b0'), ...literalKeys(',', '-', '/'),
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 }],
        vector_inverse_degrees: [trigKey('arccos'), namedKey('\u00b0', '^{\\circ}', '\u00b0'),
            ...literalKeys('(', ')', ',', '-', '/')],
        vector_signed_radical: [namedKey('\u00b1', '\\pm', '\u00b1'),
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 }, ...literalKeys('/', '-', '(', ')', ',')],
        vector_equation: [...literalKeys('x', 'y', '=', '+', '-'), powerKey('x', 2), powerKey('y', 2)],
        plane_equation: [...literalKeys('x', 'y', 'z', '=', '+', '-', '(', ')', '/', 'k', 'c', 'd'), { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 }],
        linear_u10_first: [
            { label: '(', latex: '\\left(#0\\right)', plain: '()', plainCaret: 1 },
            ...literalKeys(')', 't'),
            namedKey('∅', '\\emptyset', '∅'),
            ...literalKeys('/', '-', ','),
        ],
        linear_system: [...literalKeys('x', 'y', 't', 's', '=', '-', '/', '+', ','),
            namedKey('∅', '\\emptyset', '∅')],
        m4a_u08_system: literalKeys('x', 'y', 'z', 't', '/', '-', '=', '+'),
        m4a_matrix_template: [
            { label: '2×2 矩陣', latex: '\\begin{bmatrix}#0&#?\\\\#?&#?\\end{bmatrix}', plain: '[[,],[]]', plainCaret: 2, title: '插入 2×2 矩陣' },
        ],
        m4a_u09_matrix: literalKeys('-', '/', 'I', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '^', '(', ')', '+', '[', ']', ',', 'x', 'y'),
        elective_a1_u01_limit: [
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            { label: '∞', latex: '\\infty', plain: 'oo' },
            { label: 'lim', latex: '\\lim_{n\\to\\infty}', plain: 'lim' },
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            ...literalKeys('n', '/', '-', '(', ')', '^', '+', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ','),
        ],
        elective_a1_u02_function: [
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            { label: '| |', latex: '\\left|#0\\right|', plain: '|', plainCaret: 1 },
            { label: '∞', latex: '\\infty', plain: 'oo' },
            { label: 'ℝ', latex: '\\mathbb{R}', plain: 'ℝ' },
            { label: 'ℤ', latex: '\\mathbb{Z}', plain: 'ℤ' },
            { label: 'lim', latex: '\\lim_{x\\to#0}', plain: 'lim' },
            { label: '∈', latex: '\\in', plain: 'in' },
            { label: '≠', latex: '\\ne', plain: '!=' },
            { label: '≤', latex: '\\le', plain: '<=' },
            { label: '≥', latex: '\\ge', plain: '>=' },
            { label: '∪', latex: '\\cup', plain: 'U' },
            { label: '∘', latex: '\\circ', plain: 'o' },
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            ...literalKeys('x', 'a', 'b', '/', '-', '(', ')', '[', ']'),
            namedKey('{', '\\{', '{'), namedKey('}', '\\}', '}'),
            ...literalKeys('^', '+', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',', '='),
        ],
        elective_a1_u03_derivative: [
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            { label: '| |', latex: '\\left|#0\\right|', plain: '|', plainCaret: 1 },
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            { label: 'lim', latex: '\\lim_{x\\to#0}', plain: 'lim' },
            { label: 'd/dx', latex: '\\frac{d}{dx}', plain: 'd/dx' },
            { label: "f'", latex: "f'", plain: "f'", title: '一階導數記號' },
            { label: "f''", latex: "f''", plain: "f''", title: '二階導數記號' },
            { label: "f'''", latex: "f'''", plain: "f'''", title: '三階導數記號' },
            { label: 'f⁽⁴⁾', latex: 'f^{(4)}', plain: 'f^{(4)}', title: '四階導數記號' },
            { label: '∘', latex: '\\circ', plain: 'o' },
            { label: '或', latex: '\\text{或}', plain: '或' },
            ...literalKeys('x', 'y', 't', 'n', 'a', 'b', 'k', '/', '-', '(', ')', '^', '+', '.', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',', '='),
        ],
        elective_a1_u04_function_properties: [
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            { label: '∞', latex: '\\infty', plain: '∞' },
            { label: '∪', latex: '\\cup', plain: '∪' },
            { label: '<', latex: '<', plain: '<' },
            { label: '>', latex: '>', plain: '>' },
            { label: '≤', latex: '\\le', plain: '≤' },
            { label: '≥', latex: '\\ge', plain: '≥' },
            { label: '或', latex: '\\text{或}', plain: '或' },
            { label: '沒有', latex: '\\text{沒有}', plain: '沒有' },
            ...literalKeys('x', 'y', 'k', 'a', 'b', 'c', 'd', '/', '-', '(', ')', '[', ']', '^', '+', '.', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',', ';', '='),
        ],
        elective_a1_u05_integration: [
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            { label: 'π', latex: '\\pi', plain: 'π' },
            { label: '∞', latex: '\\infty', plain: '∞' },
            { label: '∪', latex: '\\cup', plain: '∪' },
            { label: '<', latex: '<', plain: '<' },
            { label: '>', latex: '>', plain: '>' },
            { label: '≤', latex: '\\le', plain: '≤' },
            { label: '≥', latex: '\\ge', plain: '≥' },
            { label: '或', latex: '\\text{或}', plain: '或' },
            { label: '沒有', latex: '\\text{沒有}', plain: '沒有' },
            ...literalKeys('x', 'n', 'b', 'C', 'a', 'k', 't', 'y', 'c', 'd', '/', '-', '(', ')', '[', ']', '^', '+', '.', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',', ';', '='),
        ],
        elective_a1_u06_integral_applications: [
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            { label: '∛', latex: '\\sqrt[3]{#0}', plain: '()^(1/3)', plainCaret: 1 },
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            { label: 'π', latex: '\\pi', plain: 'π' },
            namedKey(':', '\\colon', ':'),
            namedKey('%', '\\%', '%'),
            ...literalKeys('x', 't', 'a', 'b', 'c', 'r', 'h', 'k', '/', '-', '(', ')', '^', '+', '.', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',', '='),
        ],
        elective_a2_u01_discrete_random_variables: [
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            ...literalKeys('x', 'y', 'a', 'b', 'n', 'k', '/', '-', '(', ')', '{', '}', '^', '+', '.', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',', ' ', '=', '<', '>', '\u2264', '\u2265'),
        ],
        elective_a2_u02_binomial_geometric: [
            { label: '分數', latex: '\\frac{#0}{#?}', plain: '/', plainCaret: 1 },
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            ...literalKeys('x', 'y', 'a', 'b', 'n', 'k', '/', '-', '(', ')', '{', '}', '^', '+', '.', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',', ' ', '=', '<', '>', '\u2264', '\u2265'),
        ],
        elective_a2_u03_complex_polynomial_roots: [
            ...literalKeys('i', 'k', 'x', 'a', 'b', 'c', 'd'),
            { label: '∪', latex: '\\cup', plain: '∪' },
            { label: '∞', latex: '\\infty', plain: 'oo' },
            ...literalKeys('[', ']', '<', '>', '\u2264', '\u2265'),
        ],
        elective_a2_u04_complex_geometry: [
            ...literalKeys('i', 'x', 'a', 'b', 'r', 'k'),
            { label: 'π', latex: '\\pi', plain: 'pi' },
            { label: '°', latex: '^{\\circ}', plain: '°' },
            { label: 'sin', latex: '\\sin(#0)', plain: 'sin(' },
            { label: 'cos', latex: '\\cos(#0)', plain: 'cos(' },
            ...literalKeys('[', ']', '<', '>', '\u2264', '\u2265'),
        ],
        elective_a2_u05_parabola: [
            ...literalKeys('x', 'y', '=', 'a', 'b', 'c', 'h', 'k', '(', ')', '[', ']', '<', '>', '≤', '≥'),
            { label: 'x²', latex: 'x^2', plain: 'x^2' },
            { label: 'y²', latex: 'y^2', plain: 'y^2' },
        ],
        elective_a2_u06_ellipse: [
            ...literalKeys('x', 'y', '=', 't', 'a', 'b', 'c'),
            { label: 'θ', latex: '\\theta', plain: 'theta' },
            { label: 'sin', latex: '\\sin(#0)', plain: 'sin(' },
            { label: 'cos', latex: '\\cos(#0)', plain: 'cos(' },
            { label: 'π', latex: '\\pi', plain: 'pi' },
            ...literalKeys('(', ')', '[', ']', '<', '>', '\u2264', '\u2265'),
        ],
        elective_a2_u07_hyperbola: [
            powerKey('x', 2), powerKey('y', 2),
            ...literalKeys('x', 'y', '=', 't', 'a', 'b', 'c'),
            { label: 'θ', latex: '\\theta', plain: 'theta' },
            { label: 'sin', latex: '\\sin(#0)', plain: 'sin(' },
            { label: 'cos', latex: '\\cos(#0)', plain: 'cos(' },
            { label: 'π', latex: '\\pi', plain: 'pi' },
            ...literalKeys('(', ')', '[', ']', '<', '>', '\u2264', '\u2265'),
        ],
        m4a_u10_transform: [
            { label: '\u221a', latex: '\\sqrt{#0}', plain: 'sqrt()', plainCaret: 5 },
            ...literalKeys('/', '-', '(', ')', '\u00b0', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '+', ',', ':', '=', 'x', 'y', '^', '%'),
        ],
        linear_param: [...literalKeys('k', 'x', 'y', '+', '-', '/', '(', ')', 't'),
            namedKey('∅', '\\emptyset', '∅')],
        linear_exclusion: [namedKey('{', '\\{', '{'), namedKey('}', '\\}', '}'),
            namedKey('\u2260', '\\ne', '!='), ...literalKeys('k', ',', '-', '/', 't'),
            namedKey('∅', '\\emptyset', '∅')],
        vector_basis: literalKeys('a', 'b', 'c', ':', '+', '-', '/', ','),
        vector_interval: [...literalKeys('[', ']', 'x', 'y'), ...inequalityKeys],
        vector_points: [namedKey('{', '\\{', '{'), namedKey('}', '\\}', '}'), ...literalKeys('(', ')', ',', '-', '/')],
        coordinates: literalKeys('x', 'y'),
        circle: KEYBOARD_SHORTCUTS.circle,
        polynomial: KEYBOARD_SHORTCUTS.polynomial,
        binomial: [symbolKey('x'), symbolKey('y'), powerKey('x', 2), powerKey('y', 2),
            ...[3, 4, 5].map((n) => powerKey('x', n)), squareGroup],
        percent: [namedKey('%', '\\%', '%')],
        coefficients: literalKeys('a', 'b', 'c', 'd'),
        parameters: literalKeys('n', 'k', 'm'),
        other_variables: literalKeys('p', 'r', 's', 't', 'u', 'v'),
        function: literalKeys('f'),
        sets: [namedKey('∅', '\\emptyset', '∅'), namedKey('ℝ', '\\mathbb{R}', 'ℝ')],
        set_braces: [namedKey('{', '\\{', '{'), namedKey('}', '\\}', '}'),
            namedKey('∅', '\\emptyset', '∅')],
        units: [namedKey('%', '\\%', '%'), ...['dB', 'rad', 'cm', 'mm', 'kg'].map(u => namedKey(u, '\\mathrm{' + u + '}', u))],
        vector: literalKeys('A', 'B', 'C', 'D', 'O', 'P', 'Q', 'R'),
        line_label: [symbolKey('L'), namedKey('□ₙ', '_{#0}', '_')],
        imaginary: [namedKey('i', 'I', 'I')],
        not_equal: [namedKey('≠', '\\ne', '!=')],
        absolute: [{ label: '|　|', latex: '\\left|#0\\right|', plain: '||', plainCaret: 1 }],
    };

    function getQuestionShortcuts(skillId, groups) {
        if (!Array.isArray(groups)) return KEYBOARD_SHORTCUTS[getKeyboardProfile(skillId)];
        const unique = new Map();
        for (const group of groups) {
            if (!Object.hasOwn(QUESTION_GROUPS, group)) continue;
            for (const key of QUESTION_GROUPS[group]) if (!unique.has(key.label)) unique.set(key.label, key);
        }
        return [...unique.values()];
    }

    // These two Skills comprise vocational B1 3-2. Keep the familiar
    // fixed keypad; the common-function and parameter keys are extra chips.
    const b1RemainderFactorSkill = /^vh_數學B1_(?:RemainderTheorem|FactorTheorem)$/;
    const functionCallKey = name => ({label: name + '(', latex: name + '(#0)', plain: name + '('});

    function splitQuestionShortcuts(skillId, groups) {
        const all = getQuestionShortcuts(skillId, groups);
        if (b1RemainderFactorSkill.test(String(skillId || ''))) {
            const priority = ['f', 'g'].map(functionCallKey).concat(literalKeys('a', 'b', 'k', 'x'));
            const unique = new Map();
            for (const item of [...priority, ...all]) {
                if (!unique.has(item.label)) unique.set(item.label, item);
            }
            const b1Keys = [...unique.values()];
            return [b1Keys.slice(0, 8), b1Keys.slice(8)];
        }
        if (Array.isArray(groups) && groups.includes('junior_inequality')) {
            const primary=new Set(['<','>','≤','≥','x']);
            return [all.filter(key=>primary.has(key.label)),all.filter(key=>!primary.has(key.label))];
        }
        if (Array.isArray(groups) && groups.includes('m4a_u09_matrix')) return [all, []];
        if (Array.isArray(groups) && groups.includes('m4a_u10_transform')) return [all, []];
        if (Array.isArray(groups) && groups.some(group => /^elective_a1_u0[123]_/.test(group))) {
            // The common panel already exposes numbers, arithmetic, comma and fraction/root.
            // Avoid duplicating those keys in these large question shortcut groups.
            const common = new Set(['0','1','2','3','4','5','6','7','8','9','.','/','-','+','(',')','^','=',',','分數','√']);
            return [all.filter(item => !common.has(item.label)), []];
        }
        if (Array.isArray(groups) && groups.includes('elective_a1_u04_function_properties')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a1_u05_integration')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a1_u06_integral_applications')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a2_u01_discrete_random_variables')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a2_u02_binomial_geometric')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a2_u03_complex_polynomial_roots')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a2_u04_complex_geometry')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a2_u05_parabola')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a2_u06_ellipse')) return [all, []];
        if (Array.isArray(groups) && groups.includes('elective_a2_u07_hyperbola')) return [all, []];
        if (Array.isArray(groups) && groups.includes('m4a_matrix_template')) return [all, []];
        if (all.length <= 8 || !Array.isArray(groups)) return [all, []];
        const primary = new Set();
        for (const group of groups) {
            if (!Object.hasOwn(QUESTION_GROUPS, group)) continue;
            const labels = QUESTION_GROUPS[group].map(key => key.label).filter(label => !primary.has(label));
            if (primary.size + labels.length <= 8) labels.forEach(label => primary.add(label));
        }
        return [all.filter(key => primary.has(key.label)), all.filter(key => !primary.has(key.label))];
    }

    function getKeyboardProfile(skillId) {
        const match = /^vh_數學B([123])_(.+)$/.exec(String(skillId || ''));
        if (!match) return 'general';
        const [, volume, topic] = match;
        if (volume === '1' && /^(AbsoluteValueInequality(?:ExpansionAndGeometricMeaning)?|QuadraticInequality(?:AndFactoring|Solution))$/.test(topic)) return 'inequality';
        if (volume === '3' && topic === 'SubSection_2_1_2') return 'inequality';
        if (volume === '1' && /^(Polynomial\w*|FactorTheorem|RemainderTheorem|RationalEquation|RationalExpressionArithmeticOperations)$/.test(topic)) return 'polynomial';
        if (volume === '2' && /^SubSection_4_[12]_\d+$/.test(topic)) return 'circle';
        if (volume === '2' && /^(SubSection_1_[34]_\d+|Trigonometric\w*|FundamentalTrigonometricIdentities|AngleMeasurementAndConversion|CoterminalAngles|ArcLengthAndAreaOfSector|CalculatingFunctionValuesUsingCalculator)$/.test(topic)) return 'trig';
        return 'general';
    }

    global.mathliveLatexToPlain = mathliveLatexToPlain;
    global.plainToMathliveLatex = plainToMathliveLatex;

    // Allow CommonJS import in tests if present
    if (typeof module !== 'undefined' && module.exports) {
        module.exports = { mathliveLatexToPlain, plainToMathliveLatex, getKeyboardProfile, KEYBOARD_SHORTCUTS, getQuestionShortcuts, splitQuestionShortcuts };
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
        nativeTabIndex: new WeakMap(),
        pendingKeyboardFocus: null,
        pendingFieldWrites: new WeakMap(),
        isSyncingFromField: false,
        drawerEl: null,
        smartBarEl: null,
        questionKeyboardGroups: null,
        shortcutsExpanded: false,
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
        const issued = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null);
        const fieldKey = inputEl?.dataset?.fieldKey;
        if (fieldKey && String(issued?.skill_id || '').startsWith('jh_')
            && /^junior_kx_(?:\d{2}|1down_\d{2}|2up_\d{2})_src\d{2}$/.test(String(issued.problem_type_id || ''))
            && Array.isArray(issued.answer_contract?.parts)) {
            const declared = issued.answer_contract.parts.find(part => String(part.key || part.field_key || '') === fieldKey);
            if (declared) {
                const control = String(declared.input_type || declared.answer_type || declared.answer_shape || '').trim().toLowerCase();
                const grader = String(declared.checker_key || declared.checker || declared.equivalence_type || '').trim().toLowerCase();
                const boolean = /^(?:yes_no|true_false|boolean)(?:_checker)?$/;
                // The native renderer owns explicit selects. Other declared
                // controls/checkers must not inherit yes/no from another part's stem.
                if (control) return boolean.test(control);
                if (grader) return boolean.test(grader);
            }
        }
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

    function usesNativeText(input) {
        return input.classList.contains('control-text');
    }

    function getInputAnswer(input, question) {
        const plain = String(input?.value || '');
        if (question?.skill_id !== 'gh_RationalExponentsAndLaws'
                || !question.keyboard_groups?.includes('nth_root')
                || !input?.classList.contains('ml-source-hidden') || usesNativeText(input)) {
            return plain;
        }
        // Keep the written radical form for grading. The ordinary proxy converts
        // an indexed root to a fractional exponent, which is not the requested form.
        const raw = String(STATE.inputToField.get(input)?.value || '');
        return raw.includes('\\sqrt[') ? raw : plain;
    }

    function getAllActiveAnswerInputs() {
        const list = [];
        const single = document.getElementById('answer-input');
        const available = input => input && !input.disabled && !input.readOnly && input.type !== 'hidden'
            && (STATE.inputToField.get(input) || input).getClientRects().length > 0
            && !STATE.inputToYesNo.has(input);
        if (available(single)) {
            list.push(single);
        }
        const sq = document.getElementById('subquestions-container');
        if (sq && sq.style.display !== 'none') {
            sq.querySelectorAll('input.multi-part-input, input.table-fill-input').forEach((inp) => {
                if (available(inp)) list.push(inp);
            });
        }
        const qmc = document.getElementById('question-media-container');
        if (qmc) {
            qmc.querySelectorAll('input.table-fill-input').forEach((inp) => {
                if (available(inp) && list.indexOf(inp) === -1) list.push(inp);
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
    // 3. Fixed unit shortcuts
    // -------------------------------------------------------------------------

    function setQuestionKeyboardGroups(groups) {
        STATE.questionKeyboardGroups = Array.isArray(groups) ? groups : null;
        if (STATE.drawerOpen) {
            syncJuniorLinePreview();
            syncKangxuan14FractionGuidance();
        }
        STATE.shortcutsExpanded = false;
        if (STATE.drawerEl && STATE.activeTab !== 'poly') switchDrawerTab('poly');
        refreshSmartBar();
    }

    function refreshSmartBar() {
        if (!STATE.smartBarEl) return;
        const skillId = document.body.dataset.practiceSkillId || getCurrentQuestionPayload()?.skill_id;
        const groups = STATE.questionKeyboardGroups;
        const profile = getKeyboardProfile(skillId);
        const [rawPrimary, rawExtra] = splitQuestionShortcuts(skillId, groups);
        const elective = groups?.some(group => /^elective_a[12]_u\d+_/.test(group));
        const lowerConic = groups?.some(group => /^elective_a2_u0[4567]_/.test(group));
        const common = new Set(['=', '(', ')', ',', '+', '-', '/', '^', '.', '0','1','2','3','4','5','6','7','8','9']);
        const visibleElectiveKey = item => String(item.label || '').trim() && item.label !== ','
            && !(lowerConic && common.has(item.label));
        const issued = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null);
        const juniorLinear = /^junior_kx_31_src\d{2}$/.test(String(issued?.problem_type_id || ''))
            && String(issued?.skill_id || '').startsWith('jh_');
        // Input shortcuts are derived solely from the visible description, never the answer.
        const stemVariables = juniorLinear
            ? [...new Set((String(issued.question_text || issued.question || '').replace(/\\[a-zA-Z]+/g, '')
                .match(/(?<![a-zA-Z])[abcxyz](?![a-zA-Z])/g) || []))]
            : [];
        const basePrimary = elective ? rawPrimary.filter(visibleElectiveKey) : rawPrimary;
        const primary = stemVariables.length ? [...literalKeys(...stemVariables),
            ...basePrimary.filter(item => !stemVariables.includes(item.label))] : basePrimary;
        const extra = elective ? rawExtra.filter(visibleElectiveKey) : rawExtra;
        const signature = JSON.stringify([Boolean(groups), STATE.shortcutsExpanded, primary, extra]);
        if (STATE.smartKey === signature) return;
        STATE.smartKey = signature;
        STATE.smartBarEl.dataset.profile = groups ? 'question' : profile;
        const createKey = (item, fixed = false) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = fixed ? 'ml-smart-chip ml-separator-chip' : 'ml-smart-chip';
            btn.textContent = item.label;
            if (item.title) btn.title = item.title;
            const insert = () => insertIntoActiveTarget(item.latex, item.plain, item.plainCaret);
            btn.addEventListener('pointerdown', (e) => {
                e.preventDefault();
                insert();
            });
            btn.addEventListener('click', (e) => {
                if (e.detail === 0) insert(); // keyboard activation
            });
            return btn;
        };
        const fixed = [
            createKey({ label: '逗號 ,', latex: ',', plain: ',', title: '同一格有多個答案時，用逗號分開' }, true),
            createKey({ label: '空白 ␣', latex: SPACE_LATEX, plain: ' ', title: '插入一個空白' }, true),
        ];
        const children = [...fixed, ...primary.map(item => createKey(item))];
        if (extra.length) {
            const more = document.createElement('button');
            more.type = 'button';
            more.className = 'ml-smart-chip ml-more-chip';
            more.textContent = STATE.shortcutsExpanded ? '收起' : '更多';
            more.setAttribute('aria-expanded', String(STATE.shortcutsExpanded));
            more.title = '顯示或收起本題其他符號';
            more.addEventListener('pointerdown', e => e.preventDefault());
            more.addEventListener('click', () => {
                const hadFocus = document.activeElement === more;
                STATE.shortcutsExpanded = !STATE.shortcutsExpanded;
                refreshSmartBar();
                if (hadFocus) STATE.smartBarEl.querySelector('.ml-more-chip')?.focus({ preventScroll: true });
            });
            children.push(more);
            if (STATE.shortcutsExpanded) children.push(...extra.map(item => createKey(item)));
        }
        STATE.smartBarEl.replaceChildren(...children);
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
        if (STATE.plainMode || !isMathLiveAvailable() || usesNativeText(input) || input.disabled || input.readOnly) {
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

            mf.addEventListener('beforeinput', (e) => {
                if (e.composedPath()[0] === mf) {
                    // MathLive updates its model now, but dispatches its input event
                    // later. Do not replace the new model with the old proxy value.
                    STATE.pendingFieldWrites.set(mf, performance.now() + 180);
                }
            });
            mf.addEventListener('input', (e) => {
                if (e.composedPath()[0] !== mf) return; // ignore shadow-sink browser events
                STATE.pendingFieldWrites.delete(mf);
                STATE.isSyncingFromField = true;
                try {
                    const plain = mathliveLatexToPlain(mf.value || '');
                    setNativeInputValue(input, plain);
                } finally {
                    STATE.isSyncingFromField = false;
                }
            });

            mf.addEventListener('focus', () => activateAnswerInput(input, mf));
            // A second tap must also reopen a manually collapsed drawer.
            mf.addEventListener('pointerdown', (e) => {
                if (e.button !== 0) return;
                armFirstKeystroke(mf);
                if (document.activeElement !== mf) focusMathField(mf);
                activateAnswerInput(input, mf);
            }, { capture: true });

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
        // The visually hidden submitted value is not a second Tab stop.
        if (!STATE.nativeTabIndex.has(input)) {
            STATE.nativeTabIndex.set(input, input.getAttribute('tabindex'));
        }
        input.tabIndex = -1;

        // Compare in PLAIN space (native input is the source of truth).
        // Comparing LaTeX here would rewrite e.g. "x^2" -> "x^{2}" and reset the caret.
        const currentPlain = String(input.value || '');
        if (!hasPendingFieldWrite(mf) && mathliveLatexToPlain(mf.value || '') !== currentPlain) {
            try {
                mf.setValue(plainToMathliveLatex(currentPlain), { silenceNotifications: true });
            } catch (_e) {
                mf.value = plainToMathliveLatex(currentPlain);
            }
        }
    }

    function hasPendingFieldWrite(field) {
        return (STATE.pendingFieldWrites.get(field) || 0) > performance.now();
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
        if (STATE.nativeTabIndex.has(input)) {
            const old = STATE.nativeTabIndex.get(input);
            if (old === null) input.removeAttribute('tabindex');
            else input.setAttribute('tabindex', old);
            STATE.nativeTabIndex.delete(input);
        }
        if (STATE.pendingKeyboardFocus?.field === mf) STATE.pendingKeyboardFocus = null;
    }

    function setActiveTarget(input, mf) {
        if (STATE.activeMathField && STATE.activeMathField !== mf) {
            setClassIfChanged(STATE.activeMathField, 'ml-active-field', false);
        }
        STATE.activeInput = input || null;
        STATE.lastFocusedInput = input || STATE.lastFocusedInput;
        STATE.activeMathField = mf || (input ? STATE.inputToField.get(input) || null : null);
        if (STATE.activeMathField) {
            setClassIfChanged(STATE.activeMathField, 'ml-active-field', true);
        }
    }

    function activateAnswerInput(input, mf) {
        if (!input || !input.isConnected || input.disabled || input.readOnly
            || isSingleChoiceQuestion() || isYesNoQuestion(input)) return;
        setActiveTarget(input, mf);
        if (usesNativeText(input)) {
            if (STATE.drawerOpen) closeDrawer();
            return;
        }
        if (!STATE.plainMode && !STATE.drawerOpen) openDrawer();
        if (STATE.drawerOpen) keepAnswerAboveDrawer(input, mf);
    }

    function keepAnswerAboveDrawer(input, mf) {
        requestAnimationFrame(() => {
            const control = mf || input;
            if (!STATE.drawerOpen || !control.isConnected || STATE.activeInput !== input) return;
            const pane = control.closest('.practice-area');
            let scroller = control.parentElement;
            while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(scroller).overflowY))) {
                scroller = scroller.parentElement;
            }
            scroller = scroller || document.scrollingElement;
            if (!scroller || !STATE.drawerEl) return;
            const field = control.getBoundingClientRect();
            const paneBounds = scroller !== document.scrollingElement ? scroller.getBoundingClientRect() : null;
            const top = Math.max(0, paneBounds?.top || 0) + 12;
            const bottom = Math.min(STATE.drawerEl.getBoundingClientRect().top,
                paneBounds?.bottom ?? window.innerHeight) - 12;
            if (bottom <= top || !field.height) return;
            let visibleField = field;
            const matrix = control.closest?.('.m4a-u09-matrix');
            if (matrix) {
                const bounds = matrix.getBoundingClientRect();
                if (bounds.height && bounds.height <= bottom - top) {
                    visibleField = { top: bounds.top, bottom: bounds.bottom };
                }
                const submit = pane?.querySelector('#submit-button')?.getBoundingClientRect();
                if (submit?.height && submit.bottom > visibleField.bottom) {
                    const combinedTop = Math.min(visibleField.top, submit.top);
                    if (submit.bottom - combinedTop <= bottom - top) {
                        visibleField = { top: combinedTop, bottom: submit.bottom };
                    }
                }
            }
            const electiveUpper = STATE.questionKeyboardGroups?.some(group => /^elective_a1_u0[123]_/.test(group));
            if (electiveUpper || pane?.classList.contains('math2-chapter-layout') || kangxuan11ReadingLine()) {
                const submit = pane.querySelector('#submit-button')?.getBoundingClientRect();
                if (submit?.height) {
                    const t = Math.min(field.top, submit.top);
                    const b = Math.max(field.bottom, submit.bottom);
                    if (b - t <= bottom - top) visibleField = { top: t, bottom: b };
                    if (electiveUpper) {
                        const group = getAllActiveAnswerInputs().map(el => (STATE.inputToField.get(el) || el).getBoundingClientRect());
                        const allTop = Math.min(t, ...group.map(box => box.top));
                        const allBottom = Math.max(b, ...group.map(box => box.bottom));
                        if (allBottom - allTop <= bottom - top) visibleField = { top: allTop, bottom: allBottom };
                    }
                }
            }
            const delta = visibleField.bottom > bottom ? visibleField.bottom - bottom :
                visibleField.top < top ? visibleField.top - top : 0;
            if (delta) scroller.scrollTop += delta;
        });
    }

    function ensureActiveTarget() {
        const eligible = (input) => input && input.isConnected && !input.disabled && !input.readOnly && !usesNativeText(input);
        if (eligible(STATE.activeInput)) {
            return { input: STATE.activeInput, mf: STATE.inputToField.get(STATE.activeInput) || null };
        }
        const inputs = getAllActiveAnswerInputs().filter(eligible);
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
        focusAnswerControl(nextInput);
    }

    function focusAnswerControl(input) {
        const field = STATE.inputToField.get(input);
        if (input.tagName === 'INPUT') activateAnswerInput(input, field || null);
        if (field) armFirstKeystroke(field);
        else STATE.pendingKeyboardFocus = null;
        if (field) focusMathField(field);
        else input.focus();
    }

    function focusMathField(field) {
        // Establish the host as the real keyboard target immediately; MathLive
        // subsequently delegates focus to its internal keyboard sink.
        HTMLElement.prototype.focus.call(field, { preventScroll: true });
        field.focus();
    }

    function handleAnswerTab(e) {
        if (e.key !== 'Tab' || e.altKey || e.ctrlKey || e.metaKey || e.isComposing) return;
        const current = STATE.fieldToInput.get(e.target) || e.target;
        const container = current.closest?.('#subquestions-container, #question-media-container');
        if (!container) return;
        if (!current.matches('.multi-part-input, .table-fill-input')) return;
        const controls = [...container.querySelectorAll('input.multi-part-input, select.multi-part-input, input.table-fill-input')]
            .filter((input) => !input.disabled && !input.readOnly && input.type !== 'hidden'
                && (STATE.inputToField.get(input) || input).getClientRects().length > 0
                && !STATE.inputToYesNo.has(input));
        const at = controls.indexOf(current);
        const next = at >= 0 && controls[at + (e.shiftKey ? -1 : 1)];
        if (!next) return; // natural navigation out of the answer group
        e.preventDefault();
        e.stopPropagation(); // bypass MathLive's internal Tab/MathJax focus handling
        focusAnswerControl(next);
    }

    function armFirstKeystroke(field) {
        // MathLive moves focus to its keyboard sink asynchronously. Until
        // then, a genuine click-then-type can dispatch to the previous target.
        STATE.pendingKeyboardFocus = {
            field, previous: document.activeElement, expires: performance.now() + 1000,
        };
    }

    function catchEarlyMathKeystroke(e) {
        const pending = STATE.pendingKeyboardFocus;
        if (!pending || !pending.field.isConnected || performance.now() > pending.expires) {
            STATE.pendingKeyboardFocus = null;
            return;
        }
        const { field, previous } = pending;
        const source = e.composedPath()[0];
        if (e.target === field && source !== field) {
            STATE.pendingKeyboardFocus = null; // actual MathLive sink receives it
            return;
        }
        if (e.target !== field && e.target !== previous && e.target !== document.body) return;
        if (e.defaultPrevented || e.isComposing || e.altKey || e.ctrlKey || e.metaKey
            || !/^[\x20-\x7e]$/.test(e.key)) return;
        if (field.executeCommand(['typedText', e.key]) === false) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        const input = STATE.fieldToInput.get(field);
        if (input) setNativeInputValue(input, mathliveLatexToPlain(field.value || ''));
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

    function insertPlainIntoInput(input, token, caretOffset) {
        if (!input || input.disabled) return;
        const start = input.selectionStart == null ? input.value.length : input.selectionStart;
        const end = input.selectionEnd == null ? start : input.selectionEnd;
        const before = input.value.slice(0, start);
        const after = input.value.slice(end);
        const nextVal = before + token + after;
        setNativeInputValue(input, nextVal);
        const caret = start + (caretOffset ?? token.length);
        try {
            input.focus();
            input.setSelectionRange(caret, caret);
        } catch (_e) { /* ignore */ }
    }

    function insertIntoActiveTarget(latexSnippet, plainSnippet, plainCaret) {
        const { input, mf } = ensureActiveTarget();
        if (!input) return;
        if (mf && !STATE.plainMode && isMathLiveAvailable()) {
            try {
                mf.focus();
                // When the whole field is a number, a/b moves it into the numerator.
                const prior = String(mf.value || '').trim();
                const carryNumerator = latexSnippet === '\\frac{#@}{#0}'
                    && mf.selectionIsCollapsed === true && mf.position === mf.lastOffset
                    && /^-?(?:\d+(?:\.\d*)?|\.\d+)$/.test(prior);
                // Date/age literal keys must be inserted as TeX even after a
                // previous Chinese text atom switched the editor into text mode.
                const contextualLiteral = ['無解', '月', '日'].includes(plainSnippet)
                    && STATE.questionKeyboardGroups?.some(g => g === 'junior_context_age' || g === 'junior_context_date');
                mf.executeCommand(['insert', carryNumerator ? '\\frac{' + prior + '}{#0}' : latexSnippet, {
                    insertionMode: carryNumerator ? 'replaceAll' : 'replaceSelection',
                    selectionMode: contextualLiteral ? 'after' : 'placeholder',
                    ...(contextualLiteral ? {format: 'latex', mode: 'math'} : {}),
                }]);
                // Sync immediately in case executeCommand doesn't fire input synchronously
                const plain = mathliveLatexToPlain(mf.value || '');
                setNativeInputValue(input, plain);
            } catch (_e) {
                insertPlainIntoInput(input, plainSnippet != null ? plainSnippet : mathliveLatexToPlain(latexSnippet), plainCaret);
            }
        } else {
            insertPlainIntoInput(input, plainSnippet != null ? plainSnippet : mathliveLatexToPlain(latexSnippet), plainCaret);
        }
    }

    function runDrawerCommand(cmd) {
        if (cmd === 'next') {
            focusNextField();
            return;
        }
        const { input, mf } = ensureActiveTarget();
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
                    const leftover = (mf.value || '').replace(/\s+/g, '');
                    if (['\\left(\\right)', '\\left.\\right)', '\\left(\\right.', '()'].includes(leftover)
                            && mf.selectionIsCollapsed !== false) {
                        // Empty parentheses left by a deleted log template.
                        mf.setValue('');
                    } else {
                        mf.executeCommand('deleteBackward');
                    }
                } else if (cmd === 'left') {
                    mf.executeCommand('moveToPreviousChar');
                } else if (cmd === 'right') {
                    mf.executeCommand('moveToNextChar');
                    // After leaving a logarithm base, one right arrow stops just
                    // before the argument parentheses. Enter the argument.
                    const prefix = mf.getValue(0, mf.position);
                    const suffix = mf.getValue(mf.position, mf.lastOffset);
                    if (/\\log_(?:\{[^{}]*\}|[A-Za-z0-9])$/.test(prefix)
                            && /^\\left\(/.test(suffix)) {
                        mf.executeCommand('moveToNextChar');
                    }
                } else if (cmd === 'up' || cmd === 'down') {
                    mf.executeCommand(cmd === 'up' ? 'moveUp' : 'moveDown');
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
            { id: 'poly', label: '常用' },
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
        smartBar.setAttribute('aria-label', '本單元快捷鍵');
        STATE.smartBarEl = smartBar;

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
        inner.appendChild(smartBar);

        // Panel 1: same base keys and positions for every unit.
        const panelPoly = document.createElement('div');
        panelPoly.className = 'ml-drawer-panel active';
        panelPoly.dataset.panel = 'poly';
        const op = (label, latex = label, plain = latex) => ({ label, latex, plain, cls: 'ml-key-op' });
        const nav = (label, cmd) => ({ label, cmd, cls: 'ml-key-fn' });
        const digits = (n) => [...n].map(symbolKey);
        buildKeyRows(panelPoly, [
            [...digits('789'), op('÷', '\\div', '/'), nav('↑', 'up'), op('('), op(')')],
            [...digits('456'), op('×', '\\cdot', '*'), nav('↓', 'down'), op('a/b', '\\frac{#@}{#0}', '/'), op('√', '\\sqrt{#0}', 'sqrt(')],
            [...digits('123'), op('−', '-'), nav('←', 'left'), op('□ⁿ', '^{#0}', '^'), { label: '⌫', cmd: 'backspace', cls: 'ml-key-danger' }],
            [...digits('0.'), op('='), op('+'), nav('→', 'right'), op(','), op('±', '\\pm', '+-')],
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
                ...inequalityKeys.map((key) => ({ ...key, cls: 'ml-key-op' })),
                { label: '≠', latex: '\\ne', plain: '!=', cls: 'ml-key-op' },
                { label: '±', latex: '\\pm', plain: '+-', cls: 'ml-key-op' },
                { label: '∞', latex: '\\infty', plain: 'oo', cls: 'ml-key-op' },
                { label: '∅', title: '空集合（無解）', latex: '\\emptyset', plain: '∅', cls: 'ml-key-op' },
                { ...QUESTION_GROUPS.set_braces[0], cls: 'ml-key-op' },
                { ...QUESTION_GROUPS.set_braces[1], cls: 'ml-key-op' },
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
        drawer.addEventListener('transitionend', event => {
            if (event.propertyName === 'transform' && STATE.drawerOpen && STATE.activeInput)
                keepAnswerAboveDrawer(STATE.activeInput, STATE.activeMathField);
        });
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
            if (STATE.activeInput) keepAnswerAboveDrawer(STATE.activeInput, STATE.activeMathField);
        } else {
            document.body.style.removeProperty('--ml-drawer-space');
        }
    }

    // Keep the supplied number line readable even if the drawing surface is
    // below the keyboard. The real scratchpad still owns pen strokes.
    function syncLegacyJuniorLinePreview() {
        const drawer = STATE.drawerEl;
        if (!drawer) return;
        const current = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null);
        const spec = current?.visual_spec;
        const runtime = window.VisualSpecRuntime;
        let preview = drawer.querySelector('#junior-number-line-keyboard-preview');
        // This particular number line has directional arrows and named endpoints.
        // Keep enough width for three distinct label lanes even on a phone.
        let frog = drawer.querySelector('#junior-frog-keyboard-preview');
        const frogEligible = STATE.drawerOpen && current?.skill_id?.startsWith('jh_')
            && current?.problem_type_id === 'junior_kx_33_src17'
            && spec?.kind === 'number_line_canvas' && runtime?.isVisualSpecRenderable(spec);
        if (frogEligible) {
            preview?.remove();
            if (!frog) {
                frog=document.createElement('div');
                frog.id='junior-frog-keyboard-preview';
                frog.style.cssText='width:calc(100% - 18px);max-width:660px;margin:0 auto;overflow-x:auto;overflow-y:hidden;background:white;touch-action:pan-x;overscroll-behavior-x:contain';
                frog.setAttribute('role','region');
                frog.setAttribute('aria-label','數線與方向參考，可左右捲動');
                const caption=document.createElement('div');
                caption.style.cssText='position:sticky;left:0;max-width:100%;font-size:12px;text-align:center;padding:2px 0;color:#334155;white-space:normal';
                caption.dataset.frogReadout='1';
                frog.appendChild(caption);
                const surface=document.createElement('canvas');
                surface.style.cssText='display:block;height:130px;max-width:none;touch-action:pan-x!important;pointer-events:none';
                surface.setAttribute('role','img');
                surface.setAttribute('aria-label','A、B 的數線位置與移動方向；手寫請在原手寫區');
                frog.appendChild(surface);
                drawer.prepend(frog);
            }
            const endpointA=spec.points?.find(p=>p.label==='A')?.x;
            const endpointB=spec.points?.find(p=>p.label==='B')?.x;
            if (Number.isFinite(endpointA)&&Number.isFinite(endpointB)) {
                frog.querySelector('[data-frog-readout]').textContent='A：'+endpointA+'（向左）　B：'+endpointB+'（向右）';
            }
            const span=(Number(spec.x_range?.[1])-Number(spec.x_range?.[0]))||25;
            const width=Math.max(frog.clientWidth,550,Math.ceil(span*15));
            const height=130;
            const surface=frog.querySelector('canvas');
            surface.style.width=width+'px';
            runtime.renderToCanvas(surface,spec,{width,height,padding:10,manageCanvasSize:true,
                devicePixelRatio:window.devicePixelRatio || 1});
            return;
        }
        frog?.remove();
        const eligible = STATE.drawerOpen && current?.skill_id?.startsWith('jh_')
            && (/^junior_kx_(?:12_src(?:01|02|05|06))$/.test(String(current?.problem_type_id || '')) && spec?.kind === 'number_line_canvas'
                || current?.problem_type_id === 'junior_kx_33_src09' && spec?.kind === 'diagram')
            && runtime?.isVisualSpecRenderable(spec);
        if (!eligible) {
            preview?.remove();
            return;
        }
        if (!preview) {
            preview = document.createElement('canvas');
            preview.id = 'junior-number-line-keyboard-preview';
            preview.setAttribute('role','img');
            preview.setAttribute('aria-label','數線讀值參考；手寫請在原手寫區操作');
            preview.style.cssText = 'display:block;width:calc(100% - 18px);max-width:660px;height:74px;margin:0 auto;background:white';
            drawer.prepend(preview);
        }
        const height = spec?.kind === 'diagram' ? 120 : 74;
        preview.style.height = height + 'px';
        const width = preview.clientWidth;
        if (width) runtime.renderToCanvas(preview,spec,{
            width, height, padding:10, manageCanvasSize:true, devicePixelRatio:window.devicePixelRatio || 1
        });
    }

    function kangxuan11ReadingLine(current = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null)) {
        const spec = current?.visual_spec;
        return current?.skill_id?.startsWith('jh_')
            && /^junior_kx_(?:11_src(?:08|10|11|32)|12_src(?:01|02|05|06))$/.test(String(current?.problem_type_id || ''))
            && spec?.kind === 'number_line_canvas' && window.VisualSpecRuntime?.isVisualSpecRenderable(spec)
            ? spec : null;
    }

    function renderKangxuan11ReadingLine(canvas, spec) {
        // Each unit uses the same horizontal length; even tenths remain separable.
        // No ticks or labels are fabricated, and the rendered copy cannot be drawn on.
        const span = spec.x_range[1] - spec.x_range[0];
        const width = Math.max(360, 20 + 86 * span);
        const height = 96;
        canvas.style.cssText = 'display:block;max-width:none;background:white;width:'+width+'px;height:'+height+'px';
        const ratio = window.devicePixelRatio || 1;
        canvas.width = Math.round(width * ratio);
        canvas.height = Math.round(height * ratio);
        const ctx = canvas.getContext('2d');
        if (!ctx) return;
        ctx.scale(ratio,ratio);
        const current = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null);
        const movement = /^junior_kx_12_src/.test(String(current?.problem_type_id || ''));
        window.ScratchpadBackgroundLayer?.drawKangxuan11NumberLine(ctx,{...spec,kangxuan_12_movement_axis:movement},width,height);
        if (movement) {
            canvas.parentElement.scrollLeft = 15 - (width - 30) * spec.x_range[0] / span - canvas.parentElement.clientWidth / 2;
        }
    }

    function kangxuan11ReadingPanel() {
        const panel = document.createElement('div');
        panel.style.cssText = 'background:white;color:#334155;min-width:0';
        const hint = document.createElement('div');
        hint.textContent = '左右滑動看完整數線；要標記請用手寫區。';
        hint.id = 'kx11-line-scroll-hint-' + (STATE.drawerOpen ? 'keyboard' : 'practice');
        hint.style.cssText = 'font-size:13px;padding:2px 8px';
        const scroll = document.createElement('div');
        scroll.style.cssText = 'overflow-x:auto;overscroll-behavior-x:contain;touch-action:pan-x;max-width:100%;border:1px solid #cbd5e1';
        scroll.tabIndex = 0;
        scroll.setAttribute('role','region');
        scroll.setAttribute('aria-label','放大數線');
        scroll.setAttribute('aria-describedby',hint.id);
        const canvas = document.createElement('canvas');
        canvas.setAttribute('role','img');
        canvas.setAttribute('aria-label','題目給定的數線、刻度和點');
        scroll.appendChild(canvas);
        panel.append(hint,scroll);
        return panel;
    }

    function syncJuniorLinePreview() {
        const current = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null);
        const spec = kangxuan11ReadingLine(current);
        const drawer = STATE.drawerEl;
        const scoped = drawer?.querySelector('#kx11-readable-line-keyboard');
        if (!spec || !STATE.drawerOpen) {
            scoped?.remove();
            syncLegacyJuniorLinePreview();
            return;
        }
        drawer.querySelector('#junior-number-line-keyboard-preview')?.remove();
        const panel = scoped || kangxuan11ReadingPanel();
        if (!scoped) {
            panel.id = 'kx11-readable-line-keyboard';
            panel.style.cssText += ';width:calc(100% - 18px);max-width:920px;margin:0 auto';
            drawer.prepend(panel);
        }
        if (panel._spec !== spec) {
            panel._spec = spec;
            panel.querySelector('canvas').parentElement.scrollLeft = 0;
            renderKangxuan11ReadingLine(panel.querySelector('canvas'),spec);
        }
    }

    function syncKangxuan11ReadingButton() {
        const current = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null);
        const spec = kangxuan11ReadingLine(current);
        const existing = document.getElementById('kx11-readable-line-button');
        const openDialog = document.getElementById('kx11-readable-line-dialog');
        if (openDialog && openDialog._spec !== spec) { openDialog.close(); openDialog.remove(); }
        if (!spec) { existing?.remove(); return; }
        const tools = document.querySelector('#scratchpad-controls .scratchpad-tools-primary');
        if (!tools || existing) return;
        const button = document.createElement('button');
        button.id = 'kx11-readable-line-button';
        button.className = 'tool-btn';
        button.type = 'button';
        button.textContent = '放大讀圖';
        button.style.cssText = 'width:auto;min-width:76px;padding:0 8px;white-space:nowrap';
        button.addEventListener('pointerdown', event => event.stopPropagation());
        button.addEventListener('click', () => {
            const fresh = kangxuan11ReadingLine();
            if (!fresh) return;
            const dialog = document.createElement('dialog');
            dialog.id = 'kx11-readable-line-dialog';
            dialog._spec = fresh;
            dialog.style.cssText = 'width:min(930px,calc(100% - 16px));max-width:calc(100% - 16px);padding:10px;border:1px solid #94a3b8;border-radius:8px';
            dialog.setAttribute('aria-label','放大閱讀題目數線');
            const close = document.createElement('button');
            close.type = 'button';
            close.textContent = '回到作答';
            close.style.cssText = 'min-height:40px;padding:0 12px;margin:0 0 6px';
            close.onclick = () => dialog.close();
            const panel = kangxuan11ReadingPanel();
            panel.querySelector('[id]').id = 'kx11-line-scroll-hint-dialog';
            panel.querySelector('[aria-describedby]').setAttribute('aria-describedby','kx11-line-scroll-hint-dialog');
            dialog.append(close,panel);
            dialog.addEventListener('close', () => { dialog.remove(); button.focus(); });
            document.body.appendChild(dialog);
            dialog.showModal();
            renderKangxuan11ReadingLine(panel.querySelector('canvas'),fresh);
        });
        tools.appendChild(button);
    }

    function syncKangxuan14FractionGuidance() {
        if (!STATE.drawerEl) return;
        const current = getCurrentQuestionPayload() || (typeof currentQuestion !== 'undefined' ? currentQuestion : null);
        const isKangxuanScientificQ4 = String(current?.skill_id || '').startsWith('jh_')
            && current?.problem_type_id === 'junior_kx_14_src25';
        let guidance = STATE.drawerEl.querySelector('#kx14-fraction-guidance');
        if (isKangxuanScientificQ4 && !guidance) {
            guidance = document.createElement('div');
            guidance.id = 'kx14-fraction-guidance';
            guidance.textContent = '先打分子再按 a/b，外框跳到分母後就能輸入。若還在分子，再按 ↓。';
            guidance.style.cssText = 'color:#334155;background:white;font-size:12px;padding:2px 8px';
            STATE.drawerEl.prepend(guidance);
        } else if (!isKangxuanScientificQ4) {
            guidance?.remove();
        }
        for (const key of STATE.drawerEl.querySelectorAll('.ml-key')) {
            if (key.textContent.trim() !== 'a/b') continue;
            if (isKangxuanScientificQ4) {
                key.dataset.kxFractionHint = '1';
                key.title = '已有分子時按 a/b，再確認分母空格後輸入；若分母未選到，再按 ↓。';
            } else if (key.dataset.kxFractionHint) {
                delete key.dataset.kxFractionHint;
                key.removeAttribute('title');
            }
        }
    }

    function openDrawer() {
        ensureDrawerBuilt();
        refreshSmartBar();
        STATE.drawerOpen = true;
        STATE.drawerEl.classList.add('ml-drawer-open');
        syncKangxuan14FractionGuidance();
        syncJuniorLinePreview();
        syncDrawerSpace();
        updateToolbarState();
        // Classic scripts may hold currentQuestion as a global lexical
        // binding (not a property of window). Scope this offset correction
        // to the verified lower U1 table, and use the actual scroll ancestor.
        const lowerType = getCurrentQuestionPayload()?.problem_type_id
            || (typeof currentQuestion !== 'undefined' ? currentQuestion?.problem_type_id : '');
        if (/^(?:elective_a2_u01_|elective_a2_u02_|elective_a2_u03_|elective_a2_u04_|elective_a2_u05_|elective_a2_u06_|elective_a2_u07_)/.test(String(lowerType || ''))) {
            setTimeout(() => {
                if (!STATE.drawerOpen) return;
                const control = STATE.activeMathField || STATE.activeInput;
                if (!control?.isConnected) return;
                const limit = STATE.drawerEl.getBoundingClientRect().top - 12;
                const delta = control.getBoundingClientRect().bottom - limit;
                if (delta <= 0) return;
                let scroller = control.parentElement;
                while (scroller && !(scroller.scrollHeight > scroller.clientHeight + 5 &&
                    /auto|scroll/.test(getComputedStyle(scroller).overflowY))) scroller = scroller.parentElement;
                (scroller || document.scrollingElement).scrollTop += Math.ceil(delta);
            }, 350);
        }
    }

    function closeDrawer() {
        STATE.drawerOpen = false;
        if (STATE.drawerEl) {
            STATE.drawerEl.classList.remove('ml-drawer-open');
            syncJuniorLinePreview();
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
            const wasOpen = STATE.drawerOpen;
            ensureActiveTarget();
            if (wasOpen) closeDrawer();
            else openDrawer();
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
        const hasMathInput = inputs.some((inp) => !usesNativeText(inp) && !isYesNoQuestion(inp) && !inp.readOnly);
        if (isSingleChoiceQuestion() || !hasMathInput) {
            hints.style.display = 'none';
            if (STATE.drawerOpen) {
                STATE.drawerOpen = false;
                if (STATE.drawerEl) STATE.drawerEl.classList.remove('ml-drawer-open');
                syncJuniorLinePreview();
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
            const reading = Boolean(kangxuan11ReadingLine());
            if (reading || kbBtn.dataset.kx11Reading) {
                kbBtn.textContent = reading ? (STATE.drawerOpen ? '收起數學鍵盤' : '開啟數學鍵盤') : '⌨ 數學鍵盤';
                if (reading) kbBtn.dataset.kx11Reading = '1';
                else delete kbBtn.dataset.kx11Reading;
            }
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
            const hiddenByPage = inp.type === 'hidden' || inp.style.display === 'none' || inp.disabled;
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
        syncKangxuan11ReadingButton();
        syncJuniorLinePreview();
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
            if (!mf || hasPendingFieldWrite(mf)) return;
            const targetLatex = plainToMathliveLatex(inp.value || '');
            if (mathliveLatexToPlain(mf.value || '') !== String(inp.value || '')) {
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
        document.addEventListener('pointerdown', () => { STATE.pendingKeyboardFocus = null; }, true);
        document.addEventListener('focusin', (e) => {
            const pending = STATE.pendingKeyboardFocus;
            if (pending && e.target !== pending.field) STATE.pendingKeyboardFocus = null;
        }, true);
        document.addEventListener('keydown', handleAnswerTab, true);
        document.addEventListener('keydown', catchEarlyMathKeystroke, true);
        const activateNativeInput = (e) => {
            if (isManagedInput(e.target)) activateAnswerInput(e.target, null);
        };
        document.addEventListener('focusin', activateNativeInput);
        document.addEventListener('pointerdown', activateNativeInput);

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
        setQuestionKeyboardGroups,
        getInputAnswer,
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
