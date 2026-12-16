(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.MathDisplayNormalizer = api;
}(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "TEXTAREA", "INPUT", "PRE", "CODE", "MJX-CONTAINER"]);

  function fraction(sign, numerator, denominator, trailingPi) {
    const top = trailingPi ? (String(numerator) === "1" ? "\\pi" : `${numerator}\\pi`) : numerator;
    return `${sign || ""}\\frac{${top}}{${denominator}}`;
  }

  function isPlainTextException(text) {
    return /(?:https?:\/\/|file:\/\/|[A-Za-z]:\\|(?:日期|年月日|路徑|網址|URL|date|path)\s*[:：]?)/i.test(text);
  }

  // Defensive numeric-only parser shared by choices and explicit math spans.
  // It formats syntax, never executes expressions or interprets prose.
  function numericLatex(source) {
    if (source.length > 512 || !/^[0-9.sqrt()+*/\s-]+$/.test(source)) return null;
    const tokens = source.match(/sqrt|\d+(?:\.\d+)?|[()+*/-]/g) || [];
    if (tokens.length > 128 || tokens.join('') !== source.replace(/\s/g, '')) return null;
    let i = 0;
    const group = (v, p) => v.p < p ? `\\left(${v.text}\\right)` : v.text;
    function atom() {
      const token = tokens[i++];
      if (token === '+' || token === '-') {
        return { text: token + group(atom(), 3), p: 3 };
      }
      if (token === '(' || token === 'sqrt') {
        if (token === 'sqrt' && tokens[i++] !== '(') throw Error('sqrt argument');
        const value = expr(0);
        if (tokens[i++] !== ')') throw Error('parenthesis');
        return token === 'sqrt' ? { text: `\\sqrt{${value.text}}`, p: 4 } : value;
      }
      if (!token || !/^\d+(?:\.\d+)?$/.test(token)) throw Error('number');
      return { text: token, p: 4 };
    }
    function expr(min) {
      let left = atom();
      while (i < tokens.length) {
        const op = tokens[i];
        const p = op === '+' || op === '-' ? 1 : op === '*' || op === '/' ? 2 : 0;
        if (!p || p <= min) break;
        i++;
        const right = expr(p);
        if (op === '/') left = { text: `\\frac{${left.text}}{${right.text}}`, p: 4 };
        else {
          const rhs = group(right, p + 1);
          const sign = op === '*' ? (/^\\(?:sqrt|left\()/.test(rhs) ? '' : ' \\times ') : ` ${op} `;
          left = { text: group(left, p) + sign + rhs, p };
        }
      }
      return left;
    }
    try {
      const result = expr(0);
      return i === tokens.length ? result.text : null;
    } catch (_) { return null; }
  }

  // "/" division inside text that is already known to be math (an explicit
  // delimiter span or a choice classified as math).  Each operand follows
  // operator precedence: a number, a letter or \command with its ^/_ script,
  // a (...) / {...} group, or a known function call.  Anything else is left as is.
  const FUNCTION_NAME = /(?:\\?(?:sqrt|sin|cos|tan|cot|sec|csc|log|ln|exp))$/;
  const TEXT_COMMAND = /\\(?:text|mathrm|operatorname|textrm|mbox)\s*\{$/;
  const LETTER = /[A-Za-z\u03b1-\u03c9\u0391-\u03a9]/;

  function matchBack(text, close) {
    const closeChar = text[close];
    const openChar = closeChar === ')' ? '(' : '{';
    let depth = 0;
    for (let k = close; k >= 0; k -= 1) {
      if (text[k] === closeChar) depth += 1;
      else if (text[k] === openChar && --depth === 0) return k;
    }
    return -1;
  }

  function matchForward(text, open) {
    const openChar = text[open];
    const closeChar = openChar === '(' ? ')' : '}';
    let depth = 0;
    for (let k = open; k < text.length; k += 1) {
      if (text[k] === openChar) depth += 1;
      else if (text[k] === closeChar && --depth === 0) return k;
    }
    return -1;
  }

  function atomStart(text, end) {
    let j = end;
    const c = text[j];
    let start = -1;
    if (c === '²' || c === '³') return atomStart(text, j - 1);
    if (c === ')') {
      start = matchBack(text, j);
      if (start < 0) return -1;
      const before = text.slice(0, start);
      if (/\\(?:left|right)$/.test(before)) return -1;
      const name = before.match(FUNCTION_NAME) || (!/\\[A-Za-z]+$/.test(before) && before.match(/[A-Za-z]$/));
      if (name) start -= name[0].length;
    } else if (c === '}') {
      start = matchBack(text, j);
      while (start > 0 && text[start - 1] === '}') start = matchBack(text, start - 1);
      if (start < 0) return -1;
      if (TEXT_COMMAND.test(text.slice(0, start + 1))) return -1;
      const command = text.slice(0, start).match(/\\[A-Za-z]+$/);
      if (command) start -= command[0].length;
    } else if (/[0-9.]/.test(c || '')) {
      start = j;
      while (start > 0 && /[0-9.]/.test(text[start - 1])) start -= 1;
    } else if (LETTER.test(c || '')) {
      const command = text.slice(0, j + 1).match(/\\[A-Za-z]+$/);
      start = command ? j + 1 - command[0].length : j;
    } else {
      return -1;
    }
    // Classroom coefficients bind to the following atom: 16\sqrt{41}/41, 20\pi/3.
    if (start > 0 && /\\(?:sqrt|pi)\b/.test(text.slice(start, start + 6))) {
      let k = start - 1;
      while (k >= 0 && /[0-9.]/.test(text[k])) k -= 1;
      start = k + 1;
    }
    if (start > 1 && (text[start - 1] === '^' || text[start - 1] === '_')) {
      const base = atomStart(text, start - 2);
      if (base >= 0) start = base;
    }
    return start;
  }

  function atomEnd(text, begin, allowScript) {
    const c = text[begin];
    let end = -1;
    const fn = text.slice(begin).match(/^\\?(?:sqrt|sin|cos|tan|cot|sec|csc|log|ln|exp)(?=\s*[({])/);
    if (fn) {
      const open = begin + fn[0].length + (text.slice(begin + fn[0].length).match(/^\s*/)[0].length);
      const close = matchForward(text, open);
      return close < 0 ? -1 : close + 1;
    }
    if (c === '(' || c === '{') {
      const close = matchForward(text, begin);
      if (close < 0) return -1;
      end = close + 1;
    } else if (c === '\\') {
      const command = text.slice(begin).match(/^\\[A-Za-z]+/);
      if (!command || command[0] === '\\left' || command[0] === '\\right') return -1;
      end = begin + command[0].length;
      while (text[end] === '{') {
        const close = matchForward(text, end);
        if (close < 0) return -1;
        end = close + 1;
      }
    } else if (/[0-9]/.test(c || '')) {
      end = begin;
      while (end < text.length && /[0-9.]/.test(text[end])) end += 1;
    } else if (LETTER.test(c || '')) {
      end = begin + 1;
    } else {
      return -1;
    }
    while (text[end] === '²' || text[end] === '³') end += 1;
    if (allowScript !== false && (text[end] === '^' || text[end] === '_')) {
      const scriptEnd = atomEnd(text, end + 1, false);
      if (scriptEnd > 0) end = scriptEnd;
    }
    return end;
  }

  function unwrapGroup(operand) {
    const first = operand[0];
    if ((first === '(' || first === '{') && matchForward(operand, 0) === operand.length - 1) {
      return operand.slice(1, -1).trim();
    }
    return operand.trim();
  }

  function slashFractionsToLatex(value) {
    let text = String(value ?? "");
    if (!text.includes('/')) return text;
    let from = 0;
    for (let guard = 0; guard < 64; guard += 1) {
      const slash = text.indexOf('/', from);
      if (slash < 0) break;
      from = slash + 1;
      if (text[slash - 1] === '/' || text[slash + 1] === '/') continue;
      const openText = text.slice(0, slash).match(/\\(?:text|mathrm|operatorname|textrm|mbox)\s*\{[^{}]*$/);
      if (openText) continue;
      let leftEnd = slash - 1;
      while (leftEnd >= 0 && text[leftEnd] === ' ') leftEnd -= 1;
      let rightBegin = slash + 1;
      while (rightBegin < text.length && text[rightBegin] === ' ') rightBegin += 1;
      const leftStart = leftEnd >= 0 ? atomStart(text, leftEnd) : -1;
      const rightEnd = rightBegin < text.length ? atomEnd(text, rightBegin) : -1;
      if (leftStart < 0 || rightEnd < 0) continue;
      const numerator = unwrapGroup(text.slice(leftStart, leftEnd + 1));
      const denominator = unwrapGroup(text.slice(rightBegin, rightEnd));
      if (!numerator || !denominator) continue;
      const latex = `\\frac{${numerator}}{${denominator}}`;
      text = text.slice(0, leftStart) + latex + text.slice(rightEnd);
      from = leftStart;
    }
    return text;
  }

  // Unicode radical √ is not MathJax TeX. Convert √n / √(…) / √{…} to \sqrt{…}
  // so the vinculum covers the radicand; wrap only when the surrounding text is not
  // already inside an explicit math delimiter.
  function replaceUnicodeRadicals(text, wrapBare) {
    return String(text ?? "").replace(
      /√\s*(?:\(([^()]+)\)|\{([^{}]+)\}|(\d+(?:\.\d+)?))/g,
      (_, paren, brace, digits) => {
        const latex = `\\sqrt{${paren ?? brace ?? digits}}`;
        return wrapBare ? `\\(${latex}\\)` : latex;
      }
    );
  }

  function normalizeMathText(value, options) {
    const raw = String(value ?? "");
    // Only repair ASCII math in explicit delimiters; existing TeX passes through.
    const spans = /\\\(([\s\S]*?)\\\)|\\\[([\s\S]*?)\\\]|\$\$([\s\S]*?)\$\$|\$([^$]*?)\$/g;
    if (spans.test(raw)) {
      spans.lastIndex = 0;
      const repaired = raw.replace(spans, (whole, ...parts) => {
        const originalBody = parts.slice(0, 4).find(x => x !== undefined);
        let body = replaceUnicodeRadicals(originalBody, false);
        if (!body.includes('\\')) {
          const assignment = body.match(/^([A-Za-z]\s*=\s*)(.+)$/);
          const expression = assignment ? assignment[2] : body;
          const latex = numericLatex(expression.trim());
          if (latex !== null) {
            return whole.replace(originalBody, () => (assignment ? assignment[1] : '') + latex);
          }
          body = asciiSymbolicToLatex(body);
        }
        const converted = slashFractionsToLatex(body);
        return converted === originalBody ? whole : whole.replace(originalBody, () => converted);
      });
      // Radicals that sit outside any delimiter still need local math spans.
      return replaceUnicodeRadicals(repaired, true);
    }
    // Undelimited prose may still contain Unicode radicals (e.g. sinθ=√3cosθ).
    // Prefer numericLatex on the original ASCII (sqrt/pi-free paths) before symbolic upgrades.
    const source = replaceUnicodeRadicals(raw, true);
    // "(1)" / "（2）" are subquestion markers; typesetting them drops the parentheses.
    if (/^[\(（]\s*\d{1,2}\s*[\)）]$/.test(source.trim())) return source;
    if (!/^[+-]?\d+(?:\.\d+)?$/.test(source.trim())) {
      const latex = numericLatex(source.trim());
      if (latex !== null) return `\\(${latex}\\)`;
    }
    if (!source) return source;
    const alreadyDelimited = /(?:\\\(|\\\[|\$\$|\$)/.test(source);
    const wrap = (latex) => alreadyDelimited ? latex : `\\(${latex}\\)`;
    // Bare TeX commands (vectors, fractions, roots) need delimiters for MathJax.
    if (!alreadyDelimited && /\\[a-zA-Z]+/.test(source) && (options?.mathContext === true || !isPlainTextException(source))) {
      return `\\(${options?.mathContext === true ? slashFractionsToLatex(source) : source}\\)`;
    }
    if (/\\(?:d?frac|tfrac)\s*\{/.test(source)) return source;
    let text = source;

    text = text.replace(/\b(sin|cos|tan)\s*\(\s*(-?)(\d*)\s*\*?\s*(?:π|\\pi|pi)\s*\/\s*(\d+)\s*\)/gi,
      (_, fn, sign, coefficient, denominator) => wrap(`\\${fn.toLowerCase()}\\left(${fraction(sign, coefficient || "1", denominator, true)}\\right)`));
    text = text.replace(/(-?)\s*\(\s*(\d+)\s*\/\s*(\d+)\s*\)\s*(π|\\pi)/g,
      (_, sign, numerator, denominator) => wrap(`${sign || ""}\\frac{${numerator}}{${denominator}}\\pi`));
    text = text.replace(/(-?)(\d*)\s*\*?\s*(?:π|\\pi|pi)\s*\/\s*(\d+)/gi,
      (_, sign, coefficient, denominator) => wrap(fraction(sign, coefficient || "1", denominator, true)));
    text = text.replace(/-\s*\(\s*(\d+)\s*\/\s*(\d+)\s*\)/g,
      (_, numerator, denominator) => wrap(fraction("-", numerator, denominator, false)));

    if (!isPlainTextException(source) || options?.mathContext === true) {
      text = text.replace(/(^|[^\w\\/])(-?)(\d+)\s*\/\s*(\d+)(?![\w/])/g,
        (_, prefix, sign, numerator, denominator) => `${prefix}${wrap(fraction(sign, numerator, denominator, false))}`);
    }
    // Residual SymPy/ASCII (** / sqrt( / 2*(x / >=). Do not pull URLs or bare trig prose.
    if (
      text === source
      && !CJK.test(source)
      && !isPlainTextException(source)
      && (/\*\*/.test(source) || /\bsqrt\s*\(/i.test(source) || /\d\s*\*\s*[A-Za-z(\\)]/.test(source)
        || /[<>]=|!=/.test(source) || (options?.mathContext === true && /[\^_/]/.test(source)))
    ) {
      const stacked = slashFractionsToLatex(asciiSymbolicToLatex(source));
      if (/\\[a-zA-Z]+/.test(stacked) || /[\^_]/.test(stacked) || /[<>≤≥≠]/.test(stacked)) {
        return wrap(stacked);
      }
    }
    // Mixed Chinese stems still need x^1 → x and ASCII inequalities (display only).
    text = text.replace(/\bx\^1(?!\d)/g, "x");
    if (!isPlainTextException(source)) {
      text = text.replace(/([A-Za-z0-9\)\u3400-\u9fff])\s*>=\s*([A-Za-z0-9\(\-\u3400-\u9fff])/g,
        (_, a, b) => `${a} \\(\\geq\\) ${b}`);
      text = text.replace(/([A-Za-z0-9\)\u3400-\u9fff])\s*<=\s*([A-Za-z0-9\(\-\u3400-\u9fff])/g,
        (_, a, b) => `${a} \\(\\leq\\) ${b}`);
    }
    return text;
  }

  function normalizeElement(rootElement, options) {
    if (!rootElement || typeof document === "undefined" || !document.createTreeWalker) return rootElement;
    const walker = document.createTreeWalker(rootElement, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach((node) => {
      const parent = node.parentElement;
      if (!parent || SKIP_TAGS.has(parent.tagName) || parent.closest("mjx-container")) return;
      const normalized = normalizeMathText(node.nodeValue, options);
      if (normalized !== node.nodeValue) node.nodeValue = normalized;
    });
    return rootElement;
  }

  // --- AI Tutor replies -------------------------------------------------------
  // Tutor text is prose with math.  Delimited math is left as TeX; only a bare run
  // of ASCII math that contains a TeX command (4 \times 4, \frac{2}{3}) gets \( \).
  // Chinese prose is never placed in math mode.
  const TUTOR_SPANS = /\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|\$[^$\n]*?\$/g;
  const BARE_TEX_RUN = /[A-Za-z0-9\\{}()[\]^_+\-*/=<>|.,:'! ]*\\[A-Za-z]+[A-Za-z0-9\\{}()[\]^_+\-*/=<>|.,:'! ]*/g;
  const EDGE_PUNCTUATION = /^[\s.,:;'!]+|[\s.,:;'!]+$/g;

  function balanced(text) {
    let round = 0;
    let curly = 0;
    for (const ch of text) {
      if (ch === "(") round += 1;
      else if (ch === ")") round -= 1;
      else if (ch === "{") curly += 1;
      else if (ch === "}") curly -= 1;
      if (round < 0 || curly < 0) return false;
    }
    return round === 0 && curly === 0;
  }

  function trimUnmatchedParens(body) {
    let text = body;
    for (let guard = 0; guard < 4 && !balanced(text); guard += 1) {
      if (text.endsWith(")")) text = text.slice(0, -1).trimEnd();
      else if (text.startsWith("(")) text = text.slice(1).trimStart();
      else break;
    }
    return text;
  }

  function hasPlainWord(body) {
    // An English word that is not a TeX command or inside braces means prose, not math.
    const stripped = body.replace(/\\[A-Za-z]+/g, " ").replace(/\{[^{}]*\}/g, " ");
    return /[A-Za-z]{3,}/.test(stripped);
  }

  function wrapBareTex(segment) {
    return segment.replace(BARE_TEX_RUN, (run) => {
      const trimmed = run.replace(EDGE_PUNCTUATION, "");
      const body = trimUnmatchedParens(trimmed);
      if (!body || !/\\[A-Za-z]/.test(body) || !balanced(body)
        || hasPlainWord(body) || isPlainTextException(body)) {
        return run;
      }
      const start = run.indexOf(body);
      return `${run.slice(0, start)}\\(${body}\\)${run.slice(start + body.length)}`;
    });
  }

  function normalizeTutorText(value) {
    const source = String(value ?? "");
    if (!source.includes("\\")) return source;
    let out = "";
    let last = 0;
    TUTOR_SPANS.lastIndex = 0;
    let match;
    while ((match = TUTOR_SPANS.exec(source)) !== null) {
      out += wrapBareTex(source.slice(last, match.index)) + match[0];
      last = match.index + match[0].length;
    }
    return out + wrapBareTex(source.slice(last));
  }

  // References can mix generated radical spans with bare fractions in one line.
  // Wrap each TeX run independently, keeping Chinese prose outside math mode.
  function normalizeReferenceText(value) {
    const text = normalizeTutorText(normalizeMathText(normalizeTutorText(value)));
    const explicitOrNumericFraction = new RegExp(
      TUTOR_SPANS.source + /|\\(?:d?frac|tfrac)\{[+-]?\d+\}\{[+-]?\d+\}/.source, "g",
    );
    return text.replace(explicitOrNumericFraction, token =>
      /^\\(?:d?frac|tfrac)/.test(token) ? '\\(' + token + '\\)' : token
    );
  }

  function normalizeTutorElement(rootElement) {
    if (!rootElement || typeof document === "undefined" || !document.createTreeWalker) return rootElement;
    const walker = document.createTreeWalker(rootElement, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach((node) => {
      const parent = node.parentElement;
      if (!parent || SKIP_TAGS.has(parent.tagName) || parent.closest("mjx-container")) return;
      const normalized = normalizeTutorText(node.nodeValue);
      if (normalized !== node.nodeValue) node.nodeValue = normalized;
    });
    return rootElement;
  }

  // --- Stored answers and question summaries (teacher views) -------------------
  // An answer cell is short: a choice letter or a word stays text, ASCII math
  // (fractions, inequalities, intervals, TeX commands) becomes one \( \) span.
  const CJK = /[\u3400-\u9fff\uf900-\ufaff]/;
  const CHOICE_LETTER = /^[(（]?[A-Ha-h][)）]?$/;
  const ANSWER_MATH = /\\[A-Za-z]+|[\^_<>=≤≥≠∞∪∩±√]|\d\s*\/\s*[\d(-]|[A-Za-z)\]}]\s*\/\s*[\dA-Za-z(]/;

  function setBracesToLatex(text) {
    // "{x | x > 3}" is a set; bare TeX braces would only group.
    if (text[0] === "{" && matchForward(text, 0) === text.length - 1 && /[|:,]/.test(text)) {
      return `\\{${text.slice(1, -1)}\\}`;
    }
    return text;
  }

  // SymPy / ASCII classroom answers: ** powers, sqrt(...), pi, and * juxtaposition.
  // Display only — never changes checker canonical forms.
  function replaceSqrtCalls(text) {
    let out = "";
    let i = 0;
    while (i < text.length) {
      const match = text.slice(i).match(/^sqrt\s*\(/i);
      if (!match) {
        out += text[i];
        i += 1;
        continue;
      }
      const open = i + match[0].length - 1;
      const close = matchForward(text, open);
      if (close < 0) {
        out += text[i];
        i += 1;
        continue;
      }
      out += `\\sqrt{${replaceSqrtCalls(text.slice(open + 1, close))}}`;
      i = close + 1;
    }
    return out;
  }

  function asciiSymbolicToLatex(value) {
    let text = String(value ?? "");
    if (!text) return text;
    text = text.replace(/\*\*/g, "^");
    // Leave bare "pi" for normalizeMathText's dedicated π-fraction patterns.
    // Only upgrade sqrt / juxtaposition / inequalities / x^1 here.
    if (!/\\sqrt\b/.test(text)) text = replaceSqrtCalls(text);
    text = text.replace(/(\d)\s*\*\s*(?=\\(?:pi|sqrt)|[A-Za-z(])/g, "$1");
    text = text.replace(/(\))\s*\*\s*(?=\\(?:pi|sqrt)|[A-Za-z(\d])/g, "$1");
    text = text.replace(/([A-Za-z])\s*\*\s*(?=\\(?:pi|sqrt)|[(])/g, "$1");
    text = text.replace(/\*\s*(?=\\sqrt)/g, "");
    text = text.replace(/\bx\^1(?!\d)/g, "x");
    text = text.replace(/([A-Za-z0-9\)])\^(\d+)\b/g, (_, base, exp) => `${base}^{${exp}}`);
    text = text.replace(/>=/g, "\\geq ").replace(/<=/g, "\\leq ").replace(/!=/g, "\\neq ");
    return text;
  }

  function looksLikeAsciiMathAnswer(source) {
    if (ANSWER_MATH.test(source)) return true;
    if (/\bsqrt\s*\(|\bpi\b|\*\*|(?:^|[^A-Za-z])(?:sin|cos|tan)\b/i.test(source)) return true;
    if (/\d\s*\*\s*[A-Za-z(\\)]/.test(source)) return true;
    if (/[<>]=|!=/.test(source)) return true;
    return false;
  }

  function normalizeAnswerText(value) {
    const source = String(value ?? "").trim();
    if (!source || CHOICE_LETTER.test(source)) return source;
    if (/\\\(|\\\[|\$/.test(source) || source.includes("√")) {
      return normalizeMathText(asciiSymbolicToLatex(source));
    }
    if (CJK.test(source) || isPlainTextException(source)) {
      return normalizeMathText(normalizeTutorText(asciiSymbolicToLatex(source)));
    }
    if (source.length > 400 || /<\/?[A-Za-z][^>]*>/.test(source)) return source;

    // Prefer the shared math pipeline (pi / sqrt / slash) before the slash-only shortcut.
    const viaMath = normalizeMathText(source, { mathContext: true });
    if (viaMath !== source) return viaMath;

    const symbolic = asciiSymbolicToLatex(source);
    if (symbolic !== source) {
      const again = normalizeMathText(symbolic, { mathContext: true });
      if (again !== symbolic) return again;
      if (/\\[a-zA-Z]+/.test(symbolic) || /[\^_]|\\(?:geq|leq|neq)\b/.test(symbolic)) {
        return `\\(${setBracesToLatex(slashFractionsToLatex(symbolic))}\\)`;
      }
    }

    if (!looksLikeAsciiMathAnswer(source)) return source;
    return `\\(${setBracesToLatex(slashFractionsToLatex(replaceUnicodeRadicals(source, false)))}\\)`;
  }

  function normalizeQuestionText(value) {
    return normalizeMathText(normalizeTutorText(asciiSymbolicToLatex(value)));
  }

  // MathJax typeset calls must not overlap; concurrent calls on the same
  // container can leave SVG with NaN sizes.  Typeset only after the node is in the DOM.
  let typesetChain = Promise.resolve();
  function mathJaxReady() {
    // The MathJax script loads async; until then window.MathJax is only the config object.
    return new Promise((resolve) => {
      let tries = 0;
      (function poll() {
        const mathJax = typeof globalThis !== "undefined" ? globalThis.MathJax : undefined;
        if (mathJax && mathJax.startup && mathJax.startup.promise) {
          mathJax.startup.promise.then(() => resolve(mathJax), () => resolve(null));
        } else if (tries++ < 200 && typeof setTimeout === "function") {
          setTimeout(poll, 50);
        } else {
          resolve(null);
        }
      })();
    });
  }

  function typesetSerialized(element, clearFirst) {
    if (!element) return Promise.resolve();
    typesetChain = typesetChain
      .then(mathJaxReady)
      .then((mathJax) => {
        if (!mathJax || !element.isConnected || !mathJax.typesetPromise) return null;
        if (clearFirst && mathJax.typesetClear) mathJax.typesetClear([element]);
        return mathJax.typesetPromise([element]);
      })
      .catch((err) => { console.warn("MathJax typeset failed", err); });
    return typesetChain;
  }

  function typesetTutorElement(element) {
    if (!element) return Promise.resolve();
    normalizeTutorElement(element);
    return typesetSerialized(element, false);
  }

  // Each [data-math-display="answer"|"text"] element holds escaped plain text.
  // It is normalized once (re-render safe) and typeset after it is in the DOM.
  function typesetMathDisplay(root) {
    if (!root || !root.querySelectorAll) return Promise.resolve();
    root.querySelectorAll("[data-math-display]").forEach((element) => {
      if (element.dataset.mathNormalized === "1" || element.children.length) return;
      const text = element.textContent;
      const normalized = element.dataset.mathDisplay === "answer" ? normalizeAnswerText(text) : normalizeQuestionText(text);
      if (normalized !== text) element.textContent = normalized;
      element.dataset.mathNormalized = "1";
    });
    return typesetSerialized(root, true);
  }

  return {
    normalizeMathText, normalizeElement, isPlainTextException, slashFractionsToLatex,
    normalizeTutorText,
    normalizeReferenceText, normalizeTutorElement, typesetTutorElement,
    normalizeAnswerText, normalizeQuestionText, typesetMathDisplay,
  };
}));
