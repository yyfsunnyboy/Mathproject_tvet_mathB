/**
 * Shared multipart answer controls.
 * The practice page and the live-presentation DOM gate both call this module,
 * so a field count is the number of real input/select controls, not payload parts.
 */
(function (root, factory) {
    const api = factory();
    if (typeof module === "object" && module.exports) {
        module.exports = api;
    }
    if (root) {
        root.MultipartFieldRenderer = api;
    }
}(typeof globalThis !== "undefined" ? globalThis : this, function () {
    "use strict";

    function resolveFields(payload) {
        const cq = payload || {};
        const contract = cq.answer_contract || {};
        const parts = Array.isArray(contract.parts) ? contract.parts : [];
        // These two symbolic remainder fields use the exact-text grader for f(c),
        // but they are math input, not prose. Keep the grading contract intact.
        const symbolicRemainder = cq.skill_id === "vh_數學B1_RemainderTheorem"
            && cq.problem_type_id === "remainder_theorem_state_symbolic";
        const fromParts = parts
            .filter((part) => part && (part.key || part.field_key))
            .map((part, index) => ({
                key: String(part.key || part.field_key),
                field_key: String(part.key || part.field_key),
                label: String(part.display_label || part.label || part.prompt || part.key || part.field_key || `欄位 ${index + 1}`),
                prompt: String(part.display_label || part.label || part.prompt || part.key || part.field_key || `欄位 ${index + 1}`),
                group_label: String(part.group_label || ""),
                input_type: symbolicRemainder && /^(?:part_1|part_2)$/.test(String(part.key || part.field_key))
                    && !part.input_type ? "math_expression" : String(part.input_type || "text"),
                canvas: part.canvas && typeof part.canvas === "object" ? part.canvas : null,
                choices: Array.isArray(part.choices) ? part.choices : [],
                checker: String(part.checker || part.checker_key || ""),
                ...(/^junior_kx_2up_4[123]_src\d{2}$/.test(String(cq.problem_type_id || "")) ? {
                    mode: String(part.mode || ""), required_form: String(part.required_form || "")
                } : {}),
                expected_answer: part.expected_answer == null ? "" : String(part.expected_answer),
                answer_order: part.answer_order == null ? index : part.answer_order,
                ...(/^m4a_u(?:09|10)_/.test(String(cq.problem_type_id || "")) ? {
                    role: part.role || "",
                    matrix_group: part.matrix_group || "",
                    matrix_label: part.matrix_label || "",
                    matrix_rows: part.matrix_rows,
                    matrix_cols: part.matrix_cols,
                    matrix_row: part.matrix_row,
                    matrix_col: part.matrix_col,
                    availability_group: part.availability_group || "",
                    hidden_when_unavailable: part.hidden_when_unavailable === true,
                } : {}),
            }));
        if (fromParts.length > 0) return fromParts;
        const subqs = Array.isArray(cq.subquestions) ? cq.subquestions : [];
        return subqs
            .filter((sq) => sq && (sq.field_key || sq.key || sq.part))
            .map((sq, index) => ({
                key: String(sq.field_key || sq.key || sq.part || `part_${index + 1}`),
                field_key: String(sq.field_key || sq.key || sq.part || `part_${index + 1}`),
                label: String(sq.prompt || sq.label || sq.part || `欄位 ${index + 1}`),
                prompt: String(sq.prompt || sq.label || sq.part || `欄位 ${index + 1}`),
                answer_order: sq.answer_order == null ? index : sq.answer_order,
                input_type: "text",
                choices: [],
                checker: String(sq.checker || ""),
                expected_answer: sq.expected_answer == null ? "" : String(sq.expected_answer),
                group_label: "",
            }));
    }

    function buildGroups(payload, subqs) {
        const ui = (payload && payload.ui_contract)
            || ((payload && payload.answer_contract && payload.answer_contract.ui_contract) || {});
        const normalizeGroupMarker = (raw) => {
            const text = String(raw || "").trim();
            if (!text) return "";
            const generic = genericPartMarker(text);
            return generic ? `(${Number(generic[1])})` : text;
        };
        if (Array.isArray(ui.field_groups) && ui.field_groups.length > 0) {
            return ui.field_groups.map((group) => {
                const fields = (group.fields || [])
                    .map((fieldKey) => subqs.find((sq) => String(sq.field_key || sq.key || "") === String(fieldKey)))
                    .filter(Boolean);
                return {
                    label: normalizeGroupMarker(group.group_label || group.label || ""),
                    fields,
                };
            }).filter((group) => group.fields.length > 0);
        }
        const byPart = new Map();
        subqs.forEach((sq) => {
            const partKey = normalizeGroupMarker(String(sq.group_label || sq.part || "").trim());
            if (!partKey) {
                if (!byPart.has("")) byPart.set("", []);
                byPart.get("").push(sq);
                return;
            }
            if (!byPart.has(partKey)) byPart.set(partKey, []);
            byPart.get(partKey).push(sq);
        });
        const named = Array.from(byPart.entries()).filter(([label]) => label);
        if (named.length > 1 || (named.length === 1 && named[0][1].length > 1)) {
            // Fields without a group label, such as the area of the scaled square,
            // still belong to the answer and must keep their own input.
            return Array.from(byPart.entries()).map(([label, fields]) => ({ label, fields }));
        }
        return [{ label: "", fields: subqs }];
    }

    // Positional names such as part_1 / Part 1 / 欄位 1 / 第（1）小題 carry no
    // meaning for students; they are shown as (1).  Semantic labels pass through.
    const GENERIC_PART_LABEL = /^(?:part|欄位|小題|第)?[\s_-]*\(?\s*(\d{1,2})\s*\)?[\s_-]*(?:小題|題)?$/i;
    const SIGNED_PART_LABEL = /^part[\s_\-]*(\d{1,2})[\s_\-]+(pos|neg)$/i;

    function genericPartMarker(text) {
        return String(text || "").trim().normalize("NFKC").match(GENERIC_PART_LABEL);
    }

    function studentLabel(text, fallbackIndex) {
        const raw = String(text == null ? "" : text).trim();
        if (!raw) return `(${fallbackIndex + 1})`;
        const generic = genericPartMarker(raw);
        if (generic) return `(${Number(generic[1])})`;
        const signed = raw.match(SIGNED_PART_LABEL);
        if (signed) return `(${Number(signed[1])}) ${signed[2].toLowerCase() === "pos" ? "正" : "負"}`;
        return raw;
    }

    function figureSlotDisplayLabel(part, fallbackIndex) {
        const key = String((part && (part.key || part.field_key)) || "");
        const fig = key.match(/^fig(\d+)$/i);
        if (fig) {
            const marks = "①②③④⑤⑥⑦⑧⑨⑩";
            const index = Number(fig[1]);
            return marks[index - 1] || `圖${index}`;
        }
        const cmp = key.match(/^cmp(\d+)$/i);
        if (cmp) {
            const marks = "①②③④⑤⑥⑦⑧⑨⑩";
            const index = Number(cmp[1]);
            return `圖${marks[index - 1] || index}`;
        }
        return studentLabel(
            (part && (part.display_label || part.math_label || part.label || part.prompt)) || key,
            fallbackIndex
        );
    }

    function controlKind(part) {
        const checker = String((part && (part.checker || part.checker_key)) || "").toLowerCase();
        if (part?.input_type === "percent") return "text";
        if (part?.input_type === "math_expression") return "expression";
        if (["text_checker", "text_short_checker", "event_text"].includes(checker)) return "text";
        const expected = String((part && part.expected_answer) || "");
        if (checker.includes("inequality") || /[<>≤≥]|\\le|\\ge/.test(expected)) return "inequality";
        if (expected.includes("=") && /[xyk]/i.test(expected)) return "equation";
        if (/sqrt|\\sqrt|√/.test(expected)) return "radical";
        if (expected.includes("/")) return "fraction";
        if (/^\s*\(?\s*[+-]?\d+(?:\.\d+)?\s*,\s*[+-]?\d+(?:\.\d+)?\s*\)?\s*$/.test(expected)) return "coordinate";
        if (checker.includes("integer") || /^[+-]?\d+$/.test(expected.replace(/\s/g, ""))) return "numeric";
        if (/[\u4e00-\u9fff]/.test(expected)) return "text";
        return "expression";
    }

    function controlKindFromPayload(payload) {
        const contract = (payload && payload.answer_contract) || {};
        const parts = Array.isArray(contract.parts) ? contract.parts : [];
        if (parts.length === 1) return controlKind(parts[0]);
        const semantic = contract.semantic_answer;
        const text = typeof semantic === "string"
            ? semantic
            : String((payload && (payload.display_answer || payload.correct_answer)) || "");
        if (/^[A-D]$/.test(text)) return "expression";
        return controlKind({
            checker: (payload && payload.checker) || contract.checker || "",
            expected_answer: text,
        });
    }

    function applyControlKind(node, kind) {
        if (!node || !node.classList) return;
        ["numeric", "coordinate", "fraction", "expression", "equation", "inequality", "radical", "text"].forEach((name) => {
            node.classList.remove("control-" + name);
        });
        node.classList.add("control-" + (kind || "expression"));
    }

    // Independent drawing canvas for a part (answer_contract part with input_type "canvas").
    // Grid/axes are a non-interactive background; the answer value is a JSON string
    // {composite, strokes} kept in a hidden .multi-part-input so collectMultiPartAnswers() is unchanged.
    // Exact junior line construction: select two distinct integer grid points.
    // The submitted value is a pair of exact coordinates, not an AI image.
    function createExactLineControl(part,index) {
        const fieldKey=String(part.key || part.field_key || `part_${index+1}`);
        const view=part.canvas.axis_range;
        const lo=Number(view.x_min),hi=Number(view.x_max),bottom=Number(view.y_min),top=Number(view.y_max);
        const halfY=part.canvas.junior_half_y===true,yStep=halfY?0.5:1;
        const valid=(!halfY||top-bottom<=16)&&[lo,hi,bottom,top].every(Number.isInteger) && lo<hi && bottom<top && hi-lo<=24 && top-bottom<=24;
        if(!valid) throw new Error("Invalid exact line grid");
        const wrap=document.createElement("div");wrap.className="multi-part-canvas-wrap junior-exact-line";
        wrap.style.cssText="width:100%;max-width:330px;margin:auto;display:flex;flex-direction:column;align-items:center;";
        const hidden=document.createElement("input");hidden.type="hidden";hidden.id=`multi-part-input-${fieldKey}`;
        hidden.className="multi-part-input";hidden.dataset.fieldKey=fieldKey;hidden.dataset.partIndex=String(index);
        hidden.dataset.answerOrder=String(part.answer_order==null?index:part.answer_order);
        const NS="http://www.w3.org/2000/svg";
        const svg=document.createElementNS(NS,"svg");svg.setAttribute("viewBox","0 0 320 320");
        svg.setAttribute("role","application");svg.setAttribute("aria-label","坐標平面：點選兩個不同格點畫出直線；也可用方向鍵移動，Enter 選取");
        svg.setAttribute("tabindex","0");svg.style.cssText="display:block;width:100%;max-width:320px;touch-action:manipulation;background:#fff;border:1px solid #cbd5e1;border-radius:8px;";
        const scale=Math.min(272/(hi-lo),272/(top-bottom)),left=(320-(hi-lo)*scale)/2,upper=(320-(top-bottom)*scale)/2;
        const X=x=>left+(x-lo)*scale,Y=y=>upper+(top-y)*scale;
        const add=(type,attrs,parent=svg)=>{const n=document.createElementNS(NS,type);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,String(v)));parent.appendChild(n);return n;};
        for(let x=lo;x<=hi;x++){
            add("line",{x1:X(x),x2:X(x),y1:Y(bottom),y2:Y(top),stroke:x===0?"#475569":"#d4e2e9","stroke-width":x===0?1.6:.7});
            if(x!==0&&(x===lo||x===hi||scale>=17||x%2===0)){
                const t=add("text",{x:X(x),y:(halfY?Y(bottom):Y(Math.max(bottom,Math.min(top,0))))+12,"font-size":10,"text-anchor":"middle",fill:"#475569"});t.textContent=x;
            }
        }
        for(let y=bottom;y<=top;y+=yStep){
            add("line",{x1:X(lo),x2:X(hi),y1:Y(y),y2:Y(y),stroke:y===0?"#475569":Number.isInteger(y)?"#d4e2e9":"#e7eff5","stroke-width":y===0?1.6:.7});
            if(y!==0&&Number.isInteger(y)&&(y===bottom||y===top||scale>=17||y%2===0)){
                const t=add("text",{x:X(Math.max(lo,Math.min(hi,0)))-5,y:Y(y)+3,"font-size":10,"text-anchor":"end",fill:"#475569"});t.textContent=y;
            }
        }
        if(lo<=0&&hi>=0&&bottom<=0&&top>=0){const t=add("text",{x:X(0)-5,y:Y(0)+12,"font-size":10,"text-anchor":"end",fill:"#475569"});t.textContent="0";}
        const tx=add("text",{x:X(hi)+10,y:Y(Math.max(bottom,Math.min(top,0)))-5,"font-size":13,fill:"#334155"});tx.textContent="x";
        const ty=add("text",{x:X(Math.max(lo,Math.min(hi,0)))+6,y:Y(top)-9,"font-size":13,fill:"#334155"});ty.textContent="y";
        const layer=add("g",{"aria-hidden":"true","pointer-events":"none"});let selected=[],cursor=[Math.max(lo,Math.min(hi,0)),Math.max(bottom,Math.min(top,0))],keyboard=false;
        const status=document.createElement("div");status.style.cssText="font-size:14px;min-height:24px;color:#334155;text-align:center;";status.setAttribute("aria-live","polite");
        const clear=document.createElement("button");clear.type="button";clear.className="multi-part-canvas-clear";clear.textContent="清除重畫";
        function draw(){
            layer.replaceChildren();
            if(selected.length===2){
                const [a,b]=selected,dx=b[0]-a[0],dy=b[1]-a[1],hits=[];
                for(const x of [lo,hi])if(dx!==0){const y=a[1]+(x-a[0])*dy/dx;if(y>=bottom-1e-8&&y<=top+1e-8)hits.push([x,y]);}
                for(const y of [bottom,top])if(dy!==0){const x=a[0]+(y-a[1])*dx/dy;if(x>=lo-1e-8&&x<=hi+1e-8)hits.push([x,y]);}
                hits.sort((p,q)=>p[0]-q[0]||p[1]-q[1]);
                if(hits.length>=2){const a=hits[0],b=hits[hits.length-1];add("line",{x1:X(a[0]),y1:Y(a[1]),x2:X(b[0]),y2:Y(b[1]),stroke:"#2563eb","stroke-width":2.5},layer);}
            }
            for(const p of selected)add("circle",{cx:X(p[0]),cy:Y(p[1]),r:4.5,fill:"#2563eb",stroke:"#fff","stroke-width":1},layer);
            if(keyboard)add("circle",{cx:X(cursor[0]),cy:Y(cursor[1]),r:6,fill:"none",stroke:"#b45309","stroke-width":2},layer);
            hidden.value=selected.length===2?selected.map(p=>`(${p[0]},${p[1]})`).join(","):"";
            status.textContent=(selected.length===0?"請點選第一個格點":selected.length===1?`已選 (${selected[0].join(",")})，再選另一點`:`已繪線：${hidden.value}`)+(keyboard?`；游標 (${cursor.join(",")})`:"");
            hidden.dispatchEvent(new Event("input",{bubbles:true}));hidden.dispatchEvent(new Event("change",{bubbles:true}));
        }
        function choose(p){
            if(hidden.disabled)return;
            if(selected.length===2)selected=[];
            if(selected.length===1&&selected[0][0]===p[0]&&selected[0][1]===p[1]){status.textContent="請選不同的第二個格點";return;}
            selected.push(p.slice());draw();
        }
        svg.addEventListener("click",ev=>{
            if(hidden.disabled)return;const rect=svg.getBoundingClientRect();
            const ix=Math.round(lo+(320*(ev.clientX-rect.left)/rect.width-left)/scale);
            const iy=Math.round((top-(320*(ev.clientY-rect.top)/rect.height-upper)/scale)/yStep)*yStep;
            if(ix<lo||ix>hi||iy<bottom||iy>top)return;
            keyboard=false;cursor=[ix,iy];choose(cursor);
        });
        svg.addEventListener("keydown",ev=>{
            const map={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,yStep],ArrowDown:[0,-yStep]};
            if(map[ev.key]){ev.preventDefault();keyboard=true;cursor=[Math.max(lo,Math.min(hi,cursor[0]+map[ev.key][0])),Math.max(bottom,Math.min(top,cursor[1]+map[ev.key][1]))];draw();}
            else if(ev.key==="Enter"||ev.key===" "){ev.preventDefault();choose(cursor);}
        });
        clear.addEventListener("click",()=>{if(!hidden.disabled){selected=[];draw();}});
        if(halfY){const guide=document.createElement("div");guide.textContent="x 軸每格 1，y 軸每半格 0.5，請點選直線上的兩個不同點。";guide.style.cssText="font-size:14px;line-height:1.4;padding:4px 0;";wrap.append(guide);}
        wrap.append(svg,status,clear,hidden);draw();return wrap;
    }

    // Exact, accessible histogram or frequency polygon construction.
    // The public chart spec contains the groups and scale only; each height
    // is selected by the student, rendered immediately and graded as an integer.
    function createWorkbookChartControl(part,index) {
        const spec=part.canvas.junior_workbook_chart;
        const labels=spec.labels.map(String), top=Number(spec.ymax), kind=spec.kind;
        const percent=spec.percent_mode===true, tick=percent?Number(spec.tick_step):1;
        if(labels.length<2||labels.length>10||!Number.isInteger(top)||top<1||top>(percent?100:30)||!["histogram","polygon"].includes(kind)|| (percent&&(kind!=="polygon"||!Number.isInteger(tick)||tick<5||tick>20||top%tick!==0)))throw new Error("Invalid workbook chart");
        const key=String(part.key||part.field_key||("part_"+(index+1)));
        const wrapper=document.createElement("div");wrapper.className="multi-part-canvas-wrap junior-workbook-chart";
        wrapper.style.cssText="width:100%;max-width:420px;margin:auto;display:flex;flex-direction:column;gap:8px;";
        const hidden=document.createElement("input");hidden.type="hidden";hidden.id="multi-part-input-"+key;hidden.className="multi-part-input";
        hidden.dataset.fieldKey=key;hidden.dataset.partIndex=String(index);hidden.dataset.answerOrder=String(part.answer_order??index);
        const NS="http://www.w3.org/2000/svg", W=340,H=292,l=percent?42:34,r=percent?320:332,t=28,b=246,slot=(r-l)/labels.length;
        const X=i=>percent?l+i*(r-l)/(labels.length-1):l+(i+.5)*slot,Y=v=>b-(b-t)*v/top;
        const svg=document.createElementNS(NS,"svg");svg.setAttribute("viewBox","0 0 "+W+" "+H);svg.setAttribute("role","img");
        svg.setAttribute("aria-label",(kind==="histogram"?"直方圖":"次數分配折線圖")+"作圖區");
        svg.style.cssText="display:block;width:100%;touch-action:manipulation;background:white;border:1px solid #cbd5e1;border-radius:8px";
        const add=(tag,attrs,parent=svg)=>{const e=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,String(v)));parent.appendChild(e);return e;};
        function txt(x,y,str,anchor="middle",size=12,parent=svg){const e=add("text",{x,y,"font-size":size,"text-anchor":anchor,fill:"#334155"},parent);e.textContent=String(str);return e;}
        txt(l,14,spec.ylabel||"人數","start",12);
        for(let v=0;v<=top;v+=tick){add("line",{x1:l,x2:r,y1:Y(v),y2:Y(v),stroke:v===0?"#334155":"#d9e4eb","stroke-width":v===0?1.7:.6});if(percent||v===0||v===top||top<=12||v%2===0)txt(l-5,Y(v)+4,v,"end",11);}
        add("line",{x1:l,x2:l,y1:t,y2:b,stroke:"#334155","stroke-width":1.7});
        labels.forEach((lab,i)=>{add("line",{x1:percent?X(i):l+i*slot,x2:percent?X(i):l+i*slot,y1:t,y2:b,stroke:"#d9e4eb","stroke-width":.6});txt(X(i),b+16,lab);});
        txt((l+r)/2,H-5,spec.xlabel||"組別");
        const layer=add("g",{"aria-hidden":"true","pointer-events":"none"}),inputs=[],values=labels.map(()=>null);
        const guide=document.createElement("div");guide.style.cssText="font-size:14px;color:#334155";
        guide.textContent=percent?"點選各點高度，或在下方直接填入百分比整數。":"點選各組高度，或在下方直接填入次數。";
        const cells=document.createElement("div");cells.style.cssText="display:grid;grid-template-columns:repeat("+labels.length+",minmax(0,1fr));gap:3px;";
        labels.forEach((lab,i)=>{const box=document.createElement("label");box.style.cssText="display:flex;flex-direction:column;text-align:center;font-size:13px;min-width:0;gap:3px;";box.textContent=lab;
            const e=document.createElement("input");e.type="number";e.min="0";e.max=String(top);e.step="1";e.inputMode="numeric";e.placeholder="?";e.style.cssText="min-width:0;width:100%;height:38px;text-align:center;font-size:16px;";
            e.setAttribute("aria-label",lab+(percent?"百分比":"次數"));e.dataset.chartIndex=String(i);inputs.push(e);box.append(e);cells.append(box);
            e.addEventListener("input",()=>{if(hidden.disabled)return;const n=e.value===""?null:Number(e.value);values[i]=Number.isInteger(n)&&n>=0&&n<=top?n:null;draw();});
        });
        const status=document.createElement("small");status.setAttribute("aria-live","polite");status.style.cssText="color:#334155;text-align:center;";
        function draw(){layer.replaceChildren();
            if(kind==="histogram"){values.forEach((v,i)=>{if(v===null)return;add("rect",{x:l+i*slot,y:Y(v),width:slot,height:b-Y(v),fill:"#93c5fd",stroke:"#1d4ed8","stroke-width":1.2},layer);txt(X(i),Y(v)-5,v,"middle",11,layer);});}
            else {for(let i=1;i<values.length;i++)if(values[i-1]!==null&&values[i]!==null)add("line",{x1:X(i-1),y1:Y(values[i-1]),x2:X(i),y2:Y(values[i]),stroke:"#1d4ed8","stroke-width":2.2},layer);
                values.forEach((v,i)=>{if(v===null)return;add("circle",{cx:X(i),cy:Y(v),r:4,fill:"#1d4ed8",stroke:"white"},layer);txt(X(i),Y(v)-7,v,"middle",11,layer);});}
            hidden.value=values.every(v=>v!==null)?values.join(","):"";status.textContent=values.filter(v=>v!==null).length+"/"+labels.length+" 組";
            hidden.dispatchEvent(new Event("input",{bubbles:true}));hidden.dispatchEvent(new Event("change",{bubbles:true}));
        }
        svg.addEventListener("click",ev=>{if(hidden.disabled)return;const rect=svg.getBoundingClientRect(),px=(ev.clientX-rect.left)*W/rect.width,py=(ev.clientY-rect.top)*H/rect.height;
            if(px<l-(percent?8:0)||px>(percent?r+8:r-0.001)||py<t-3||py>b+3)return;const i=percent?Math.min(labels.length-1,Math.max(0,Math.round((px-l)*(labels.length-1)/(r-l)))):Math.floor((px-l)/slot),v=Math.min(top,Math.max(0,Math.round((b-py)*top/(b-t))));values[i]=v;inputs[i].value=String(v);draw();});
        const clear=document.createElement("button");clear.type="button";clear.className="multi-part-canvas-clear";clear.textContent="清除重畫";clear.addEventListener("click",()=>{if(hidden.disabled)return;values.fill(null);inputs.forEach(e=>e.value="");draw();});
        wrapper.append(guide,svg,cells,status,clear,hidden);draw();return wrapper;
    }

    // Exact semantic geometry creation: click named points, grid vertices,
    // or occupied projection cells. Scores are geometric identities, not pixels.
    function createWorkbookGeometryControl(part,index) {
        const spec=part.canvas.junior_workbook_geometry,mode=spec.mode;
        const key=String(part.key||part.field_key||("part_"+(index+1)));
        const wrap=document.createElement("div");wrap.className="multi-part-canvas-wrap junior-workbook-geometry";wrap.style.cssText="width:100%;max-width:360px;margin:auto;display:flex;flex-direction:column;gap:8px;";
        const hidden=document.createElement("input");hidden.type="hidden";hidden.id="multi-part-input-"+key;hidden.className="multi-part-input";hidden.dataset.fieldKey=key;hidden.dataset.partIndex=String(index);hidden.dataset.answerOrder=String(part.answer_order??index);
        const NS="http://www.w3.org/2000/svg",W=320,H=320,P=25,span=270;
        const svg=document.createElementNS(NS,"svg");svg.setAttribute("viewBox","0 0 320 320");svg.setAttribute("role","group");svg.setAttribute("aria-label","幾何作圖");svg.style.cssText="width:100%;display:block;background:white;border:1px solid #cbd5e1;border-radius:8px;touch-action:manipulation;";
        const add=(tag,attrs,parent=svg)=>{const n=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,String(v)));parent.append(n);return n;};
        const label=(x,y,t,parent=svg)=>{const e=add("text",{x,y,"font-size":13,fill:"#1e293b","text-anchor":"middle"},parent);e.textContent=t;};
        let selected=[], X,Y,coord;
        if(mode==="grid_fill"){
            const cols=Number(spec.width),rows=Number(spec.height);if(![cols,rows].every(v=>Number.isInteger(v)&&v>=2&&v<=6))throw new Error("Invalid grid");
            const size=span/Math.max(cols,rows),left=(W-cols*size)/2,bottom=(H+rows*size)/2;
            X=x=>left+(x+.5)*size;Y=y=>bottom-(y+.5)*size;
            for(let x=0;x<cols;x++)for(let y=0;y<rows;y++){
                const box=add("rect",{x:X(x)-size/2,y:Y(y)-size/2,width:size,height:size,fill:"#fff",stroke:"#64748b","stroke-width":1.5,tabindex:0,role:"button","data-cell":x+","+y,"aria-label":(y+1)+" 排 "+(x+1)+" 欄"});
                const click=()=>{if(hidden.disabled)return;const found=selected.findIndex(p=>p[0]===x&&p[1]===y);if(found>=0){selected.splice(found,1);box.setAttribute("fill","#fff");box.setAttribute("aria-pressed","false");}else{selected.push([x,y]);box.setAttribute("fill","#60a5fa");box.setAttribute("aria-pressed","true");}draw();};
                box.addEventListener("click",click);box.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();click();}});
            }
        }else{
            const lo=Number(spec.x_min),hi=Number(spec.x_max),bot=Number(spec.y_min),top=Number(spec.y_max);
            if(![lo,hi,bot,top].every(Number.isInteger)||hi<=lo||top<=bot||hi-lo>16||top-bot>16)throw new Error("Invalid geometry bounds");
            const scale=span/Math.max(hi-lo,top-bot),left=(W-(hi-lo)*scale)/2,upper=(H-(top-bot)*scale)/2;
            X=x=>left+(x-lo)*scale;Y=y=>upper+(top-y)*scale;
            if(mode==="grid_path"){
                for(let x=lo;x<=hi;x++)add("line",{x1:X(x),x2:X(x),y1:Y(bot),y2:Y(top),stroke:"#dbe4ee","stroke-width":1});
                for(let y=bot;y<=top;y++)add("line",{x1:X(lo),x2:X(hi),y1:Y(y),y2:Y(y),stroke:"#dbe4ee","stroke-width":1});
                // Coordinate labels match the actual requested vertices; not freehand pixels.
                add("line",{x1:X(lo),x2:X(hi),y1:Y(0),y2:Y(0),stroke:"#94a3b8","stroke-width":1.3});
                add("line",{x1:X(0),x2:X(0),y1:Y(bot),y2:Y(top),stroke:"#94a3b8","stroke-width":1.3});
                for(let x=lo;x<=hi;x++)if(x!==0)label(X(x),Y(0)+14,String(x));
                for(let y=bot;y<=top;y++)if(y!==0)label(X(0)-12,Y(y)+4,String(y));
                label(X(0)+8,Y(0)+14,"0");label(X(hi)+12,Y(0)+4,"x");label(X(0),Y(top)-8,"y");
                if(spec.axis==="vertical")add("line",{x1:X(0),x2:X(0),y1:Y(bot),y2:Y(top),stroke:"#475569","stroke-width":2,"stroke-dasharray":"6 4"});
                else{const low=Math.max(lo,bot),high=Math.min(hi,top);add("line",{x1:X(low),x2:X(high),y1:Y(low),y2:Y(high),stroke:"#475569","stroke-width":2,"stroke-dasharray":"6 4"});}
                add("polygon",{points:spec.original.map(p=>X(p[0])+","+Y(p[1])).join(" "),fill:"#fde68a","fill-opacity":.6,stroke:"#b45309","stroke-width":2});
                svg.addEventListener("click",ev=>{if(hidden.disabled)return;const rect=svg.getBoundingClientRect(),px=(ev.clientX-rect.left)*W/rect.width,py=(ev.clientY-rect.top)*H/rect.height;
                    const x=Math.round(lo+(px-left)/scale),y=Math.round(top-(py-upper)/scale);if(x>=lo&&x<=hi&&y>=bot&&y<=top)pick([x,y]);});
                coord=p=>p;
            }else{
                const by=new Map(spec.points.map(p=>[p.label,[p.x,p.y]]));coord=p=>by.get(p);
                for(const p of spec.points){const x=X(p.x),y=Y(p.y),c=add("circle",{cx:x,cy:y,r:6,fill:"#334155",stroke:"white","stroke-width":1,tabindex:0,role:"button","data-point":p.label,"aria-label":p.label});
                    const hit=add("circle",{cx:x,cy:y,r:15,fill:"transparent",stroke:"none","data-point":p.label});
                    const fn=()=>pick(p.label);c.addEventListener("click",fn);hit.addEventListener("click",fn);c.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();fn();}});
                    label(x,y-10,p.label);
                }
            }
        }
        const layer=add("g",{"aria-hidden":"true","pointer-events":"none"}),status=document.createElement("small");status.setAttribute("aria-live","polite");
        const guide=document.createElement("div");guide.style.cssText="font-size:14px;color:#334155";
        guide.textContent=(mode==="grid_fill"?"點選應填色的方格，再點取消。":mode==="grid_path"?"依序點選對稱圖形的頂點。":"依題意點選點位。可撤銷或清除重畫。");
        function draw(){layer.replaceChildren();
            if(mode!=="grid_fill"&&selected.length){
                const coords=selected.map(coord),pts=coords.map(p=>X(p[0])+","+Y(p[1]));
                if(pts.length>1){let arr=pts;
                    if(spec.kind==="polygon"&&pts.length===spec.count)arr=pts.concat(pts[0]);
                    if(spec.kind==="ray"&&pts.length===2){const a=coords[0],b=coords[1],dx=b[0]-a[0],dy=b[1]-a[1],times=[];
                        for(const x of [spec.x_min,spec.x_max])if(dx){const t=(x-a[0])/dx,y=a[1]+dy*t;if(t>0&&y>=spec.y_min&&y<=spec.y_max)times.push(t);}
                        for(const y of [spec.y_min,spec.y_max])if(dy){const t=(y-a[1])/dy,x=a[0]+dx*t;if(t>0&&x>=spec.x_min&&x<=spec.x_max)times.push(t);}
                        const t=Math.min(...times);if(Number.isFinite(t)){const ex=X(a[0]+t*dx),ey=Y(a[1]+t*dy),ax=X(a[0]),ay=Y(a[1]),mag=Math.hypot(ex-ax,ey-ay),ux=(ex-ax)/mag,uy=(ey-ay)/mag;arr=[pts[0],ex+","+ey];add("polyline",{points:(ex-9*ux+5*uy)+","+(ey-9*uy-5*ux)+" "+ex+","+ey+" "+(ex-9*ux-5*uy)+","+(ey-9*uy+5*ux),fill:"none",stroke:"#1d4ed8","stroke-width":2.5},layer);}
                    }
                    add("polyline",{points:arr.join(" "),fill:"none",stroke:"#2563eb","stroke-width":2.5},layer);
                }
                for(const p of coords)add("circle",{cx:X(p[0]),cy:Y(p[1]),r:5,fill:"#2563eb",stroke:"white","stroke-width":.8},layer);
            }
            const complete=mode==="grid_fill"?selected.length>0:selected.length===spec.count;
            hidden.value=complete?JSON.stringify(selected):"";status.textContent=mode==="grid_fill"?selected.length+" 個方格":selected.length+"/"+spec.count+" 點";
            hidden.dispatchEvent(new Event("input",{bubbles:true}));hidden.dispatchEvent(new Event("change",{bubbles:true}));
        }
        function pick(p){if(hidden.disabled||selected.length>=spec.count||selected.some(x=>JSON.stringify(x)===JSON.stringify(p)))return;selected.push(p);draw();}
        const undo=document.createElement("button");undo.type="button";undo.textContent="撤銷上一個點";undo.className="multi-part-canvas-clear";
        undo.addEventListener("click",()=>{if(!hidden.disabled&&mode!=="grid_fill"){selected.pop();draw();}});
        const clear=document.createElement("button");clear.type="button";clear.textContent="清除重畫";clear.className="multi-part-canvas-clear";
        clear.addEventListener("click",()=>{if(hidden.disabled)return;selected=[];svg.querySelectorAll("[data-cell]").forEach(e=>{e.setAttribute("fill","white");e.setAttribute("aria-pressed","false");});draw();});
        wrap.append(guide,svg,status);if(mode!=="grid_fill")wrap.append(undo);wrap.append(clear,hidden);draw();return wrap;
    }

    function createCanvasControl(part, index) {
        if (part.canvas?.junior_workbook_geometry) return createWorkbookGeometryControl(part,index);
        if (part.canvas?.junior_workbook_chart) return createWorkbookChartControl(part,index);
        if (part.canvas?.junior_exact_line === true) return createExactLineControl(part,index);
        if (part.canvas?.junior_number_line === true && globalThis.JuniorNumberLineCanvas?.create) {
            return globalThis.JuniorNumberLineCanvas.create(part,index);
        }
        const fieldKey = String(part.key || part.field_key || `part_${index + 1}`);
        const range = (part.canvas && part.canvas.axis_range) || { x_min: -6, x_max: 6, y_min: -6, y_max: 6 };
        const cssW = 300;
        const cssH = 260;
        const ratio = (typeof window !== "undefined" && window.devicePixelRatio) || 1;
        const wrap = document.createElement("div");
        wrap.className = "multi-part-canvas-wrap";
        wrap.style.cssText = "position:relative;display:inline-block;width:" + cssW + "px;max-width:100%;";
        const stage = document.createElement("div");
        stage.style.cssText = "position:relative;width:" + cssW + "px;max-width:100%;aspect-ratio:" + cssW + " / " + cssH + ";height:auto;border:1px solid #bbb;background:#fff;";
        const make = () => {
            const c = document.createElement("canvas");
            c.width = Math.round(cssW * ratio);
            c.height = Math.round(cssH * ratio);
            // The page-wide `canvas { background: #fff }` rule would hide the grid canvas under the ink canvas.
            c.style.cssText = "position:absolute;left:0;top:0;width:100%;height:100%;background:transparent;";
            return c;
        };
        const bg = make();
        const ink = make();
        ink.id = `multi-part-canvas-${fieldKey}`;
        ink.className = "multi-part-canvas";
        ink.dataset.fieldKey = fieldKey;
        ink.style.touchAction = "none";
        ink.style.cursor = "crosshair";
        const hidden = document.createElement("input");
        hidden.type = "hidden";
        hidden.id = `multi-part-input-${fieldKey}`;
        hidden.className = "multi-part-input multi-part-canvas-value";
        hidden.dataset.partIndex = String(index);
        hidden.dataset.fieldKey = fieldKey;
        hidden.dataset.answerOrder = String(part.answer_order == null ? index : part.answer_order);

        const xMin = Number(range.x_min), xMax = Number(range.x_max), yMin = Number(range.y_min), yMax = Number(range.y_max);
        const mapX = (x) => ((x - xMin) / (xMax - xMin)) * cssW;
        const mapY = (y) => cssH - ((y - yMin) / (yMax - yMin)) * cssH;
        const line = (ctx, x1, y1, x2, y2) => { ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); };
        const bctx = bg.getContext("2d");
        bctx.setTransform(ratio, 0, 0, ratio, 0, 0);
        bctx.fillStyle = "#fff";
        bctx.fillRect(0, 0, cssW, cssH);
        bctx.strokeStyle = "#e5e7eb";
        bctx.lineWidth = 1;
        for (let x = Math.ceil(xMin); x <= Math.floor(xMax); x += 1) line(bctx, mapX(x), 0, mapX(x), cssH);
        for (let y = Math.ceil(yMin); y <= Math.floor(yMax); y += 1) line(bctx, 0, mapY(y), cssW, mapY(y));
        bctx.strokeStyle = "#374151";
        bctx.lineWidth = 1.5;
        if (xMin <= 0 && xMax >= 0) line(bctx, mapX(0), 0, mapX(0), cssH);
        if (yMin <= 0 && yMax >= 0) line(bctx, 0, mapY(0), cssW, mapY(0));
        bctx.fillStyle = "#374151";
        bctx.font = "10px sans-serif";
        if (part.canvas?.junior_coordinate_grid === true) {
        // Label each integer on compact junior graphs, not just every other
        // tick measured from an odd minimum. A student can locate -4 / +5
        // directly rather than mistaking an unlabelled gridline.
        const xStep = xMax-xMin <= 12 ? 1 : 2, yStep = yMax-yMin <= 12 ? 1 : 2;
        for (let x = Math.ceil(xMin/xStep)*xStep; x <= Math.floor(xMax); x += xStep) {
            if (x !== 0) bctx.fillText(String(x), Math.max(2, Math.min(cssW-15,mapX(x)-4)), Math.min(cssH-2,mapY(0)+12));
        }
        for (let y = Math.ceil(yMin/yStep)*yStep; y <= Math.floor(yMax); y += yStep) {
            if (y !== 0 && mapY(y)>12 && mapY(y)<cssH-1) bctx.fillText(String(y), Math.max(2,mapX(0)+4), mapY(y)-2);
        }
        bctx.fillText("0", Math.max(2,mapX(0)-10), Math.min(cssH-2,mapY(0)+12));
        } else {
        for (let x = Math.ceil(xMin); x <= Math.floor(xMax); x += 2) { if (x !== 0) bctx.fillText(String(x), mapX(x) + 2, Math.min(cssH - 2, mapY(0) + 11)); }
        for (let y = Math.ceil(yMin); y <= Math.floor(yMax); y += 2) { if (y !== 0 && mapY(y) > 22) bctx.fillText(String(y), Math.max(2, mapX(0) + 3), mapY(y) - 2); }
        }
        bctx.fillText("x", cssW - 10, Math.min(cssH - 3, mapY(0) - 3));
        bctx.fillText("y", Math.min(cssW - 8, mapX(0) + 4), 10);

        const ictx = ink.getContext("2d");
        ictx.setTransform(ratio, 0, 0, ratio, 0, 0);
        ictx.lineCap = "round";
        ictx.lineJoin = "round";
        ictx.lineWidth = 2.5;
        ictx.strokeStyle = "#1d4ed8";
        let drawing = false;
        let dirty = false;
        const pos = (event) => {
            const rect = ink.getBoundingClientRect();
            return { x: ((event.clientX - rect.left) / rect.width) * cssW, y: ((event.clientY - rect.top) / rect.height) * cssH };
        };
        const commit = () => {
            if (!dirty) { hidden.value = ""; return; }
            const comp = document.createElement("canvas");
            comp.width = ink.width;
            comp.height = ink.height;
            const cctx = comp.getContext("2d");
            cctx.drawImage(bg, 0, 0);
            cctx.drawImage(ink, 0, 0);
            hidden.value = JSON.stringify({ composite: comp.toDataURL("image/png"), strokes: ink.toDataURL("image/png") });
            hidden.dispatchEvent(new Event("input", { bubbles: true }));
        };
        ink.addEventListener("pointerdown", (event) => {
            if (hidden.disabled) return;
            drawing = true;
            if (ink.setPointerCapture) ink.setPointerCapture(event.pointerId);
            const p = pos(event);
            ictx.beginPath();
            ictx.moveTo(p.x, p.y);
            ictx.lineTo(p.x + 0.01, p.y + 0.01);
            ictx.stroke();
            dirty = true;
            event.preventDefault();
        });
        ink.addEventListener("pointermove", (event) => {
            if (!drawing) return;
            const p = pos(event);
            ictx.lineTo(p.x, p.y);
            ictx.stroke();
            event.preventDefault();
        });
        const stop = () => { if (drawing) { drawing = false; commit(); } };
        ink.addEventListener("pointerup", stop);
        ink.addEventListener("pointercancel", stop);
        const clear = document.createElement("button");
        clear.type = "button";
        clear.textContent = "清除此圖";
        clear.className = "multi-part-canvas-clear";
        clear.addEventListener("click", () => {
            ictx.clearRect(0, 0, cssW, cssH);
            dirty = false;
            commit();
        });
        stage.appendChild(bg);
        stage.appendChild(ink);
        wrap.appendChild(stage);
        wrap.appendChild(clear);
        wrap.appendChild(hidden);
        return wrap;
    }

    function createControl(part, index) {
        if (part.input_type === "canvas") {
            return createCanvasControl(part, index);
        }
        const fieldKey = String(part.key || part.field_key || `part_${index + 1}`);
        const choices = Array.isArray(part.choices) ? part.choices : [];
        if (part.input_type === "multi_select") {
            // Native tap-friendly check boxes; one hidden field preserves the
            // existing exact set checker and multipart answer serialization.
            const wrap = document.createElement("div");
            wrap.className = "multi-part-multi-select";
            wrap.setAttribute("role", "group");
            wrap.setAttribute("aria-label", part.label || "可複選");
            wrap.style.cssText = "display:flex;flex-wrap:wrap;gap:6px 10px;max-width:100%;";
            const hidden = document.createElement("input");
            hidden.type = "hidden"; hidden.id = `multi-part-input-${fieldKey}`;
            hidden.className = "multi-part-input"; hidden.dataset.fieldKey = fieldKey;
            hidden.dataset.partIndex = String(index); hidden.dataset.answerOrder = String(part.answer_order == null ? index : part.answer_order);
            const checks = [];
            choices.forEach(item => {
                const obj = item && typeof item === "object";
                const value = String(obj ? (item.value ?? item.label ?? item.text ?? "") : item);
                const label = document.createElement("label");
                label.style.cssText = "display:inline-flex;align-items:center;gap:5px;min-height:34px;padding:3px 7px;border:1px solid #aebcb0;border-radius:6px;cursor:pointer;text-align:left;";
                const checkbox = document.createElement("input"); checkbox.type = "checkbox"; checkbox.value = value;
                checkbox.style.cssText = "width:18px;height:18px;accent-color:#3f6b48;";
                const caption = document.createElement("span"); caption.textContent = obj ? `${value} ${item.text ?? item.value ?? ""}`.trim() : value;
                label.append(checkbox, caption); wrap.appendChild(label); checks.push(checkbox);
                checkbox.addEventListener("change", () => {
                    hidden.value = checks.filter(c => c.checked).map(c => c.value).join(",");
                    hidden.dispatchEvent(new Event("input", {bubbles:true}));
                });
            });
            wrap.appendChild(hidden); return wrap;
        }
        const useSelect = part.input_type === "select" || choices.length > 0
            || /^fig\d+$/i.test(fieldKey) || /^cmp\d+$/i.test(fieldKey);
        let input;
        if (useSelect) {
            input = document.createElement("select");
            if (choices.some((item) => item && typeof item === "object"
                && /^[①②③④⑤⑥⑦⑧⑨⑩]$/.test(String(item.label || "")))) {
                // Keep numbered option text, including fractions, as plain text.
                input.classList.add("tex2jax_ignore");
            }
            const blank = document.createElement("option");
            blank.value = "";
            blank.textContent = "請選擇";
            input.appendChild(blank);
            const options = choices.length
                ? choices
                : (/^cmp\d+$/i.test(fieldKey)
                    ? ["m1>m2", "m1<m2"]
                    : ["m>0", "m=0", "m<0", "m不存在"]);
            options.forEach((item) => {
                const option = document.createElement("option");
                // choices may be plain strings or {label, value, text} objects (answer_contract parts)
                const isObject = item !== null && typeof item === "object";
                const value = isObject ? (item.value ?? item.label ?? item.text ?? "") : item;
                const text = isObject ? (item.text ?? item.value ?? item.label ?? "") : item;
                option.value = String(value);
                option.textContent = String(text);
                input.appendChild(option);
            });
        } else {
            input = document.createElement("input");
            input.type = "text";
            input.autocomplete = "off";
        }
        input.id = `multi-part-input-${fieldKey}`;
        input.className = "multi-part-input";
        input.dataset.partIndex = String(index);
        input.dataset.fieldKey = fieldKey;
        input.dataset.answerOrder = String(part.answer_order == null ? index : part.answer_order);
        applyControlKind(input, controlKind(part));
        return input;
    }

    // A generator may hand over a label that is raw TeX (y=x^{3}, \frac{..}{..}); it is shown as math, never as source.
    const RAW_TEX = /\\[a-zA-Z]{2,}|[\^_]\{/;
    const TEX_DELIMITED = /\$|\\\(|\\\[/;

    function mathSafeLabel(text) {
        const raw = String(text == null ? "" : text);
        if (!RAW_TEX.test(raw) || TEX_DELIMITED.test(raw) || /[一-鿿]/.test(raw)) return raw;
        const marker = raw.match(/^\s*([\(（]\s*\d{1,2}\s*[\)）])\s*(.*)$/);
        return marker ? marker[1] + " \\(" + marker[2] + "\\)" : "\\(" + raw + "\\)";
    }

    function appendField(container, part, index, groupLabel, singleAnswer) {
        const row = document.createElement("div");
        row.className = "multi-part-row" + (part.input_type === "canvas" ? " multi-part-row--canvas" : "");
        const fieldKey = String(part.key || part.field_key || `part_${index + 1}`);
        const prompt = figureSlotDisplayLabel(part, index);
        const control = createControl(part, index);
        if (singleAnswer && !/^(?:fig|cmp)\d+$/i.test(fieldKey) && genericPartMarker(prompt)) {
            // Leave the single answer control/answer key intact and keep a
            // name for assistive technology without wasting a visual label.
            control.setAttribute("aria-label", groupLabel || "答案");
        } else if (groupLabel && prompt === groupLabel) {
            control.setAttribute("aria-label", prompt);
        } else {
            const label = document.createElement("label");
            label.textContent = mathSafeLabel(prompt);
            label.setAttribute("for", `multi-part-input-${fieldKey}`);
            row.appendChild(label);
        }
        row.appendChild(control);
        if (part.required_form === "junior_quadratic_root_set" || part.required_form === "junior_no_solution" || part.mode === "no_solution") {
            const button = document.createElement("button");
            button.type = "button";
            button.className = "junior-no-solution-btn";
            button.textContent = "無解";
            button.setAttribute("aria-label", "填入無解");
            button.addEventListener("click", () => {
                if (control.disabled || control.readOnly) return;
                const field = row.querySelector("math-field");
                if (field && typeof field.setValue === "function") field.setValue("\\text{無解}");
                control.value = "無解";
                control.dispatchEvent(new Event("input", {bubbles: true}));
                control.dispatchEvent(new Event("change", {bubbles: true}));
            });
            row.appendChild(button);
        }
        container.appendChild(row);
    }

    // Consecutive independent canvases share one strip: side by side while they fit, wrapping below each other,
    // and always on a line of their own so numeric fields never float beside a canvas.
    function appendPartField(container, part, index, groupLabel, singleAnswer) {
        if (part.input_type !== "canvas") {
            appendField(container, part, index, groupLabel, singleAnswer);
            return;
        }
        let strip = container.lastElementChild;
        if (!strip || !strip.classList || !strip.classList.contains("multi-part-canvas-strip")) {
            strip = document.createElement("div");
            strip.className = "multi-part-canvas-strip";
            container.appendChild(strip);
        }
        appendField(strip, part, index, groupLabel, singleAnswer);
    }

    // Fourth- and fifth-volume objective construction/choice practice: visible large
    // native buttons, with an exact hidden select for the existing keyed checker.
    // Keep this restricted to Kangxuan 2-down and 3-up operation IDs.
    function renderKangxuan2downChoiceButtons(container, payload) {
        const op = String(payload?.problem_type_id || ""), sid = String(payload?.skill_id || "");
        const wb3down = /^junior_kx_wb_3down_(?:11_|ch1_|21_|22_|ch2_|31_|ch3_)/.test(op) && sid.startsWith("jh_數學3下_");
        const book3 = /^junior_kx_2up_\d{2}_src\d{2}$/.test(op) && /^jh_\u6578\u5b782\u4e0a_/.test(sid);
        const laterWorkbook = /^junior_kx_wb_(?:2up|2down|3up|3down)_/.test(op) && /^jh_\u6578\u5b78[23][\u4e0a\u4e0b]_/.test(sid);
        if (!book3 && !laterWorkbook && !wb3down && !(op === "junior_kx_wb_3up_22_b06" && sid.startsWith("jh_數學3上_")) && !((/^junior_kx_2down_\d{2}_src\d{2}$/.test(op) && sid.startsWith("jh_數學2下_")) || (/^junior_kx_3up_\d{2}_src\d{2}$/.test(op) && sid.startsWith("jh_數學3上_")) || (/^junior_kx_3down_\d{2}_src\d{2}$/.test(op) && sid.startsWith("jh_數學3下_")))) return;
        Array.from(container.querySelectorAll("select.multi-part-input[data-field-key]")).forEach(select => {
            const values = Array.from(select.options).map(o => String(o.value)).filter(Boolean);
            if (!(values.length >= 2 && values.length <= 5 && values.every(v => /^[A-E]$/.test(v) || v === "是" || v === "否"))) return;
            const row = select.closest(".multi-part-row"); if (!row) return;
            const wrap = document.createElement("div");
            wrap.className = "kx2down-choice-buttons";
            wrap.setAttribute("role", "group");
            wrap.setAttribute("aria-label", row.querySelector("label")?.textContent || select.getAttribute("aria-label") || "選擇答案");
            wrap.dataset.kx2downChoice = select.dataset.fieldKey;
            select.classList.add("kx2down-hidden-choice");
            select.tabIndex = -1; select.setAttribute("aria-hidden", "true");
            const buttons = values.map(value => {
                const button = document.createElement("button"); button.type = "button";
                button.className = "kx2down-choice-button"; button.textContent = op === "junior_kx_wb_3up_22_b06" ? (value === "A" ? "A 是" : "B 否") : (wb3down || laterWorkbook || book3) ? (select.options[Array.from(select.options).findIndex(o=>o.value===value)]?.textContent || value) : value;
                button.dataset.choiceValue = value;
                button.addEventListener("click", () => {
                    if (select.disabled) return;
                    select.value = value;
                    select.dispatchEvent(new Event("input", {bubbles:true}));
                    select.dispatchEvent(new Event("change", {bubbles:true}));
                });
                wrap.appendChild(button); return button;
            });
            const refresh = () => buttons.forEach(button => {
                button.setAttribute("aria-pressed", String(button.dataset.choiceValue === select.value));
                button.disabled = select.disabled;
            });
            select.addEventListener("input", refresh); select.addEventListener("change", refresh);
            row.appendChild(wrap); refresh();
        });
    }

    // Preserve the original keyed inputs and button handlers while displaying
    // the 6×3 diagonals classification as an actual student-facing table.
    function layoutKangxuan2downDiagonalTable(container, payload) {
        if (String(payload?.problem_type_id || "") !== "junior_kx_2down_43_src32" ||
            !String(payload?.skill_id || "").startsWith("jh_數學2下_")) return;
        const rows = Array.from(container.querySelectorAll(".multi-part-row"));
        if (rows.length !== 18) return;
        const entries = rows.map(row => {
            const label = row.querySelector("label");
            const group = row.querySelector("[data-kx2down-choice]");
            const pieces = String(label?.textContent || "").split("：");
            return {row, label, group, shape:pieces[0], property:pieces[1]};
        });
        const columns = entries.slice(0,3).map(e => e.property);
        const shapes = entries.filter((_,i) => i%3===0).map(e => e.shape);
        if (new Set(columns).size !== 3 || new Set(shapes).size !== 6 ||
            entries.some((e,i) => !e.label || !e.group || !e.shape ||
                e.property !== columns[i%3] || e.shape !== shapes[Math.floor(i/3)])) return;
        const table = document.createElement("table");
        table.className = "kx2down-diagonal-table";
        table.setAttribute("aria-label","四邊形對角線性質");
        const thead = table.createTHead(), head = thead.insertRow();
        ["四邊形",...columns].forEach(text => {
            const th=document.createElement("th"); th.scope="col"; th.textContent=text; head.appendChild(th);
        });
        const body=table.createTBody();
        shapes.forEach((shape,r) => {
            const tr=body.insertRow();
            const th=document.createElement("th"); th.scope="row"; th.textContent=shape; tr.appendChild(th);
            for (let c=0;c<3;c++) {
                const e=entries[r*3+c], cell=tr.insertCell();
                e.label.classList.add("kx2down-table-cell-label");
                cell.appendChild(e.row);
            }
        });
        container.replaceChildren(table);
    }

    function render(container, payload) {
        if (!container) {
            return { fields: [], groups: [] };
        }
        container.innerHTML = "";
        const parts = resolveFields(payload);
        // A single generic numbered blank adds no meaning; do not modify the
        // answer key or contract. Scope to the four later junior volumes.
        if (parts.length === 1 && /^jh_數學[23][上下]_/.test(String(payload?.skill_id || ""))
            && /^junior_kx_(?:wb_)?(?:2up|2down|3up|3down)_/.test(String(payload?.problem_type_id || ""))
            && /^空格\s*\d+$/.test(String(parts[0].label || "").normalize("NFKC"))) {
            parts[0].label = "(1)";
            parts[0].prompt = "(1)";
        }
        if (!parts.length) {
            return { fields: parts, groups: [] };
        }
        const figParts = parts.filter((part) => /^fig\d+$/i.test(part.key));
        const cmpParts = parts.filter((part) => /^cmp\d+$/i.test(part.key));
        const autoGroups = (figParts.length && cmpParts.length)
            ? [
                { label: "(1) 看下方計算紙圖①～④，選擇斜率", fields: figParts },
                { label: "(2) 看下方計算紙圖①、圖②，比較 m1 與 m2", fields: cmpParts },
            ]
            : null;
        const singleAnswer = parts.length === 1;
        const groups = (autoGroups || buildGroups(payload, parts)).map((group) => ({
            ...group,
            label: singleAnswer && genericPartMarker(group.label) ? "" : group.label,
        }));
        const useGroupedLayout = groups.length > 1
            || (groups[0] && groups[0].label)
            || (groups[0] && groups[0].fields && groups[0].fields.length > 1);
        if (useGroupedLayout) {
            let globalIndex = 0;
            groups.forEach((group) => {
                const groupWrap = document.createElement("div");
                groupWrap.className = "multi-part-group";
                if (group.label) {
                    const groupLabel = document.createElement("span");
                    groupLabel.className = "multi-part-group-label";
                    groupLabel.textContent = group.label;
                    groupWrap.appendChild(groupLabel);
                }
                group.fields.forEach((sq) => {
                    appendPartField(groupWrap, sq, globalIndex, group.label, singleAnswer);
                    globalIndex += 1;
                });
                container.appendChild(groupWrap);
            });
        } else {
            parts.forEach((part, index) => appendPartField(container, part, index, "", singleAnswer));
        }
        renderKangxuan2downChoiceButtons(container, payload);
        layoutKangxuan2downDiagonalTable(container, payload);
        if (/^m4a_u(?:09|10)_/.test(String((payload && payload.problem_type_id) || ""))) {
            layoutMatrixGrids(container, parts);
        }
        return { fields: parts, groups };
    }

    // Math4A unit 9: place each matrix entry in a native grid by its row and column.
    // Every cell keeps its own input and field key, so moving between cells cannot overwrite another cell.
    function layoutMatrixGrids(container, parts) {
        const groups = new Map();
        parts.forEach((part) => {
            if (part.role !== "matrix_cell" || !part.matrix_group) return;
            if (!groups.has(part.matrix_group)) groups.set(part.matrix_group, []);
            groups.get(part.matrix_group).push(part);
        });
        groups.forEach((cells, group) => {
            const rows = Number(cells[0].matrix_rows);
            const cols = Number(cells[0].matrix_cols);
            if (!Number.isInteger(rows) || !Number.isInteger(cols) || rows * cols !== cells.length) return;
            const inputs = cells.map((cell) => container.querySelector(
                `.multi-part-input[data-field-key="${String(cell.key).replace(/"/g, '\\"')}"]`
            ));
            if (inputs.some((input) => !input)) return;
            const inputRows = inputs.map(input => input.closest(".multi-part-row"));
            const firstRow = inputRows[0];
            if (!firstRow || !firstRow.parentNode) return;
            const label = String(cells[0].matrix_label || group);
            const wrap = document.createElement("div");
            wrap.className = "m4a-u09-matrix";
            wrap.dataset.matrixGroup = group;
            wrap.setAttribute("role", "group");
            wrap.setAttribute("aria-label", `${label}，${rows} 列 ${cols} 行`);
            const caption = document.createElement("div");
            caption.className = "m4a-u09-matrix-label";
            caption.textContent = `${label} =（${rows}×${cols}）`;
            const frame = document.createElement("div");
            frame.className = "m4a-u09-matrix-frame";
            const grid = document.createElement("div");
            grid.className = "m4a-u09-matrix-grid";
            grid.style.gridTemplateColumns = `repeat(${cols}, minmax(3.4rem, 1fr))`;
            grid.style.setProperty("--m4a-matrix-cols", String(cols));
            const ordered = cells.slice().sort((a, b) => (a.matrix_row - b.matrix_row) || (a.matrix_col - b.matrix_col));
            ordered.forEach((cell) => {
                const input = inputs[cells.indexOf(cell)];
                const holder = document.createElement("div");
                holder.className = "m4a-u09-matrix-cell";
                holder.dataset.row = String(cell.matrix_row);
                holder.dataset.col = String(cell.matrix_col);
                input.setAttribute("aria-label", `${label} 第${cell.matrix_row}列第${cell.matrix_col}行`);
                input.setAttribute("inputmode", "text");
                input.dataset.matrixRow = String(cell.matrix_row);
                input.dataset.matrixCol = String(cell.matrix_col);
                holder.appendChild(input);
                grid.appendChild(holder);
            });
            frame.appendChild(grid);
            wrap.append(caption, frame);
            firstRow.parentNode.insertBefore(wrap, firstRow);
            inputRows.forEach(row => row?.remove());
            const groupLabel = wrap.closest(".multi-part-group")?.querySelector(":scope > .multi-part-group-label");
            if (groupLabel) {
                const text = groupLabel.textContent.trim();
                const marker = text.match(/^\(\d+\)/)?.[0] || "";
                const name = text.replace(/^\(\d+\)\s*/, "").trim();
                // The matrix caption already names the matrix, so the group keeps only its subquestion number.
                if (name && (name === label || name === group)) {
                    groupLabel.textContent = marker;
                    if (!marker) groupLabel.hidden = true;
                }
                const captionMarker = label.match(/^\(\d+\)/)?.[0] || "";
                if (marker && captionMarker === marker) {
                    // The group label already shows the subquestion number.
                    caption.textContent = `${label.slice(captionMarker.length).trim()} =（${rows}×${cols}）`;
                }
            }
        });
        parts.filter((part) => part.role === "status" && part.availability_group).forEach((part) => {
            const select = container.querySelector(`select.multi-part-input[data-field-key="${part.key}"]`);
            if (!select) return;
            select.dataset.availabilityGroup = part.availability_group;
        });
    }

    function configureMatrixAvailability(container) {
        if (!container) return;
        container.querySelectorAll("select[data-availability-group]").forEach((select) => {
            const group = select.dataset.availabilityGroup;
            const grid = Array.from(container.querySelectorAll(".m4a-u09-matrix"))
                .find((node) => node.dataset.matrixGroup === group);
            const available = new Set(["\u6709\u610f\u7fa9", "\u6709\u53cd\u65b9\u9663"]);
            const update = () => {
                if (!grid) return;
                grid.hidden = !available.has(select.value);
                grid.querySelectorAll(".multi-part-input, math-field").forEach((input) => {
                    input.disabled = grid.hidden;
                });
            };
            select.addEventListener("change", () => {
                update();
                if (typeof window !== "undefined") window.PracticeMathLive?.refreshAllInputs?.();
            });
            update();
        });
    }

    function matrixAnswerComplete(payload, answers) {
        const parts = ((payload && payload.answer_contract) || {}).parts || [];
        return parts.every((part) => {
            // A student who mistakenly chooses available can submit that judgment
            // without inventing matrix entries. The server then checks the status
            // first; it requires entries only for a correctly available result.
            if (part.role === "matrix_cell" && part.availability_group) return true;
            return String(answers[part.key] ?? "").trim().length > 0;
        });
    }

    // The answer strip wraps naturally, but a submit button that lands alone on
    // the next line wastes a full row.  When that happens the strip retries with
    // the narrower (still typeable) compact widths and keeps them only if the
    // button then follows the last field or the strip needs fewer lines.
    function lineCount(nodes) {
        const centers = nodes
            .map((node) => { const r = node.getBoundingClientRect(); return r.top + r.height / 2; })
            .sort((a, b) => a - b);
        let lines = 0;
        let last = -Infinity;
        centers.forEach((center) => {
            if (center - last > 6) lines += 1;
            last = center;
        });
        return lines;
    }

    function fitAnswerStrip(block) {
        if (!block || !block.classList) return false;
        block.classList.remove("answer-strip-compact");
        const submit = block.querySelector("#submit-button");
        const controls = Array.from(block.querySelectorAll(".multi-part-input"))
            .filter((node) => node.offsetParent !== null);
        if (!submit || submit.offsetParent === null || controls.length < 2) return false;
        const lastControl = controls[controls.length - 1];
        const submitFollowsLast = () => lineCount([lastControl, submit]) === 1;
        if (submitFollowsLast()) return false;
        const before = lineCount(controls.concat(submit));
        block.classList.add("answer-strip-compact");
        if (submitFollowsLast() || lineCount(controls.concat(submit)) < before) return true;
        block.classList.remove("answer-strip-compact");
        return false;
    }

    function isInteractiveControl(node) {
        if (!node || !node.tagName) return false;
        const tag = node.tagName.toUpperCase();
        if (tag === "SELECT" || tag === "TEXTAREA") return true;
        if (tag === "CANVAS") return String(node.className || "").indexOf("multi-part-canvas") >= 0;
        if (tag === "INPUT") {
            const type = String(node.getAttribute("type") || "text").toLowerCase();
            return type !== "hidden" && type !== "button" && type !== "submit";
        }
        return false;
    }

    function controlIsVisible(node) {
        if (!isInteractiveControl(node)) return false;
        if (node.disabled && node.tagName.toUpperCase() === "INPUT" && node.type === "hidden") return false;
        const style = window.getComputedStyle ? window.getComputedStyle(node) : null;
        if (style) {
            if (style.display === "none" || style.visibility === "hidden") return false;
            if (Number(style.opacity) === 0) return false;
        }
        const rect = node.getBoundingClientRect ? node.getBoundingClientRect() : null;
        if (!rect) return true;
        return rect.width > 8 && rect.height > 8;
    }

    function countControls(container) {
        const nodes = container
            ? Array.from(container.querySelectorAll("input, select, textarea, canvas.multi-part-canvas"))
            : [];
        const interactive = nodes.filter(isInteractiveControl);
        const visible = interactive.filter(controlIsVisible);
        return {
            input_element_count: interactive.length,
            visible_input_element_count: visible.length,
        };
    }

    return {
        resolveFields,
        buildGroups,
        render,
        countControls,
        isInteractiveControl,
        controlIsVisible,
        controlKind,
        controlKindFromPayload,
        applyControlKind,
        studentLabel,
        mathSafeLabel,
        figureSlotDisplayLabel,
        fitAnswerStrip,
        configureMatrixAvailability,
        matrixAnswerComplete,
    };
}));
