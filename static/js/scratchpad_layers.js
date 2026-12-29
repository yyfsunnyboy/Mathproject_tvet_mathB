(function (root, factory) {
    const api = factory(root);
    if (typeof module === 'object' && module.exports) {
        module.exports = api;
    }
    if (root) {
        root.ScratchpadBackgroundLayer = api;
    }
}(typeof globalThis !== 'undefined' ? globalThis : this, function (root) {
    'use strict';

    const REGION_EDGE_PADDING = 14;
    const REGION_WIDTH_RATIO = 0.7;
    const REGION_HEIGHT_RATIO = 0.68;
    const IMAGE_OPACITY = 0.86;
    // Wide canvases (desktop / tablet) draw a single question figure at about 2/3
    // of the reference region so more of the canvas stays free for writing.
    const WIDE_FIGURE_SCALE = 0.67;
    const WIDE_FIGURE_MIN_CANVAS_WIDTH = 560;

    let compactQuestionFigure = true;
    let storedQuestionImageTopAlign = false;
    let storedVisualSpec = null;
    let storedQuestionImage = null;
    let storedImageSource = null;
    let storedQuestionImages = [];
    let storedImageSources = [];
    let storedReferenceDiagram = false;
    let lastRenderBounds = null;
    let lastRenderMeta = null;

    function computeQuestionBackgroundRegion(canvasWidth, canvasHeight, edgePadding) {
        const pad = Number.isFinite(edgePadding) ? edgePadding : REGION_EDGE_PADDING;
        const cw = Math.max(1, Number(canvasWidth) || 1);
        const ch = Math.max(1, Number(canvasHeight) || 1);
        const quadrantWidth = cw * REGION_WIDTH_RATIO;
        const quadrantHeight = ch * REGION_HEIGHT_RATIO;
        return {
            x: pad,
            y: pad,
            width: Math.max(1, quadrantWidth - pad),
            height: Math.max(1, quadrantHeight - pad),
            edgePadding: pad,
            quadrantWidth: quadrantWidth,
            quadrantHeight: quadrantHeight,
            canvasWidth: cw,
            canvasHeight: ch
        };
    }

    // Drawing answers use the figure as their answer surface and keep full size.
    function setCompactQuestionFigure(enabled) {
        compactQuestionFigure = enabled !== false;
    }

    function isTallSingleStoredImage() {
        const images = storedQuestionImages.length
            ? storedQuestionImages
            : (storedQuestionImage ? [storedQuestionImage] : []);
        if (images.length !== 1) return false;
        const image = images[0];
        const width = Number(image && image.naturalWidth) || 0;
        const height = Number(image && image.naturalHeight) || 0;
        return width > 0 && height > width * 1.12;
    }

    function computeQuestionFigureRegion(canvasWidth, canvasHeight, edgePadding) {
        const region = computeQuestionBackgroundRegion(canvasWidth, canvasHeight, edgePadding);
        // Tall textbook crops keep the full reference quadrant so edge labels
        // (e.g. vertex B) remain readable; wide short canvases stay compact.
        if (
            !compactQuestionFigure
            || region.canvasWidth < WIDE_FIGURE_MIN_CANVAS_WIDTH
            || isTallSingleStoredImage()
        ) {
            return region;
        }
        const quadrantWidth = region.quadrantWidth * WIDE_FIGURE_SCALE;
        const quadrantHeight = region.quadrantHeight * WIDE_FIGURE_SCALE;
        return Object.assign({}, region, {
            width: Math.max(1, quadrantWidth - region.edgePadding),
            height: Math.max(1, quadrantHeight - region.edgePadding),
            quadrantWidth: quadrantWidth,
            quadrantHeight: quadrantHeight,
            figureScale: WIDE_FIGURE_SCALE
        });
    }

    function polarReadingVisual(payload) {
        const names = {
            polar_plot_read_ab: ['A', 'B'],
            polar_plot_read_cd: ['C', 'D']
        }[payload && payload.problem_type_id];
        const spec = payload && payload.visual_spec;
        if (!names || payload.skill_id !== 'gh_ConversionBetweenRectangularAndPolarCoordinates'
                || !spec || spec.kind !== 'coordinate_plane' || !Array.isArray(spec.points)) return null;
        if (!names.every(name => spec.points.some(point => point && point.label === name))) return null;
        return {
            ...spec,
            readable_polar_reference: true,
            points: spec.points.filter(point => point && (point.label_only === true || names.includes(point.label)))
        };
    }

    function computePolarFigureRegion(canvasWidth, canvasHeight) {
        const base = computeFullCanvasRegion(canvasWidth, canvasHeight, 12);
        const side = Math.min(base.width, base.height, canvasWidth < 460 ? 268 : 340);
        return {...base, width: side, height: side,
            x: canvasWidth < 460 ? Math.max(base.x, (canvasWidth - side) / 2) : base.x};
    }

    function computeFullCanvasRegion(canvasWidth, canvasHeight, edgePadding) {
        const pad = Number.isFinite(edgePadding) ? edgePadding : REGION_EDGE_PADDING;
        const cw = Math.max(1, Number(canvasWidth) || 1);
        const ch = Math.max(1, Number(canvasHeight) || 1);
        return {
            x: pad,
            y: pad,
            width: Math.max(1, cw - pad * 2),
            height: Math.max(1, ch - pad * 2),
            edgePadding: pad,
            quadrantWidth: cw,
            quadrantHeight: ch,
            canvasWidth: cw,
            canvasHeight: ch
        };
    }

    function computeImageGrid(imageCount, canvasWidth, canvasHeight, edgePadding) {
        const count = Math.max(0, Math.floor(Number(imageCount) || 0));
        const region = computeFullCanvasRegion(canvasWidth, canvasHeight, edgePadding);
        if (!count) {
            return { cols: 0, rows: 0, cells: [], region: region };
        }
        const gap = 12;
        const cols = count === 1 ? 1 : (region.width < 520 ? 1 : Math.min(2, count));
        const rows = Math.ceil(count / cols);
        const cellWidth = Math.max(1, (region.width - gap * (cols - 1)) / cols);
        const cellHeight = Math.max(1, (region.height - gap * (rows - 1)) / rows);
        const cells = [];
        for (let index = 0; index < count; index += 1) {
            const col = index % cols;
            const row = Math.floor(index / cols);
            cells.push({
                x: region.x + col * (cellWidth + gap),
                y: region.y + row * (cellHeight + gap),
                width: cellWidth,
                height: cellHeight
            });
        }
        return { cols: cols, rows: rows, cells: cells, region: region, gap: gap };
    }

    function computeContainRect(naturalWidth, naturalHeight, regionWidth, regionHeight, innerPadding, regionOffsetX, regionOffsetY) {
        const pad = Number.isFinite(innerPadding) ? innerPadding : REGION_EDGE_PADDING;
        const baseX = Number.isFinite(regionOffsetX) ? regionOffsetX : 0;
        const baseY = Number.isFinite(regionOffsetY) ? regionOffsetY : 0;
        const innerWidth = Math.max(1, regionWidth - pad * 2);
        const innerHeight = Math.max(1, regionHeight - pad * 2);
        const nw = Math.max(1, Number(naturalWidth) || 1);
        const nh = Math.max(1, Number(naturalHeight) || 1);
        const scale = Math.min(innerWidth / nw, innerHeight / nh);
        const drawWidth = nw * scale;
        const drawHeight = nh * scale;
        return {
            x: baseX + pad + (innerWidth - drawWidth) / 2,
            y: baseY + pad + (innerHeight - drawHeight) / 2,
            width: drawWidth,
            height: drawHeight,
            scale: scale
        };
    }

    function setLastRenderBounds(bounds) {
        lastRenderBounds = bounds || null;
    }

    function getLastRenderBounds() {
        return lastRenderBounds;
    }

    function getLastRenderMeta() {
        return lastRenderMeta;
    }

    function setLastRenderMeta(meta) {
        lastRenderMeta = meta || null;
    }

    function measureBackgroundContentBounds(ctx, cssWidth, cssHeight, threshold) {
        if (!ctx || !ctx.canvas || typeof ctx.getImageData !== 'function') {
            return null;
        }
        const canvas = ctx.canvas;
        let sampleW = Math.max(1, Math.floor(cssWidth));
        let sampleH = Math.max(1, Math.floor(cssHeight));
        let sampleCtx = ctx;
        if (sampleW !== canvas.width || sampleH !== canvas.height) {
            if (typeof document !== 'undefined' && document.createElement) {
                const off = document.createElement('canvas');
                off.width = sampleW;
                off.height = sampleH;
                const offCtx = off.getContext('2d');
                if (!offCtx) {
                    return null;
                }
                offCtx.drawImage(canvas, 0, 0, sampleW, sampleH);
                sampleCtx = offCtx;
            } else {
                sampleW = canvas.width;
                sampleH = canvas.height;
            }
        }
        let imageData;
        try {
            imageData = sampleCtx.getImageData(0, 0, sampleW, sampleH);
        } catch (_err) {
            return null;
        }
        const data = imageData.data;
        const limit = Number.isFinite(threshold) ? threshold : 248;
        let minX = sampleW;
        let minY = sampleH;
        let maxX = 0;
        let maxY = 0;
        let found = false;
        for (let y = 0; y < sampleH; y += 1) {
            for (let x = 0; x < sampleW; x += 1) {
                const index = (y * sampleW + x) * 4;
                if (data[index] < limit || data[index + 1] < limit || data[index + 2] < limit) {
                    found = true;
                    minX = Math.min(minX, x);
                    minY = Math.min(minY, y);
                    maxX = Math.max(maxX, x);
                    maxY = Math.max(maxY, y);
                }
            }
        }
        if (!found) {
            return null;
        }
        return {
            minX: minX,
            minY: minY,
            maxX: maxX,
            maxY: maxY,
            width: maxX - minX + 1,
            height: maxY - minY + 1
        };
    }

    function resetQuestionBackground() {
        storedQuestionImageTopAlign = false;
        storedReferenceDiagram = false;
        storedVisualSpec = null;
        storedQuestionImage = null;
        storedImageSource = null;
        storedQuestionImages = [];
        storedImageSources = [];
        lastRenderBounds = null;
        lastRenderMeta = null;
    }

    function hasQuestionBackground() {
        return Boolean(storedVisualSpec || storedQuestionImage);
    }

    function getStoredBackground() {
        return {
            visualSpec: storedVisualSpec,
            questionImage: storedQuestionImage,
            imageSource: storedImageSource,
            questionImages: storedQuestionImages.slice(),
            imageSources: storedImageSources.slice(),
            lastRenderBounds: lastRenderBounds,
            lastRenderMeta: lastRenderMeta
        };
    }

    function paintBackgroundBase(ctx, width, height) {
        ctx.clearRect(0, 0, width, height);
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, width, height);
    }

    function drawStoredImageBackground(ctx, cssWidth, cssHeight) {
        const images = storedQuestionImages.length
            ? storedQuestionImages
            : (storedQuestionImage ? [storedQuestionImage] : []);
        if (!images.length || !ctx) {
            return false;
        }
        const isMulti = images.length > 1;
        const region = isMulti || !compactQuestionFigure
            ? computeFullCanvasRegion(cssWidth, cssHeight)
            : computeQuestionFigureRegion(cssWidth, cssHeight);
        const grid = isMulti ? computeImageGrid(images.length, cssWidth, cssHeight) : null;
        const rects = images.map(function (image, index) {
            if (storedReferenceDiagram && !isMulti) {
                const width = cssWidth <= 760
                    ? Math.min(240, cssWidth * 0.45)
                    : Math.min(300, cssWidth * 0.32);
                const height = Math.min(220, width * image.naturalHeight / image.naturalWidth);
                return { x: 24, y: 24, width: width, height: height, scale: width / image.naturalWidth };
            }
            const cell = isMulti ? grid.cells[index] : region;
            const rect = computeContainRect(
                image.naturalWidth,
                image.naturalHeight,
                cell.width,
                cell.height,
                isMulti ? 6 : region.edgePadding,
                cell.x,
                cell.y
            );
            if (storedQuestionImageTopAlign && !isMulti) rect.y = cell.y + region.edgePadding;
            return rect;
        });
        ctx.save();
        ctx.globalAlpha = IMAGE_OPACITY;
        rects.forEach(function (rect, index) {
            ctx.drawImage(images[index], rect.x, rect.y, rect.width, rect.height);
        });
        ctx.restore();
        const minX = Math.min.apply(null, rects.map(function (rect) { return rect.x; }));
        const minY = Math.min.apply(null, rects.map(function (rect) { return rect.y; }));
        const maxX = Math.max.apply(null, rects.map(function (rect) { return rect.x + rect.width; }));
        const maxY = Math.max.apply(null, rects.map(function (rect) { return rect.y + rect.height; }));
        setLastRenderBounds({
            minX: minX,
            minY: minY,
            maxX: maxX,
            maxY: maxY,
            width: maxX - minX,
            height: maxY - minY
        });
        setLastRenderMeta({
            scaleMode: isMulti ? 'multi_image_contain' : 'image_contain',
            equalUnits: false,
            imageCount: images.length,
            imageScales: rects.map(function (rect) { return rect.scale; }),
            gridCols: isMulti ? grid.cols : 1,
            gridRows: isMulti ? grid.rows : 1
        });
        return true;
    }

    function drawKangxuan11NumberLine(ctx, spec, width, height) {
        const span = Number(spec?.x_range?.[1]) - Number(spec?.x_range?.[0]);
        if (!ctx || !(span > 0) || width < 32 || height < 32) return false;
        ctx.save();
        const mapX = x => 15 + (width - 30) * (Number(x) - spec.x_range[0]) / span;
        const frog = spec.kangxuan_33_frog_axis === true;
        const middle = Math.min(frog ? 84 : 45, height * (frog ? 0.68 : 0.5));
        const mapY = y => middle - Number(y) * Math.min(frog ? 12 : 58, height * 0.6);
        for (const line of spec.lines || []) {
            if (!Array.isArray(line.through_points) || line.through_points.length !== 2) continue;
            const [start,end] = line.through_points;
            ctx.beginPath();
            ctx.strokeStyle = line.color || '#334155';
            ctx.lineWidth = start[0] === end[0] ? 1.4 : 2;
            ctx.moveTo(mapX(start[0]),mapY(start[1]));
            ctx.lineTo(mapX(end[0]),mapY(end[1]));
            ctx.stroke();
        }
        if (spec.kangxuan_12_movement_axis || frog) {
            const end = mapX(spec.x_range[1]), y = mapY(0);
            ctx.beginPath();
            ctx.strokeStyle = '#334155';
            ctx.lineWidth = 2;
            ctx.moveTo(end-8,y-5);
            ctx.lineTo(end,y);
            ctx.lineTo(end-8,y+5);
            ctx.stroke();
        }
        if (frog) {
            for (const arrow of spec.arrows || []) {
                const x1 = mapX(arrow.start[0]), x2 = mapX(arrow.end[0]);
                const y = mapY(arrow.start[1]), head = Math.sign(x2 - x1) * 7;
                ctx.beginPath();
                ctx.strokeStyle = arrow.color || '#334155';
                ctx.lineWidth = 2;
                ctx.moveTo(x1,y);
                ctx.lineTo(x2,y);
                ctx.lineTo(x2-head,y-4);
                ctx.moveTo(x2,y);
                ctx.lineTo(x2-head,y+4);
                ctx.stroke();
            }
        }
        if (spec.junior_workbook_read_numberline) {
            const segment = spec.junior_workbook_read_numberline;
            const lo = Number(segment.lower), hi = Number(segment.upper);
            if (Number.isFinite(lo) && Number.isFinite(hi) && hi > lo) {
                ctx.strokeStyle = '#1d4ed8';
                ctx.lineWidth = 3.5;
                ctx.beginPath();
                ctx.moveTo(mapX(lo), middle);
                ctx.lineTo(mapX(hi), middle);
                ctx.stroke();
                for (const [value, closed] of [[lo, segment.lower_closed], [hi, segment.upper_closed]]) {
                    ctx.beginPath();
                    ctx.arc(mapX(value), middle, 5.0, 0, Math.PI * 2);
                    ctx.fillStyle = closed ? '#1d4ed8' : '#fff';
                    ctx.fill();
                    ctx.stroke();
                }
            }
        }
        const labelStep = spec.kangxuan_12_movement_axis ? Math.max(1,Math.ceil(23*span/(width-30))) : 1;
        const endpoints = frog ? (spec.points || []).filter(point => /^[AB]$/.test(point.label)).map(point => Number(point.x)) : [];
        let previousTick = -Infinity;
        for (const point of spec.points || []) {
            if (frog && point.label_only && !/^[AB]$/.test(point.label)
                && !endpoints.includes(Number(point.x)) && Number(point.x) !== 0) {
                const tick = mapX(point.x);
                if ([0,...endpoints].some(x => Math.abs(mapX(x)-tick) < 21) || Math.abs(tick-previousTick) < 21) continue;
                previousTick = tick;
            }
            if (point.label_only && labelStep > 1 && Number(point.x)%labelStep !== 0) continue;
            const x = mapX(point.x);
            if (!point.label_only) {
                ctx.fillStyle = '#1e3a8a';
                ctx.beginPath();
                ctx.arc(x, mapY(point.y), 3.5, 0, Math.PI * 2);
                ctx.fill();
            }
            if (!point.label) continue;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = point.label_only ? (width < 480 ? '12px sans-serif' : '14px sans-serif') : '600 15px sans-serif';
            ctx.fillStyle = point.label_only ? '#334155' : '#1e3a8a';
            ctx.fillText(String(point.label), x, frog && point.label_only ? (/^[AB]$/.test(point.label) ? middle-20 : middle+22)
                : point.label_only ? Math.min(height-7,middle+34) : Math.max(12,middle-21));
        }
        ctx.restore();
        return true;
    }

    function drawStoredVisualSpecBackground(ctx, cssWidth, cssHeight, visualRuntime) {
        const runtime = visualRuntime || (root && root.VisualSpecRuntime);
        if (!storedVisualSpec || !runtime || !runtime.renderToCanvas || !ctx) {
            return false;
        }
        if (storedVisualSpec.kangxuan_11_writable_number_line === true) {
            const ok = drawKangxuan11NumberLine(ctx, storedVisualSpec, cssWidth, Math.min(storedVisualSpec.kangxuan_33_frog_axis ? 130 : 96, cssHeight));
            const maxY = storedVisualSpec.kangxuan_33_frog_axis ? Math.min(114,cssHeight) : 84;
            setLastRenderBounds(ok ? {minX:15,minY:12,maxX:cssWidth-15,maxY,width:cssWidth-30,height:maxY-12} : null);
            setLastRenderMeta(ok ? {scaleMode:'kangxuan_11_number_line_full_width',equalUnits:true} : null);
            return ok;
        }
        const isMulti = runtime.isMultiFigureSpec && runtime.isMultiFigureSpec(storedVisualSpec);
        const region = storedVisualSpec.readable_polar_reference
            ? computePolarFigureRegion(cssWidth, cssHeight)
            : storedVisualSpec.kangxuan_33_geometry === true
                ? computeFullCanvasRegion(cssWidth, Math.min(cssHeight, Math.max(200, cssWidth * 0.74), 320), 10)
            : isMulti ? computeFullCanvasRegion(cssWidth, cssHeight)
            : storedVisualSpec.junior_workbook_readable_diagram === true
                ? computeFullCanvasRegion(cssWidth, Math.min(cssHeight, Math.max(240, cssWidth * 0.82)), 10)
            : (storedVisualSpec.point_only_question === true || storedVisualSpec.blank_drawing_plane === true) && cssWidth < 500
                ? computeFullCanvasRegion(cssWidth, Math.min(cssHeight, Math.max(240, cssWidth * 0.82)), 10)
            : computeQuestionFigureRegion(cssWidth, cssHeight);
        const ok = runtime.renderToCanvas(ctx.canvas, storedVisualSpec, {
            width: cssWidth,
            height: cssHeight,
            layoutRegion: region,
            padding: isMulti ? 12 : Math.min(region.edgePadding, 10),
            manageCanvasSize: false,
            backgroundFill: null,
            visualOpacity: isMulti ? 0.95 : 0.88
        });
        const measured = measureBackgroundContentBounds(ctx, cssWidth, cssHeight);
        const tracked = runtime.getLastRenderBounds && runtime.getLastRenderBounds();
        const trackedMeta = runtime.getLastRenderMeta && runtime.getLastRenderMeta();
        if (tracked) {
            setLastRenderBounds(tracked);
        } else if (measured) {
            setLastRenderBounds(measured);
        }
        if (trackedMeta) {
            setLastRenderMeta(trackedMeta);
        }
        return ok;
    }

    function redrawQuestionBackground(backgroundCtx, cssWidth, cssHeight, visualRuntime) {
        if (!backgroundCtx || !backgroundCtx.canvas) {
            return false;
        }
        const width = Math.max(1, Number(cssWidth) || backgroundCtx.canvas.clientWidth || 1);
        const height = Math.max(1, Number(cssHeight) || backgroundCtx.canvas.clientHeight || 1);
        paintBackgroundBase(backgroundCtx, width, height);
        if (storedVisualSpec) {
            return drawStoredVisualSpecBackground(backgroundCtx, width, height, visualRuntime);
        }
        if (storedQuestionImage) {
            return drawStoredImageBackground(backgroundCtx, width, height);
        }
        setLastRenderBounds(null);
        setLastRenderMeta(null);
        return false;
    }

    function clearBackgroundCanvas(backgroundCtx, cssWidth, cssHeight) {
        if (!backgroundCtx) {
            return;
        }
        const width = Math.max(1, Number(cssWidth) || backgroundCtx.canvas.clientWidth || 1);
        const height = Math.max(1, Number(cssHeight) || backgroundCtx.canvas.clientHeight || 1);
        paintBackgroundBase(backgroundCtx, width, height);
        setLastRenderBounds(null);
        setLastRenderMeta(null);
    }

    function setVisualSpecBackground(visualSpec, backgroundCtx, cssWidth, cssHeight, visualRuntime) {
        const runtime = visualRuntime || (root && root.VisualSpecRuntime);
        if (!runtime || !runtime.isVisualSpecRenderable || !runtime.isVisualSpecRenderable(visualSpec)) {
            storedVisualSpec = null;
            storedQuestionImage = null;
            storedImageSource = null;
            storedQuestionImages = [];
            storedImageSources = [];
            if (backgroundCtx) {
                clearBackgroundCanvas(backgroundCtx, cssWidth, cssHeight);
            }
            return false;
        }
        storedVisualSpec = visualSpec || null;
        storedQuestionImage = null;
        storedImageSource = null;
        storedQuestionImages = [];
        storedImageSources = [];
        if (!backgroundCtx) {
            return false;
        }
        return redrawQuestionBackground(backgroundCtx, cssWidth, cssHeight, visualRuntime);
    }

    function setImageBackground(image, imageSource, backgroundCtx, cssWidth, cssHeight) {
        return setImagesBackground(
            image ? [image] : [],
            imageSource ? [imageSource] : [],
            backgroundCtx,
            cssWidth,
            cssHeight
        );
    }

    function setImagesBackground(images, imageSources, backgroundCtx, cssWidth, cssHeight, options) {
        storedQuestionImageTopAlign = options?.topAlign === true;
        storedReferenceDiagram = false;
        storedQuestionImages = Array.isArray(images) ? images.filter(Boolean) : [];
        storedImageSources = Array.isArray(imageSources) ? imageSources.filter(Boolean) : [];
        storedQuestionImage = storedQuestionImages[0] || null;
        storedImageSource = storedImageSources[0] || null;
        storedVisualSpec = null;
        if (!backgroundCtx || !storedQuestionImages.length) {
            return false;
        }
        return redrawQuestionBackground(backgroundCtx, cssWidth, cssHeight, null);
    }

    function loadImageBackground(imageSource) {
        return new Promise(function (resolve, reject) {
            if (!imageSource || String(imageSource).trim() === '') {
                resolve(null);
                return;
            }
            const img = new Image();
            img.onload = function () {
                resolve(img);
            };
            img.onerror = function (err) {
                reject(err || new Error('question image load failed'));
            };
            img.src = imageSource;
        });
    }

    function setReferenceDiagramBackground(image, backgroundCtx, cssWidth, cssHeight) {
        storedQuestionImages = image ? [image] : [];
        storedQuestionImage = image || null;
        storedImageSources = [];
        storedImageSource = null;
        storedVisualSpec = null;
        storedReferenceDiagram = true;
        return redrawQuestionBackground(backgroundCtx, cssWidth, cssHeight, null);
    }

    function loadImageBackgrounds(imageSources) {
        const sources = Array.isArray(imageSources) ? imageSources.filter(Boolean) : [];
        return Promise.all(sources.map(loadImageBackground));
    }

    function hideQuestionMediaContainer(container) {
        if (!container) {
            return;
        }
        container.innerHTML = '';
        container.style.display = 'none';
    }

    function extractImagesFromPayload(payload) {
        if (!payload || typeof payload !== 'object') {
            return [];
        }
        const candidates = [];
        function add(value) {
            const source = String(value || '').trim();
            if (!source) return;
            // Inline assets may be repeated as a raw image or a data URL.
            const inline = /^data:image\/[^;,]+;base64,(.*)$/is.exec(source);
            const bareImage = /^(?:iVBORw0KGgo|\/9j\/|R0lGOD|UklGR)[A-Za-z0-9+/\s]*={0,2}$/.test(source);
            const key = inline ? inline[1].replace(/\s/g, '')
                : bareImage ? source.replace(/\s/g, '') : source.replace(/^\/+/, '');
            if (!candidates.some(function (item) { return item.key === key; })) {
                candidates.push({ key: key, source: source });
            }
        }
        function addObject(item) {
            if (!item || typeof item !== 'object') return;
            add(item.url || item.src || item.image_url || item.image_base64
                || item.value || item.asset_path || item.display_path || item.path);
        }

        add(payload.image_base64);
        add(payload.image_url);
        const visualSpec = payload.visual_spec;
        if (visualSpec && typeof visualSpec === 'object') {
            addObject(visualSpec);
        }
        const tableData = payload.table_data;
        if (tableData && typeof tableData === 'object') {
            addObject(tableData);
        }
        if (Array.isArray(payload.image_assets)) {
            payload.image_assets.forEach(addObject);
        }
        if (Array.isArray(payload.figure_media) && (/^m4a_u0[12]_/.test(String(payload.problem_type_id || '')) || /^m4a_u03_/.test(String(payload.problem_type_id || '')) || /^m4a_u04_/.test(String(payload.problem_type_id || '')) || /^m4a_u05_/.test(String(payload.problem_type_id || '')) || /^m4a_u06_/.test(String(payload.problem_type_id || '')) || /^m4a_u07_/.test(String(payload.problem_type_id || '')) || /^m4a_u08_/.test(String(payload.problem_type_id || '')))) {
            payload.figure_media.forEach(addObject);
        }
        if (payload.visual_aids) {
            if (typeof payload.visual_aids === 'string') {
                add(payload.visual_aids);
            } else if (Array.isArray(payload.visual_aids)) {
                payload.visual_aids.forEach(addObject);
            } else {
                addObject(payload.visual_aids);
            }
        }
        return candidates.map(function (item) { return item.source; });
    }

    function extractImageFromPayload(payload) {
        const images = extractImagesFromPayload(payload);
        return images[0] || '';
    }

    function shouldRenderBackgroundForPayload(payload, visualRuntime) {
        const runtime = visualRuntime || (root && root.VisualSpecRuntime);
        if (!payload || typeof payload !== 'object') {
            return { kind: 'none' };
        }
        const visualSpec = payload.visual_spec;
        if (runtime && runtime.isVisualSpecRenderable && runtime.isVisualSpecRenderable(visualSpec)) {
            return { kind: 'visual_spec', visualSpec: visualSpec };
        }
        const rawImages = extractImagesFromPayload(payload);
        if (rawImages.length) {
            return {
                kind: rawImages.length > 1 ? 'multi_image' : 'image',
                rawImage: rawImages[0],
                rawImages: rawImages
            };
        }
        return { kind: 'none' };
    }

    function clearInkLayer(ctx, cssWidth, cssHeight) {
        if (!ctx) {
            return;
        }
        const width = Math.max(1, Number(cssWidth) || 1);
        const height = Math.max(1, Number(cssHeight) || 1);
        ctx.clearRect(0, 0, width, height);
    }

    function validateQuadrantBounds(bounds, cssWidth, cssHeight, edgePadding, layoutRegion) {
        if (!bounds) {
            return { ok: false, reason: 'missing-bounds' };
        }
        const region = layoutRegion || computeQuestionBackgroundRegion(cssWidth, cssHeight, edgePadding);
        const pad = region.edgePadding;
        const checks = {
            minXAtLeastPadding: bounds.minX >= region.x - 2,
            minYAtLeastPadding: bounds.minY >= region.y - 2,
            widthWithinHalf: bounds.width <= region.quadrantWidth + 1,
            heightWithinHalf: bounds.height <= region.quadrantHeight + 1,
            maxXWithinQuadrant: bounds.maxX <= region.x + region.width + 2,
            maxYWithinQuadrant: bounds.maxY <= region.y + region.height + 2
        };
        checks.ok = Object.keys(checks).every(function (key) {
            return key === 'ok' || checks[key] === true;
        });
        return checks;
    }

    return {
        REGION_EDGE_PADDING: REGION_EDGE_PADDING,
        REGION_WIDTH_RATIO: REGION_WIDTH_RATIO,
        REGION_HEIGHT_RATIO: REGION_HEIGHT_RATIO,
        IMAGE_OPACITY: IMAGE_OPACITY,
        WIDE_FIGURE_SCALE: WIDE_FIGURE_SCALE,
        WIDE_FIGURE_MIN_CANVAS_WIDTH: WIDE_FIGURE_MIN_CANVAS_WIDTH,
        computeQuestionBackgroundRegion: computeQuestionBackgroundRegion,
        computeQuestionFigureRegion: computeQuestionFigureRegion,
        setCompactQuestionFigure: setCompactQuestionFigure,
        polarReadingVisual: polarReadingVisual,
        computePolarFigureRegion: computePolarFigureRegion,
        computeFullCanvasRegion: computeFullCanvasRegion,
        computeImageGrid: computeImageGrid,
        computeContainRect: computeContainRect,
        measureBackgroundContentBounds: measureBackgroundContentBounds,
        validateQuadrantBounds: validateQuadrantBounds,
        getLastRenderBounds: getLastRenderBounds,
        getLastRenderMeta: getLastRenderMeta,
        resetQuestionBackground: resetQuestionBackground,
        hasQuestionBackground: hasQuestionBackground,
        getStoredBackground: getStoredBackground,
        redrawQuestionBackground: redrawQuestionBackground,
        clearBackgroundCanvas: clearBackgroundCanvas,
        drawKangxuan11NumberLine: drawKangxuan11NumberLine,
        setVisualSpecBackground: setVisualSpecBackground,
        setImageBackground: setImageBackground,
        setImagesBackground: setImagesBackground,
        setReferenceDiagramBackground: setReferenceDiagramBackground,
        loadImageBackground: loadImageBackground,
        loadImageBackgrounds: loadImageBackgrounds,
        extractImageFromPayload: extractImageFromPayload,
        extractImagesFromPayload: extractImagesFromPayload,
        hideQuestionMediaContainer: hideQuestionMediaContainer,
        shouldRenderBackgroundForPayload: shouldRenderBackgroundForPayload,
        clearInkLayer: clearInkLayer
    };
}));
