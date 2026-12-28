(function (global) {
    "use strict";
    const ns = "http://www.w3.org/1998/Math/MathML";
    function node(tag, text) {
        const el = document.createElementNS(ns, tag);
        if (text !== undefined) el.textContent = text;
        return el;
    }
    function math(expr) {
        // This authored domain uses linear terms and simple, nonnested fractions.
        // Reject anything outside that grammar rather than presenting a wrong equation.
        if (!/^[0-9xX+\-*/=()\[\]{}\\fracdt\s]+$/.test(expr)) return null;
        const m = node("math"), row = node("mrow");
        const tokens = expr.split(/(\\(?:frac|dfrac|tfrac)\{[^{}]+\}\{[^{}]+\})/g);
        for (const part of tokens) {
            if (!part) continue;
            const f = /^\\(?:frac|dfrac|tfrac)\{([^{}]+)\}\{([^{}]+)\}$/.exec(part);
            if (f) {
                const frac = node("mfrac");
                frac.appendChild(node("mtext", f[1]));
                frac.appendChild(node("mtext", f[2]));
                row.appendChild(frac);
            } else {
                if (/[\\{}]/.test(part)) return null;
                row.appendChild(node("mtext", part));
            }
        }
        m.appendChild(row);
        m.setAttribute("aria-label", expr.replace(/\\(?:frac|dfrac|tfrac)\{([^{}]+)\}\{([^{}]+)\}/g,"($1)/($2)"));
        return m;
    }
    function workbookFunctionFractions(host,payload) {
        if (!host || !payload || !/^junior_kx_wb_(?:2down_(?:21_|ch2_|31_|32_|33_|34_|35_|ch3_|41_|42_|43_|ch4_)|3up_(?:11_|12_|13_|14_|ch1_|21_|22_|ch2_|31_|32_|ch3_)|3down_(?:11_|ch1_|21_|22_|ch2_|31_|ch3_))/.test(String(payload.problem_type_id||""))) return false;
        const text=String(payload.question_text||payload.question||"");
        const re=/\\\((?:\\frac\{(-?\d+)\}\{(\d+)\}|\\sqrt\{(\d+)\})\\\)|(-?\d+)\s*\/\s*(\d+)|√(\d+)/g;
        if (!re.test(text)) return false;
        re.lastIndex=0;
        const container=document.createElement("div");
        container.setAttribute("data-junior-linear-local","1");
        container.style.whiteSpace="pre-wrap";
        let end=0;
        for(const match of text.matchAll(re)){
            container.appendChild(document.createTextNode(text.slice(end,match.index)));
            const m=node("math");
            if(match[3]||match[6]){
                const value=match[3]||match[6],rt=node("msqrt");
                rt.appendChild(node("mn",value));m.appendChild(rt);
                m.setAttribute("aria-label","√"+value);
            }else{
                const a=match[1]||match[4],b=match[2]||match[5],frac=node("mfrac");
                frac.appendChild(node("mn",a));frac.appendChild(node("mn",b));
                m.appendChild(frac);m.setAttribute("aria-label",a+"/"+b);
            }
            m.style.verticalAlign="middle";container.appendChild(m);
            end=match.index+match[0].length;
        }
        container.appendChild(document.createTextNode(text.slice(end)));
        host.replaceChildren(container);
        return true;
    }
    function render(host, payload) {
        if (workbookFunctionFractions(host,payload)) return true;
        if (!host || !payload || payload.problem_type_id !== "junior_kx_32_src28" ||
            !String(payload.skill_id || "").startsWith("jh_")) return false;
        const lines = String(payload.question_text || "").split(/\r?\n/);
        if (lines.length !== 7) return false;
        const container = document.createElement("div");
        container.setAttribute("data-junior-linear-local","1");
        const heading = document.createElement("p");
        heading.textContent = lines[0];
        container.appendChild(heading);
        const list=document.createElement("div");
        list.setAttribute("role","list");
        list.style.cssText="margin:0;display:grid;gap:.4em;overflow:visible";
        for (let i=1;i<=6;i++) {
            const match = /^\((\d)\)\s*\\\((.*?)\\\)$/.exec(lines[i]);
            if (!match || Number(match[1])!==i) return false;
            const eq = math(match[2]);
            if (!eq) return false;
            const li=document.createElement("div");
            li.setAttribute("role","listitem");
            li.style.cssText="display:flex;align-items:center;gap:.4em;min-width:0;overflow:visible;min-height:1.8em";
            const label=document.createElement("span");
            label.textContent="("+i+")";
            label.style.cssText="flex:none;white-space:nowrap";
            eq.style.cssText="display:inline-block;overflow:visible;max-width:100%;vertical-align:middle";
            li.appendChild(label);
            li.appendChild(eq);
            list.appendChild(li);
        }
        container.appendChild(list);
        host.textContent="";
        host.appendChild(container);
        return true;
    }
    global.JuniorLinearStem={render,math};
})(window);
