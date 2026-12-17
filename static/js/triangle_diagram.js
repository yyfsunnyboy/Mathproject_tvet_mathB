(function (root, factory) {
    const api = factory();
    if (typeof module === 'object' && module.exports) module.exports = api;
    if (root) root.TriangleDiagramRuntime = api;
}(typeof globalThis !== 'undefined' ? globalThis : this, function () {
    'use strict';

    const POINTS = {
        A: { x: 45, y: 190, labelX: 25, labelY: 214 },
        B: { x: 118, y: 35, labelX: 108, labelY: 25 },
        C: { x: 330, y: 190, labelX: 338, labelY: 214 }
    };

    function escapeXml(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;')
            .replace(/>/g, '&gt;').replace(/"/g, '&quot;')
            .replace(/'/g, '&apos;');
    }

    function isTriangleSpec(spec) {
        return !!spec && spec.version === 1 && spec.type === 'triangle'
            && Array.isArray(spec.vertices) && spec.vertices.join(',') === 'A,B,C'
            && spec.side_vertices && typeof spec.side_vertices === 'object';
    }

    function createGhU12Svg(spec) {
        const allowed = ['shared_angle_nested_triangles', 'finger_two_cosine_directions',
            'square_and_right_triangle', 'clock_diagram_orientation', 'area_split_interior_segment', 'reinhardt_equal_chain', 'river_collinear_sas'];
        if (!allowed.includes(spec.kind) || !spec.points || !Array.isArray(spec.segments)) return '';
        const items = Object.entries(spec.points);
        if (items.length < 3 || items.length > 7 || items.some(([key, p]) =>
            !/^[A-EOM]$/.test(key) || !Array.isArray(p) || p.length !== 2 ||
                !p.every(x => Number.isFinite(x) && Math.abs(x) < 10000))) return '';
        const clock = spec.kind === 'clock_diagram_orientation';
        let minX = Math.min(...items.map(([, xy]) => xy[0])), maxX = Math.max(...items.map(([, xy]) => xy[0]));
        let minY = Math.min(...items.map(([, xy]) => xy[1])), maxY = Math.max(...items.map(([, xy]) => xy[1]));
        if (clock) { minX = minY = -5; maxX = maxY = 5; }
        const scale = Math.min(300 / Math.max(1, maxX - minX), 158 / Math.max(1, maxY - minY));
        const transform = ([x,y]) => [180+scale*(x-(minX+maxX)/2),109-scale*(y-(minY+maxY)/2)];
        const pts = Object.fromEntries(items.map(([key, xy]) => [key, transform(xy)]));
        if (spec.segments.length < 2 || spec.segments.length > 9 || spec.segments.some(pair =>
            !Array.isArray(pair) || pair.length !== 2 || pair.some(key => !Object.prototype.hasOwnProperty.call(pts,key)))) return '';
        const line = ([x1,y1],[x2,y2], style='') => '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" '+style+'/>';
        const finger = spec.kind === 'finger_two_cosine_directions';
        const circles = clock ? '<circle cx="180" cy="109" r="79" fill="none" stroke="#64748b" stroke-width="2"/>' : '';
        const fingers = finger ? spec.segments.map(([a,b]) =>
            line(pts[a],pts[b],'stroke="#fdba74" stroke-width="16" stroke-linecap="round"')).join('') : '';
        const edges = spec.segments.map(([a,b]) => line(pts[a],pts[b],clock && b==='A' ?
            'stroke="#64748b" stroke-dasharray="4 5"' : 'stroke="#1e3a8a"')).join('');
        const labels = items.map(([k]) => {
            const [x,y]=pts[k]; const label=clock && k==='A' ? 'A（12）' : k;
            return '<circle cx="'+x+'" cy="'+y+'" r="3.2" fill="#1e3a8a"/><text x="'+(x+(x>=180?7:-13))+'" y="'+(y+(y>=109?17:-10))+'">'+label+'</text>';
        }).join('');
        const interior = spec.kind === 'reinhardt_equal_chain' ? Object.entries(spec.angle_labels || {}).map(([k, a]) => {
            if (!Object.prototype.hasOwnProperty.call(pts,k) || ![60,90,120,150].includes(a)) return '';
            const [x,y]=pts[k];
            const bx=Object.values(pts).reduce((s,p)=>s+p[0],0)/items.length;
            const by=Object.values(pts).reduce((s,p)=>s+p[1],0)/items.length;
            const len=Math.hypot(bx-x,by-y)||1;
            return '<text x="'+(x+23*(bx-x)/len)+'" y="'+(y+23*(by-y)/len+4)+'" text-anchor="middle" fill="#1e3a8a" font-size="12">'+a+'°</text>';
        }).join('') : '';
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 220" role="img" aria-label="題目幾何示意（不按比例）"><g stroke-width="2.5" font-family="sans-serif" font-size="15">'+circles+fingers+edges+labels+interior+
            '<text x="12" y="211" fill="#475569" stroke="none">示意圖（不按比例）</text></g></svg>';
    }
    function createGhU12Aperture(spec) {
        const n=spec.blade_count, names=n===6 ? 'AFEDCB' : 'ACB';
        if (n!==3 && n!==6) return '';
        const o=spec.outer, p=spec.inner;
        if (![o,p].every(a=>Array.isArray(a) && a.length===n &&
          a.every(x=>Array.isArray(x) && x.length===2 && x.every(v=>Number.isFinite(v)&&Math.abs(v)<=1.00001)))) return '';
        const project=([x,y])=>[180+x*80,108-y*80];
        const str=xy=>xy.join(' ');
        const O=o.map(project), I=p.map(project), colors=['#c7d2fe','#bfdbfe','#bbf7d0','#fef08a','#fed7aa','#fecaca'];
        let sectors='',lines='',labels='';
        for (let k=0;k<n;k++) {
            const next=(k+1)%n;
            sectors+='<path d="M '+str(O[k])+' A 80 80 0 0 1 '+str(O[next])+' L '+str(I[next])+' L '+str(I[k])+' Z" fill="'+colors[k]+'"/>';
            lines+='<line x1="'+O[k][0]+'" y1="'+O[k][1]+'" x2="'+I[next][0]+'" y2="'+I[next][1]+'" stroke="white" stroke-width="2.8"/>';
            labels+='<text x="'+(180+94*o[k][0])+'" y="'+(112-94*o[k][1])+'" text-anchor="middle">'+names[k]+'</text>';
        }
        const g=I[1], gx=g[0]+(g[0]>=180?8:-15);
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 220" role="img" aria-label="Aperture geometry">'+sectors+
          '<polygon points="'+I.map(q=>q.join(',')).join(' ')+'" fill="#334155"/>'+lines+
          '<circle cx="180" cy="108" r="80" fill="none" stroke="#1e293b" stroke-width="2.5"/>'+
          '<g font-family="sans-serif" font-size="16" fill="#0f172a">'+labels+
          '<text x="'+gx+'" y="'+(g[1]+13)+'" paint-order="stroke" stroke="white" stroke-width="3">'+(n===6?'G':'D')+'</text></g></svg>';
    }
    function createGhU10PointSegments(spec) {
        if (!Array.isArray(spec.panels) || ![1,3].includes(spec.panels.length)) return '';
        const svgPanels = [];
        for (const [i, panel] of spec.panels.entries()) {
            const points = panel.points || {};
            const keys = Object.keys(points);
            if (![3,4].includes(keys.length) || !keys.every(k => /^[A-D]$/.test(k)
                && Array.isArray(points[k]) && points[k].length === 2 && points[k].every(Number.isFinite))) return '';
            const xs = keys.map(k => points[k][0]), ys = keys.map(k => points[k][1]);
            const w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys);
            const scale = Math.min(130 / (w || 1), 110 / (h || 1));
            const uv = {};
            keys.forEach(k => { uv[k] = [95 + (points[k][0] - (Math.max(...xs)+Math.min(...xs))/2)*scale,
                85 - (points[k][1] - (Math.max(...ys)+Math.min(...ys))/2)*scale]; });
            const segs=panel.segments||[], right=panel.right_angles||[], lens=panel.lengths||[], angleLabels=panel.angle_labels||[];
            if (segs.length>6 || right.length>2 || lens.length>3 || !Array.isArray(angleLabels) || angleLabels.length>2) return '';
            const known = (k) => keys.includes(k);
            if (!segs.every(a => Array.isArray(a) && a.length===2 && a.every(known))
                || !right.every(a => Array.isArray(a) && a.length===3 && a.every(known))
                || !lens.every(a => Array.isArray(a) && a.length===3 && known(a[0]) && known(a[1]) && /^\d{1,4}$/.test(a[2]))) return '';
            const vec=(from,to,len) => {
                const x=to[0]-from[0], y=to[1]-from[1], size=Math.hypot(x,y);
                return !size ? [0,0] : [x*len/size,y*len/size];
            };
            const line=(a,b)=> '<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'"/>';
            const txt=(x,y,t)=> '<text x="'+x+'" y="'+y+'" text-anchor="middle">'+escapeXml(t)+'</text>';
            let content=segs.map(([a,b])=>line(uv[a],uv[b])).join('');
            content+=right.map(([a,b,c])=>{
                const o=uv[b], u=vec(o,uv[a],10),v=vec(o,uv[c],10),sum=(p,q)=>[p[0]+q[0],p[1]+q[1]];
                return line(sum(o,u),sum(sum(o,u),v))+line(sum(sum(o,u),v),sum(o,v)); }).join('');
            const center=keys.map(k=>uv[k]).reduce((a,b)=>[a[0]+b[0]/keys.length,a[1]+b[1]/keys.length],[0,0]);
            content+=keys.map(k=>{ const p=uv[k],v=vec(center,p,17);return txt(p[0]+v[0],p[1]+v[1]+4,k); }).join('');
            content+=lens.map(([a,b,t])=>{
                const p=[(uv[a][0]+uv[b][0])/2,(uv[a][1]+uv[b][1])/2],v=vec(center,p,14);
                return txt(p[0]+v[0],p[1]+v[1]+4,t); }).join('');
            for (const item of angleLabels) {
                if (!Array.isArray(item) || item.length!==4 || !item.slice(0,3).every(known)
                    || !/^\d{1,2}(?:\.5)?$/.test(item[3])) return '';
                const [a,b,c,value]=item, o=uv[b], u=vec(o,uv[a],25), v=vec(o,uv[c],25);
                const sum=[u[0]+v[0],u[1]+v[1]], displacement=vec([0,0],sum,35);
                const start=[o[0]+u[0],o[1]+u[1]], end=[o[0]+v[0],o[1]+v[1]];
                const sweep=(u[0]*v[1]-u[1]*v[0])>0 ? 1 : 0;
                content+='<path fill="none" stroke="#172554" d="M '+start.join(' ')+' A 25 25 0 0 '+sweep+' '+end.join(' ')+'"/>';
                content+=txt(o[0]+displacement[0],o[1]+displacement[1]-9,value+'&#176;').replace('&amp;#176;','&#176;');
            }
            if (spec.panels.length>1) content+=txt(95,160,'('+(i+1)+')');
            svgPanels.push('<g transform="translate('+(190*i)+',0)">'+content+'</g>');
        }
        return '<svg xmlns="http://www.w3.org/2000/svg" role="img" class="gh-u10-triangle-families" viewBox="0 0 '+(190*svgPanels.length)+' 170">'
             + '<style>.gh-u10-triangle-families line{stroke:#172554;stroke-width:2}.gh-u10-triangle-families text{fill:#111827;font:14px Arial}</style>'
             + svgPanels.join('')+'</svg>';
    }

    function createScatterPracticeGrid(spec) {
        const {x_max, y_max} = spec;
        if (![x_max,y_max].every(n=>Number.isInteger(n) && n>=2 && n<=24)) return '';
        const left=38, bottom=194, width=299, height=166;
        const dx=width/x_max, dy=height/y_max;
        const line=(x1,y1,x2,y2,color)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+color+'"/>';
        const text=(x,y,t)=>'<text x="'+x+'" y="'+y+'">'+t+'</text>';
        const tickX=x_max>11 ? 2 : 1, tickY=y_max>11 ? 2 : 1;
        let grid='', labels=text(25,209,0)+text(344,200,'x')+text(28,22,'y');
        for (let i=1;i<=x_max;i++) {
            const x=left+i*dx;
            grid+=line(x,bottom,x,bottom-height,'#cbd5e1');
            if (i%tickX===0) labels+=text(x-5,bottom+15,i);
        }
        for (let i=1;i<=y_max;i++) {
            const y=bottom-i*dy;
            grid+=line(left,y,left+width,y,'#cbd5e1');
            if (i%tickY===0) labels+=text(i<10?23:16,y+4,i);
        }
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 220" role="img" aria-label="散布圖作答座標格">'
            +grid+line(left,bottom,left+width+4,bottom,'#1e3a8a')+line(left,bottom,left,bottom-height-6,'#1e3a8a')
            +'<g font-family="sans-serif" font-size="12" fill="#1e3a8a">'+labels+'</g></svg>';
    }
    function createSvgMarkup(spec) {
        if (spec && spec.version === 1 && spec.type === "gh_u10_point_segments") return createGhU10PointSegments(spec);
        if (spec && spec.version===1 && spec.type === "gh_u12_aperture") return createGhU12Aperture(spec);
        if (spec && spec.version === 1 && spec.type === 'gh_scatter_blank_grid') return createScatterPracticeGrid(spec);
        if (spec && spec.version === 1 && spec.type === 'gh_u12_geometry') return createGhU12Svg(spec);
        if (!isTriangleSpec(spec)) return '';
        const parameters = spec.parameters || {};
        const angles = parameters.angles_deg || {};
        const sides = parameters.sides || {};
        const show = spec.show || {};
        const shownAngles = Array.isArray(show.angles) ? show.angles : [];
        const shownSides = Array.isArray(show.sides) ? show.sides : [];
        const unknownSides = Array.isArray(show.unknown_sides) ? show.unknown_sides : [];
        const sideVertices = spec.side_vertices || {};
        const sideOffsets = { a: { x: 10, y: -8 }, b: { x: 0, y: 21 }, c: { x: -25, y: -5 } };
        function sideLabelPosition(side) {
            const names = sideVertices[side];
            if (!Array.isArray(names) || names.length !== 2 || !POINTS[names[0]] || !POINTS[names[1]]) return null;
            const first = POINTS[names[0]];
            const second = POINTS[names[1]];
            const offset = sideOffsets[side] || { x: 0, y: 0 };
            return { x: (first.x + second.x) / 2 + offset.x, y: (first.y + second.y) / 2 + offset.y };
        }
        const anglePosition = {
            A: { x: 68, y: 176 }, B: { x: 121, y: 62 }, C: { x: 262, y: 183 }
        };
        const labels = [];
        shownAngles.forEach(function (vertex) {
            if (angles[vertex] === undefined) return;
            const p = anglePosition[vertex];
            labels.push(`<text class="triangle-angle" x="${p.x}" y="${p.y}">${escapeXml(angles[vertex])}°</text>`);
        });
        shownSides.forEach(function (side) {
            if (sides[side] === undefined) return;
            const p = sideLabelPosition(side);
            if (!p) return;
            labels.push(`<text class="triangle-side" x="${p.x}" y="${p.y}">${escapeXml(side)} = ${escapeXml(sides[side])}</text>`);
        });
        unknownSides.forEach(function (side) {
            const p = sideLabelPosition(side);
            if (!p) return;
            labels.push(`<text class="triangle-unknown" x="${p.x}" y="${p.y}">${escapeXml(side)} = ?</text>`);
        });
        const vertices = Object.keys(POINTS).map(function (name) {
            const p = POINTS[name];
            return `<circle cx="${p.x}" cy="${p.y}" r="3.5"/><text class="triangle-vertex" x="${p.labelX}" y="${p.labelY}">${name}</text>`;
        }).join('');
        return `<svg class="deterministic-triangle" viewBox="0 0 380 235" role="img" aria-label="依題目參數繪製的三角形 ABC" xmlns="http://www.w3.org/2000/svg">`
            + '<style>.deterministic-triangle{display:block;max-width:100%;max-height:100%}.deterministic-triangle polygon{fill:#eff6ff;stroke:#172554;stroke-width:3}.deterministic-triangle circle{fill:#172554}.deterministic-triangle text{font-family:Arial,"Noto Sans TC",sans-serif;fill:#111827;font-size:17px}.deterministic-triangle .triangle-vertex{font-weight:700;font-size:19px}.deterministic-triangle .triangle-unknown{fill:#b91c1c;font-weight:700}</style>'
            + '<polygon points="45,190 118,35 330,190"/>' + vertices + labels.join('') + '</svg>';
    }

    function render(container, spec) {
        const markup = createSvgMarkup(spec);
        if (!container || !markup) return false;
        container.innerHTML = markup;
        container.style.display = 'block';
        return true;
    }

    return { isTriangleSpec, createSvgMarkup, render };
}));
