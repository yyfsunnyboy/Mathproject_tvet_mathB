/* Scoped reusable junior number-line part: real transparent ink or exact marker placement. */
(function(root) {
    'use strict';
    function create(part,index) {
        const key=String(part.key||part.field_key||"part_"+(index+1));
        const w=300,h=170,axis=110,left=22,right=278;
        const range=part.canvas.axis_range, lo=Number(range.min),hi=Number(range.max),tick=Number(range.tick_step);
        const dpr=Math.min(3,Math.max(1,window.devicePixelRatio||1));
        const wrap=document.createElement('div');wrap.className='multi-part-canvas-wrap junior-numberline-wrap';
        wrap.style.cssText='display:flex;flex-direction:column;gap:6px;max-width:100%;width:300px;';
        const makeButton=(text,fn)=>{const b=document.createElement('button');b.type='button';b.textContent=text;b.addEventListener('click',fn);b.style.cssText='min-height:36px;padding:4px 9px;';return b;};
        const tools=document.createElement('div');tools.style.cssText='display:flex;flex-wrap:wrap;gap:5px;align-items:center;';
        const stage=document.createElement('div');stage.style.cssText='position:relative;width:100%;aspect-ratio:300 / 170;border:1px solid #cbd5e1;background:#fff;';
        const makeCanvas=()=>{const c=document.createElement('canvas');c.width=Math.round(w*dpr);c.height=Math.round(h*dpr);c.style.cssText='position:absolute;inset:0;width:100%;height:100%;background:transparent;';return c;};
        const bg=makeCanvas(),ink=makeCanvas();ink.id='multi-part-canvas-'+key;ink.className='multi-part-canvas';ink.style.touchAction='none';ink.dataset.fieldKey=key;
        const hidden=document.createElement('input');hidden.type='hidden';hidden.id='multi-part-input-'+key;hidden.className='multi-part-input multi-part-canvas-value';hidden.dataset.fieldKey=key;hidden.dataset.partIndex=String(index);hidden.dataset.answerOrder=String(part.answer_order==null?index:part.answer_order);
        const ctx=bg.getContext('2d'),ic=ink.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);ic.setTransform(dpr,0,0,dpr,0,0);
        const map=v=>left+(v-lo)*(right-left)/(hi-lo);
        function line(c,x1,y1,x2,y2) {c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();}
        function arrow(c,x,y,dir){line(c,x,y,x-dir*7,y-5);line(c,x,y,x-dir*7,y+5);}
        ctx.fillStyle='#fff';ctx.fillRect(0,0,w,h);ctx.strokeStyle='#334155';ctx.fillStyle='#334155';ctx.lineWidth=1.5;line(ctx,left-9,axis,right+9,axis);arrow(ctx,right+9,axis,1);arrow(ctx,left-9,axis,-1);
        ctx.font='10px sans-serif';ctx.textAlign='center';
        for(let v=Math.ceil(lo/tick)*tick;v<=hi+1e-8;v+=tick){line(ctx,map(v),axis-4,map(v),axis+5);ctx.fillText(String(Number(v.toFixed(5))),map(v),axis+18);}
        ic.lineCap='round';ic.lineJoin='round';ic.lineWidth=3.5;ic.strokeStyle='#1d4ed8';
        const precise=document.createElement('div');precise.style.cssText='display:flex;flex-direction:column;gap:5px;border:1px solid #d1d5db;padding:6px;border-radius:6px;';
        const select=(values,aria)=>{const node=document.createElement('select');node.setAttribute('aria-label',aria);for(const [v,t] of values){const o=document.createElement('option');o.value=v;o.textContent=t;node.appendChild(o);}node.style.cssText='min-height:34px;max-width:100%;';return node;};
        const shape=select([['','請選解的方向'],['left','向左延伸'],['right','向右延伸'],['between','兩端之間']],'解的方向');
        precise.appendChild(shape);
        const fields=document.createElement('div');fields.style.cssText='display:flex;flex-wrap:wrap;gap:5px;';
        const entry=(title)=>{const label=document.createElement('label');label.style.cssText='display:flex;flex-wrap:wrap;gap:4px;align-items:center;';label.append(document.createTextNode(title+' '));
            const input=document.createElement('input');input.type='text';input.inputMode='text';input.autocomplete='off';input.placeholder='如 −1/2';input.setAttribute('aria-label',title);input.style.cssText='width:86px;min-height:34px;';
            const marker=select([['','空／實心'],['open','○ 空心'],['closed','● 實心']],title+'標記');
            label.append(input,marker);fields.appendChild(label);return {label,input,marker};};
        const lower=entry('左端點'),upper=entry('右端點');
        precise.appendChild(fields);
        const keys=document.createElement('div');keys.style.cssText='display:flex;flex-wrap:wrap;gap:4px;';let focused=lower.input;
        for(const e of [lower,upper])e.input.addEventListener('focus',()=>focused=e.input);
        for(const t of ['0','1','2','3','4','5','6','7','8','9','−','/','.','⌫']){
            const k=makeButton(t,()=>{if(focused.disabled||focused.closest('label').style.display==='none')return;const s=focused.selectionStart??focused.value.length,end=focused.selectionEnd??s;const v=focused.value;focused.value=t==='⌫'?v.slice(0,s===end?Math.max(0,s-1):s)+v.slice(end):v.slice(0,s)+t+v.slice(end);const caret=t==='⌫'?Math.max(0,s-1):s+1;focused.focus();focused.setSelectionRange(caret,caret);update();});k.style.minWidth='32px';keys.appendChild(k);
        }
        precise.appendChild(keys);
        const feedback=document.createElement('small');feedback.style.color='#475569';feedback.setAttribute('aria-live','polite');precise.appendChild(feedback);
        function parse(raw){const s=String(raw).trim().replace(/−/g,'-');if(!/^[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\/\d+(?:\.\d+)?)?$/.test(s))return null;const p=s.split('/').map(Number),n=p.length===2?p[0]/p[1]:p[0];return Number.isFinite(n)?n:null;}
        function mark(x,closed){ic.beginPath();ic.arc(x,axis,5.5,0,Math.PI*2);ic.fillStyle=closed?'#1d4ed8':'#fff';ic.fill();ic.stroke();}
        function update(){
            if(mode!=='exact')return;
            const s=shape.value,hasL=s==='right'||s==='between',hasU=s==='left'||s==='between';
            lower.label.style.display=hasL?'flex':'none';upper.label.style.display=hasU?'flex':'none';
            if(hasL&&!hasU)focused=lower.input;else if(hasU&&!hasL)focused=upper.input;
            ic.clearRect(0,0,w,h);hidden.value='';
            if(!s){feedback.textContent='先選方向，再填端點及空心或實心。';return;}
            const a=hasL?parse(lower.input.value):null,b=hasU?parse(upper.input.value):null;
            if((hasL&&(a===null||!lower.marker.value))||(hasU&&(b===null||!upper.marker.value))){feedback.textContent='請完成端點及空心／實心標記。';return;}
            if((hasL&&(a<lo||a>hi))||(hasU&&(b<lo||b>hi))||(hasL&&hasU&&a>=b)){feedback.textContent='請確認端點位置及左右順序。';return;}
            const start=hasL?map(a):left-7,end=hasU?map(b):right+7;
            line(ic,start,axis,end,axis);if(hasL)mark(start,lower.marker.value==='closed');else arrow(ic,start,axis,-1);if(hasU)mark(end,upper.marker.value==='closed');else arrow(ic,end,axis,1);
            hidden.value=JSON.stringify({segments:[{lower:hasL?lower.input.value.trim():null,upper:hasU?upper.input.value.trim():null,lower_closed:hasL&&lower.marker.value==='closed',upper_closed:hasU&&upper.marker.value==='closed'}]});
            feedback.textContent='已畫出你的數線，可修改後再提交。';hidden.dispatchEvent(new Event('input',{bubbles:true}));
        }
        let mode=part.canvas.precise_only?'exact':'ink',drawing=false,dirty=false,penMode='line';
        const penTools=document.createElement('div');penTools.style.cssText='display:flex;flex-wrap:wrap;gap:4px;align-items:center;';
        const pens=[['line','畫線'],['open','○ 空心點'],['closed','● 實心點']];
        function choosePen(next){penMode=next;for(const b of penTools.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.pen===next));}
        for(const [id,label] of pens){const b=makeButton(label,()=>choosePen(id));b.dataset.pen=id;penTools.appendChild(b);}
        const penHint=document.createElement('small');penHint.textContent='先畫線，再用空心／實心點標端點，也可以直接手畫。';penTools.appendChild(penHint);
        function setMode(next){mode=next;dirty=false;drawing=false;ic.clearRect(0,0,w,h);hidden.value='';precise.style.display=next==='exact'?'flex':'none';penTools.style.display=next==='ink'?'flex':'none';choosePen('line');ink.style.pointerEvents=next==='ink'?'auto':'none';ink.style.cursor=next==='ink'?'crosshair':'default';if(next==='exact')update();}
        const bInk=makeButton('手繪',()=>setMode('ink')),bExact=makeButton('精確標記',()=>setMode('exact')),clear=makeButton('清除此圖',()=>{shape.value='';for(const e of [lower,upper]){e.input.value='';e.marker.value='';}setMode(mode);});
        if(!part.canvas.precise_only)tools.appendChild(bInk);tools.append(bExact,clear);
        if(part.canvas.precise_only){const hint=document.createElement('small');hint.textContent='本題使用精確端點標記，避免分數位置因小螢幕而誤判。';wrap.appendChild(hint);}
        shape.addEventListener('change',update);for(const e of [lower,upper]){e.input.addEventListener('input',update);e.marker.addEventListener('change',update);}
        const pos=e=>{const r=ink.getBoundingClientRect();return {x:(e.clientX-r.left)*w/r.width,y:(e.clientY-r.top)*h/r.height};};
        function commit(){if(!dirty)return;const c=document.createElement('canvas');c.width=ink.width;c.height=ink.height;const z=c.getContext('2d');z.drawImage(bg,0,0);z.drawImage(ink,0,0);hidden.value=JSON.stringify({composite:c.toDataURL('image/png'),strokes:ink.toDataURL('image/png')});hidden.dispatchEvent(new Event('input',{bubbles:true}));}
        ink.addEventListener('pointerdown',e=>{
            if(mode!=='ink')return;e.preventDefault();const p=pos(e);
            if(penMode!=='line'){
                if(Math.abs(p.y-axis)>18||p.x<left-5||p.x>right+5)return;
                // Student chooses marker, x-coordinate remains their exact tap.
                // Clear the inside so a previously drawn ray cannot fill an open point.
                ic.save();ic.globalCompositeOperation='destination-out';ic.beginPath();ic.arc(p.x,axis,7,0,Math.PI*2);ic.fill();ic.restore();
                ic.beginPath();ic.arc(p.x,axis,6,0,Math.PI*2);ic.fillStyle='#1d4ed8';
                if(penMode==='closed')ic.fill();else ic.stroke();
                dirty=true;commit();return;
            }
            ink.setPointerCapture(e.pointerId);drawing=true;dirty=true;ic.beginPath();ic.moveTo(p.x,p.y);ic.lineTo(p.x+.01,p.y+.01);ic.stroke();
        });
        ink.addEventListener('pointermove',e=>{if(!drawing)return;e.preventDefault();const p=pos(e);ic.lineTo(p.x,p.y);ic.stroke();});
        const finish=e=>{if(!drawing)return;drawing=false;commit();};ink.addEventListener('pointerup',finish);ink.addEventListener('pointercancel',finish);
        stage.append(bg,ink);wrap.append(tools,penTools,stage,precise,hidden);setMode(mode);return wrap;
    }
    root.JuniorNumberLineCanvas={create};
})(typeof window!=='undefined'?window:globalThis);
