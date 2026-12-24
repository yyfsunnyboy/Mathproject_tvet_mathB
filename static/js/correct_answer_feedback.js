(function (global) {
  "use strict";

  function appendText(parent, tag, text, className, mathDisplay) {
    if (text === undefined || text === null || text === "") return null;
    const node = document.createElement(tag);
    if (className) node.className = className;
    node.textContent = String(text);
    if (mathDisplay) node.setAttribute("data-math-display", mathDisplay);
    parent.appendChild(node);
    return node;
  }

  async function typeset(node) {
    if (!node) return;
    const normalizer = global.MathDisplayNormalizer;
    if (normalizer && typeof normalizer.typesetMathDisplay === "function") {
      await normalizer.typesetMathDisplay(node);
      return;
    }
    // Fallback: wait for async MathJax startup. window.MathJax exists as a
    // config object before tex-svg.js finishes loading, so typesetPromise may
    // be missing on first paint (raw \(...\) / \frac visible on iPad Safari).
    const mathJax = await new Promise((resolve) => {
      let tries = 0;
      (function poll() {
        const mj = global.MathJax;
        if (mj && mj.startup && mj.startup.promise) {
          mj.startup.promise.then(() => resolve(mj), () => resolve(null));
        } else if (tries++ < 200) {
          setTimeout(poll, 50);
        } else {
          resolve(mj && mj.typesetPromise ? mj : null);
        }
      })();
    });
    if (!mathJax) return;
    if (typeof mathJax.typesetPromise === "function") {
      await mathJax.typesetPromise([node]);
    } else if (typeof mathJax.typeset === "function") {
      mathJax.typeset([node]);
    }
  }

  function mathText(value) {
    const text = String(value == null ? "" : value);
    if (global.MathDisplayNormalizer && typeof global.MathDisplayNormalizer.normalizeAnswerText === "function") {
      return global.MathDisplayNormalizer.normalizeAnswerText(text);
    }
    if (global.MathDisplayNormalizer && typeof global.MathDisplayNormalizer.normalizeMathText === "function") {
      return global.MathDisplayNormalizer.normalizeMathText(text, { mathContext: true });
    }
    const alreadyDelimited = /(?:\\\(|\\\[|\$\$|\$)/.test(text);
    return !alreadyDelimited && /\\(?:frac|dfrac|tfrac|sqrt|pi|theta|sin|cos|tan|overline|vec)\b/.test(text)
      ? `\\(${text}\\)`
      : text;
  }

  function itemLabel(item, index) {
    const raw = item.label || item.key || "";
    const renderer = global.MultipartFieldRenderer;
    return renderer && typeof renderer.studentLabel === "function" ? renderer.studentLabel(raw, index) : raw;
  }

  // Only rewrites the grader's per-part summary when it matches the structured
  // per_part_results exactly; any other message is shown verbatim.
  function studentGradingMessage(data, message) {
    const rows = data ? data.per_part_results : undefined;
    if (!Array.isArray(rows) || !rows.length || typeof message !== "string") return message;
    // Single-field contracts must not rewrite into a multipart error template.
    if (rows.length <= 1) return message;
    const header = "部分小題答錯。";
    const lineFor = (row, label) => `${label}：${row && row.correct ? "正確" : "錯誤"}`;
    const rawLabel = (row) => String((row && (row.label || row.key)) || "").trim();
    const original = [header, ...rows.map((row) => lineFor(row, rawLabel(row)))].join("\n");
    if (message !== original) return message;
    return [header, ...rows.map((row, index) => lineFor(row, itemLabel({ label: rawLabel(row) }, index)))].join("\n");
  }

  function appendDisplay(root, display) {
    if (!display || typeof display !== "object") return false;
    appendText(root, "div", "正確答案：", "correct-answer-title");
    if (display.answer_type === "single_choice" && !Array.isArray(display.items)) {
      appendText(
        root,
        "div",
        `${display.label || "正確選項"}：${mathText(display.option_text || "")}`,
        "correct-answer-value",
        "answer"
      );
    } else if (Array.isArray(display.items)) {
      const list = document.createElement("dl");
      list.className = "correct-answer-items";
      display.items.forEach((item, index) => {
        appendText(list, "dt", itemLabel(item, index), "correct-answer-item-label");
        appendText(list, "dd", mathText(item.value), "correct-answer-item-value", "answer");
      });
      root.appendChild(list);
    } else if (display.answer_type === "drawing") {
      [["參考", display.reference], ["評分準則", display.rubric]].forEach(([label, value]) => {
        if (!value) return;
        if (typeof value !== "object") {
          appendText(root, "div", `${label}：${value}`, "correct-answer-reference");
          return;
        }
        const list = document.createElement("dl");
        Object.entries(value).forEach(([key, item]) => {
          appendText(list, "dt", key, "correct-answer-item-label");
          appendText(list, "dd", Array.isArray(item) ? item.join("、") : item, "correct-answer-item-value");
        });
        root.appendChild(list);
      });
    } else {
      appendText(root, "div", mathText(display.value), "correct-answer-value", "answer");
    }
    return true;
  }

  function appendWorkedSyntheticDivision(root, worked, showTitle = true) {
    if (!worked || worked.kind !== "synthetic_division" || !Array.isArray(worked.rows) ||
        worked.rows.length !== 3 || !Array.isArray(worked.rows[0]) ||
        !worked.rows.every(row => Array.isArray(row) && row.length === worked.rows[0].length)) return;
    const section = document.createElement("section");
    section.className = "worked-synthetic-division";
    if (showTitle) appendText(section, "div", "參考解法", "correct-answer-title");
    (Array.isArray(worked.steps) ? worked.steps : []).forEach(step => {
      appendText(section, "p", mathText(step), "worked-synthetic-step", "answer");
    });
    const scroll = document.createElement("div");
    scroll.className = "worked-synthetic-scroll";
    scroll.tabIndex = 0;
    scroll.setAttribute("role", "region");
    scroll.setAttribute("aria-label", "綜合除法表格，可左右捲動");
    scroll.style.cssText = "max-width:100%;overflow-x:auto";
    const table = document.createElement("table");
    table.style.cssText = "width:max-content;min-width:100%;border-collapse:collapse;text-align:center";
    appendText(table, "caption", `綜合除法（代入 ${worked.root}）`, "worked-synthetic-caption");
    const tbody = document.createElement("tbody");
    ["被除式係數", "乘積", "商式係數與餘數"].forEach((label, rowIndex) => {
      const row = document.createElement("tr");
      const th = appendText(row, "th", label);
      th.scope = "row";
      th.style.cssText = "padding:.25rem .5rem;white-space:nowrap;border-right:1px solid currentColor";
      if (rowIndex === 2) row.style.borderTop = "1px solid currentColor";
      worked.rows[rowIndex].forEach((value, colIndex) => {
        const cell = document.createElement("td");
        if (rowIndex !== 1 || colIndex !== 0) cell.textContent = String(value);
        cell.style.cssText = "padding:.25rem .5rem;white-space:nowrap";
        row.appendChild(cell);
      });
      tbody.appendChild(row);
    });
    table.appendChild(tbody);
    scroll.appendChild(table);
    section.appendChild(scroll);
    root.appendChild(section);
  }

  function appendWorkedB1RemainderFactor(root, data) {
    if (!data || typeof data.correct !== "boolean" || data.graded === false ||
        data.invalid_input || data.system_error || data.status === "parse_error" ||
        data.status === "system_error") return;
    const worked = data.worked_solution;
    if (!worked || worked.kind !== "b1_remainder_factor" || !Array.isArray(worked.steps)) return;
    const steps = worked.steps.filter(step => typeof step === "string" && step.trim());
    if (!steps.length) return;
    const section = document.createElement("section");
    section.className = "worked-b1-remainder-factor";
    appendText(section, "div", "參考解法", "correct-answer-title");
    if (typeof worked.diagnostic === "string" && worked.diagnostic.trim()) {
      appendText(section, "p", mathText(worked.diagnostic), "worked-b1-diagnostic", "answer");
    }
    const sequence = document.createElement("ol");
    steps.forEach(step => appendText(sequence, "li", mathText(step), "worked-b1-step", "answer"));
    section.appendChild(sequence);
    if (worked.table && typeof worked.table === "object") {
      appendWorkedSyntheticDivision(section, {...worked.table, kind: "synthetic_division"}, false);
    }
    root.appendChild(section);
  }

  async function render(target, data, message) {
    if (!target) return;
    target.textContent = "";
    const shown = message || (data && data.message) || (data && data.result) || (data && data.correct ? "正確！" : "錯誤");
    appendText(target, "div", studentGradingMessage(data, shown), "grading-message");
    if (data && data.required_form_feedback) {
      appendText(target, "div", data.required_form_feedback, "required-form-feedback");
      if (data.required_form_hint) appendText(target, "div", `格式要求：${data.required_form_hint}`, "required-form-hint");
      if (data.correct_answer_display) appendText(target, "div", "正確答案格式：", "correct-answer-format-title");
    }
    appendDisplay(target, data ? data.correct_answer_display : undefined);
    if (data && data.correct === true) appendWorkedSyntheticDivision(target, data.worked_solution);
    appendWorkedB1RemainderFactor(target, data);
    await typeset(target);
  }


  // A verdict and retry must not wait for an external math service. The
  // isolated host belongs to this submission only; a late render from an
  // earlier answer must never overwrite the next answer's feedback.
  function readableMathFallback(text) {
    return String(text)
      .replace(/\\\(|\\\)|\\\[|\\\]/g, "")
      .replace(/\\(?:dfrac|tfrac|frac)\{([^{}]+)\}\{([^{}]+)\}/g, "($1)/($2)")
      .replace(/\\sqrt\{([^{}]+)\}/g, "√($1)")
      .replace(/\\(?:left|right)\b/g, "")
      .replace(/\\times\b/g, "×").replace(/\\div\b/g, "÷")
      .replace(/\\cdot\b/g, "·").replace(/\\pi\b/g, "π")
      .replace(/\\leq?\b/g, "≤").replace(/\\geq?\b/g, "≥")
      .replace(/\\neq\b/g, "≠");
  }

  function renderNonBlocking(target, data, message) {
    if (!target) return;
    target.textContent = "";
    const host = document.createElement("div");
    target.appendChild(host);
    function fallback() {
      if (!host.isConnected || !host.querySelectorAll) return;
      host.querySelectorAll("[data-math-display]").forEach((node) => {
        if (node.children.length === 0) node.textContent = readableMathFallback(node.textContent);
      });
    }
    const timer = setTimeout(fallback, 1200);
    Promise.resolve(render(host, data, message)).then(() => {
      clearTimeout(timer);
      // Missing MathJax can resolve without actually rendering the text.
      fallback();
    }, (err) => {
      clearTimeout(timer);
      fallback();
      console.warn("Math feedback typesetting unavailable:", err);
    });
  }

  global.CorrectAnswerFeedback = { render, renderNonBlocking, readableMathFallback, appendDisplay, typeset, studentGradingMessage };
})(window);
