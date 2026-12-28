(function (root, factory) {
    const api = factory();
    if (typeof module === 'object' && module.exports) {
        module.exports = api;
    }
    if (root) {
        root.VisualSpecRuntime = api;
    }
}(typeof globalThis !== 'undefined' ? globalThis : this, function () {
    'use strict';

    // Same result as chaining `??`, which Safari < 13.1 cannot parse; arguments are evaluated eagerly.
    function firstDefined() {
        const last = arguments.length - 1;
        for (let i = 0; i < last; i += 1) {
            if (arguments[i] !== null && arguments[i] !== undefined) return arguments[i];
        }
        return arguments[last];
    }

    const RENDER_KIND_TOKENS = [
        'graph',
        'chart',
        'plot',
        'histogram',
        'polygon',
        'diagram',
        'number_line',
        'function_graph',
        'coordinate_plane'
    ];

    const DRAWABLE_ARRAY_KEYS = [
        'points',
        'lines',
        'segments',
        'arrows',
        'curves',
        'series',
        'bars',
        'data_points',
        'graph_points',
        'nodes',
        'edges',
        'shapes',
        'figures',
        'comparisons'
    ];

    function hasDrawablePrimitives(visualSpec) {
        if (!visualSpec || typeof visualSpec !== 'object' || Array.isArray(visualSpec)) {
            return false;
        }
        return DRAWABLE_ARRAY_KEYS.some(function (key) {
            return Array.isArray(visualSpec[key]) && visualSpec[key].length > 0;
        });
    }

    function hasRenderKind(visualSpec) {
        const kind = String(visualSpec.kind || visualSpec.type || '').trim().toLowerCase();
        if (!kind || kind === 'no_visual') {
            return false;
        }
        if (kind.endsWith('_spec') && visualSpec.render_required !== true) {
            return false;
        }
        return visualSpec.render_required === true || RENDER_KIND_TOKENS.some(function (token) {
            return kind === token || kind.indexOf(token) >= 0;
        });
    }

    function isMultiFigureSpec(visualSpec) {
        if (!visualSpec || typeof visualSpec !== 'object') {
            return false;
        }
        const kind = String(visualSpec.kind || visualSpec.type || '').trim().toLowerCase();
        if (kind === 'coordinate_plane_multi_figure') {
            return true;
        }
        return Array.isArray(visualSpec.figures)
            && visualSpec.figures.length > 0
            && Array.isArray(visualSpec.comparisons)
            && visualSpec.comparisons.length > 0;
    }

    function normalizePointEntry(point, fallbackLabel) {
        if (Array.isArray(point) && point.length >= 2) {
            return { x: Number(point[0]), y: Number(point[1]), label: fallbackLabel || '' };
        }
        if (point && typeof point === 'object') {
            return {
                x: Number(point.x),
                y: Number(point.y),
                label: String(point.label || fallbackLabel || '')
            };
        }
        return null;
    }

    function fitPanelAxisRange(points, fallbackX, fallbackY) {
        const fbX = Array.isArray(fallbackX) && fallbackX.length >= 2 ? fallbackX : [-5, 5];
        const fbY = Array.isArray(fallbackY) && fallbackY.length >= 2 ? fallbackY : [-5, 5];
        if (!Array.isArray(points) || !points.length) {
            return { x_range: fbX, y_range: fbY };
        }
        let xMin = Math.min.apply(null, points.map(function (point) { return point.x; }));
        let xMax = Math.max.apply(null, points.map(function (point) { return point.x; }));
        let yMin = Math.min.apply(null, points.map(function (point) { return point.y; }));
        let yMax = Math.max.apply(null, points.map(function (point) { return point.y; }));
        if (xMin === xMax) {
            xMin -= 1;
            xMax += 1;
        }
        if (yMin === yMax) {
            yMin -= 1;
            yMax += 1;
        }
        xMin = Math.min(xMin, 0);
        xMax = Math.max(xMax, 0);
        yMin = Math.min(yMin, 0);
        yMax = Math.max(yMax, 0);
        const padX = Math.max(1.6, (xMax - xMin) * 0.55);
        const padY = Math.max(1.6, (yMax - yMin) * 0.55);
        return {
            x_range: [xMin - padX, xMax + padX],
            y_range: [yMin - padY, yMax + padY]
        };
    }

    function collectFitPoints(points, lines) {
        const fitPoints = (points || []).slice();
        (lines || []).forEach(function (line) {
            (line.through_points || []).forEach(function (pt) {
                const normalized = normalizePointEntry(pt);
                if (normalized && Number.isFinite(normalized.x) && Number.isFinite(normalized.y)) {
                    fitPoints.push(normalized);
                }
            });
        });
        return fitPoints;
    }

    function buildMultiFigurePanels(visualSpec) {
        const axis = visualSpec.axis_range || {};
        const xRange = visualSpec.x_range || [axis.x_min, axis.x_max];
        const yRange = visualSpec.y_range || [axis.y_min, axis.y_max];
        const panels = [];

        (visualSpec.figures || []).forEach(function (fig, index) {
            if (!fig || typeof fig !== 'object') {
                return;
            }
            const rawPoints = Array.isArray(fig.points) ? fig.points : [];
            const points = [];
            rawPoints.forEach(function (pt, ptIndex) {
                const fallback = (Array.isArray(pt) || (pt && pt.label)) ? (pt && pt.label) || '' : String.fromCharCode(65 + ptIndex);
                const normalized = normalizePointEntry(pt, fallback);
                if (normalized && Number.isFinite(normalized.x) && Number.isFinite(normalized.y)) {
                    points.push(normalized);
                }
            });
            const lines = [];
            const rawLines = Array.isArray(fig.lines) ? fig.lines : [];
            if (rawLines.length) {
                rawLines.forEach(function (line) {
                    if (!line || typeof line !== 'object') {
                        return;
                    }
                    lines.push({
                        through_points: line.through_points,
                        extend: line.extend !== false,
                        label: String(line.label || ''),
                        ...(visualSpec.diagram_role === 'signed_angle_pair' ? {color: line.color, style: line.style} : {})
                    });
                });
            } else if (visualSpec.diagram_role !== 'junior_coordinate_practice_pair') {
                const endpoints = points.filter(function (point) {
                    return point.label !== 'O';
                });
                if (endpoints.length >= 2) {
                    lines.push({
                        through_points: [
                            [endpoints[0].x, endpoints[0].y],
                            [endpoints[1].x, endpoints[1].y]
                        ],
                        extend: true,
                        label: ''
                    });
                }
            }
            // A panel may carry function curves ([x, y] polylines) and a fixed range: qualitative option graphs
            // (e.g. "which graph is y = ax^3 + bx") are drawn without axes when 0 lies outside the range.
            const curves = Array.isArray(fig.curves) ? fig.curves : [];
            const fixedRange = fig.fixed_range === true && Array.isArray(fig.x_range) && Array.isArray(fig.y_range);
            const fitted = fixedRange
                ? { x_range: fig.x_range, y_range: fig.y_range }
                : fitPanelAxisRange(collectFitPoints(points, lines), xRange, yRange);
            const panelSpec = {
                kind: 'coordinate_plane',
                scale_mode: SCALE_MODE.CARTESIAN_EQUAL_UNITS,
                points: points,
                lines: lines,
                right_angle_marks: Array.isArray(fig.right_angle_marks) ? fig.right_angle_marks : [],
                hide_unlabeled_points: true,
                x_range: fitted.x_range,
                y_range: fitted.y_range
            };
            if (curves.length) {
                panelSpec.curves = curves;
            }
            if (visualSpec.diagram_role === 'signed_angle_pair') {
                panelSpec.render_explicit_line_styles = true;
                panelSpec.show_cartesian_axes = false;
                panelSpec.arrows = Array.isArray(fig.arrows) ? fig.arrows : [];
            }
            if (visualSpec.diagram_role === 'junior_coordinate_practice_pair' && fixedRange) {
                panelSpec.point_only_question = fig.point_only_question === true;
                panelSpec.blank_drawing_plane = fig.blank_drawing_plane === true;
            }
            if (fig.show_grid === false) {
                panelSpec.show_grid = false;
            }
            panels.push({
                id: String(fig.id || ('fig' + (index + 1))),
                label: String(fig.label || fig.id || ('圖' + (index + 1))),
                spec: panelSpec
            });
        });

        (visualSpec.comparisons || []).forEach(function (cmp, index) {
            if (!cmp || typeof cmp !== 'object') {
                return;
            }
            const points = [];
            const lines = [];
            ['L1', 'L2'].forEach(function (key) {
                const seg = cmp[key];
                if (!seg || typeof seg !== 'object') {
                    return;
                }
                const segPoints = Array.isArray(seg.points) ? seg.points : [];
                const resolved = [];
                segPoints.forEach(function (pt) {
                    const normalized = normalizePointEntry(pt);
                    if (normalized && Number.isFinite(normalized.x) && Number.isFinite(normalized.y)) {
                        resolved.push(normalized);
                        points.push(normalized);
                    }
                });
                if (resolved.length >= 2) {
                    lines.push({
                        through_points: [
                            [resolved[0].x, resolved[0].y],
                            [resolved[1].x, resolved[1].y]
                        ],
                        extend: true,
                        label: key
                    });
                }
            });
            if (!points.some(function (point) { return point.label === 'O'; })) {
                points.push({ x: 0, y: 0, label: 'O' });
            }
            const fitted = fitPanelAxisRange(points, xRange, yRange);
            panels.push({
                id: String(cmp.id || ('cmp' + (index + 1))),
                label: String(cmp.label || cmp.id || ('圖' + (index + 1))),
                spec: {
                    kind: 'coordinate_plane',
                    scale_mode: SCALE_MODE.CARTESIAN_EQUAL_UNITS,
                    points: points,
                    lines: lines,
                    hide_unlabeled_points: true,
                    x_range: fitted.x_range,
                    y_range: fitted.y_range
                }
            });
        });

        return panels;
    }

    function computeMultiFigureGrid(panelCount, width, height, padding) {
        const outerPad = Math.max(4, Math.min(Number.isFinite(padding) ? padding : 16, width * 0.06, height * 0.06));
        const gap = width >= 360 ? 8 : (width >= 180 ? 5 : 3);
        if (panelCount === 4 && width >= 360) {
            const cols = 2;
            const rows = 2;
            const innerWidth = Math.max(1, width - outerPad * 2 - gap);
            const innerHeight = Math.max(1, height - outerPad * 2 - gap);
            const cellWidth = innerWidth / cols;
            const cellHeight = innerHeight / rows;
            const cells = [];
            for (let index = 0; index < 4; index += 1) {
                const row = Math.floor(index / cols);
                const col = index % cols;
                cells.push({
                    x: outerPad + col * (cellWidth + gap),
                    y: outerPad + row * (cellHeight + gap),
                    width: cellWidth,
                    height: cellHeight
                });
            }
            return { cols: cols, rows: rows, gap: gap, cells: cells, outerPad: outerPad };
        }
        if (panelCount === 2 && width >= 280) {
            const cols = 2;
            const rows = 1;
            const innerWidth = Math.max(1, width - outerPad * 2 - gap);
            const innerHeight = Math.max(1, height - outerPad * 2);
            const cellWidth = innerWidth / cols;
            const cells = [];
            for (let index = 0; index < 2; index += 1) {
                cells.push({
                    x: outerPad + index * (cellWidth + gap),
                    y: outerPad,
                    width: cellWidth,
                    height: innerHeight
                });
            }
            return { cols: cols, rows: rows, gap: gap, cells: cells, outerPad: outerPad };
        }
        if (panelCount === 6 && width >= 720) {
            const cols = 3;
            const rows = 2;
            const innerWidth = Math.max(1, width - outerPad * 2 - gap * (cols - 1));
            const innerHeight = Math.max(1, height - outerPad * 2 - gap);
            const cellWidth = innerWidth / cols;
            const cellHeight = innerHeight / rows;
            const cells = [];
            for (let index = 0; index < panelCount; index += 1) {
                const row = Math.floor(index / cols);
                const col = index % cols;
                cells.push({
                    x: outerPad + col * (cellWidth + gap),
                    y: outerPad + row * (cellHeight + gap),
                    width: cellWidth,
                    height: cellHeight
                });
            }
            return { cols: cols, rows: rows, gap: gap, cells: cells, outerPad: outerPad };
        }
        if (panelCount === 6 && width >= 160) {
            const cols = 2;
            const rows = 3;
            const innerWidth = Math.max(1, width - outerPad * 2 - gap);
            const innerHeight = Math.max(1, height - outerPad * 2 - gap * (rows - 1));
            const cellWidth = innerWidth / cols;
            const cellHeight = innerHeight / rows;
            const cells = [];
            for (let index = 0; index < panelCount; index += 1) {
                const row = Math.floor(index / cols);
                const col = index % cols;
                cells.push({
                    x: outerPad + col * (cellWidth + gap),
                    y: outerPad + row * (cellHeight + gap),
                    width: cellWidth,
                    height: cellHeight
                });
            }
            return { cols: cols, rows: rows, gap: gap, cells: cells, outerPad: outerPad };
        }
        let cols;
        if (width >= 360) {
            cols = 3;
        } else if (width >= 160) {
            cols = 2;
        } else {
            cols = 1;
        }
        const rows = Math.max(1, Math.ceil(panelCount / cols));
        const innerWidth = Math.max(1, width - outerPad * 2 - gap * (cols - 1));
        const innerHeight = Math.max(1, height - outerPad * 2 - gap * (rows - 1));
        const cellWidth = innerWidth / cols;
        const cellHeight = innerHeight / rows;
        const cells = [];
        for (let index = 0; index < panelCount; index += 1) {
            const row = Math.floor(index / cols);
            const col = index % cols;
            cells.push({
                x: outerPad + col * (cellWidth + gap),
                y: outerPad + row * (cellHeight + gap),
                width: cellWidth,
                height: cellHeight
            });
        }
        return { cols: cols, rows: rows, gap: gap, cells: cells, outerPad: outerPad };
    }

    function parseFractionLike(value) {
        if (typeof value === 'number') {
            return value;
        }
        const text = String(value || '').trim();
        if (!text || text === '不存在' || text === '∞') {
            return NaN;
        }
        if (text.indexOf('/') >= 0) {
            const parts = text.split('/');
            const numerator = Number(parts[0]);
            const denominator = Number(parts[1]);
            if (!Number.isFinite(numerator) || !Number.isFinite(denominator) || denominator === 0) {
                return NaN;
            }
            return numerator / denominator;
        }
        return Number(text);
    }

    function resolvePointReference(ref, points) {
        if (Array.isArray(ref)) {
            return {
                x: Number(ref[0]),
                y: Number(ref[1])
            };
        }
        if (ref && typeof ref === 'object' && Number.isFinite(Number(ref.x)) && Number.isFinite(Number(ref.y))) {
            return { x: Number(ref.x), y: Number(ref.y) };
        }
        const label = String(ref || '').trim();
        if (!label) {
            return null;
        }
        for (let i = 0; i < points.length; i += 1) {
            const point = points[i];
            if (String(point.label || '') === label) {
                return {
                    x: Number(Array.isArray(point) ? point[0] : point.x),
                    y: Number(Array.isArray(point) ? point[1] : point.y)
                };
            }
        }
        return null;
    }

    function hasNumericThroughPoints(line, points) {
        if (!Array.isArray(line.through_points) || line.through_points.length < 2) {
            return false;
        }
        const p1 = resolvePointReference(line.through_points[0], points);
        const p2 = resolvePointReference(line.through_points[1], points);
        if (p1 && p2) {
            return [p1.x, p1.y, p2.x, p2.y].every(Number.isFinite);
        }
        const raw1 = line.through_points[0];
        const raw2 = line.through_points[1];
        const x1 = Number(Array.isArray(raw1) ? raw1[0] : raw1.x);
        const y1 = Number(Array.isArray(raw1) ? raw1[1] : raw1.y);
        const x2 = Number(Array.isArray(raw2) ? raw2[0] : raw2.x);
        const y2 = Number(Array.isArray(raw2) ? raw2[1] : raw2.y);
        return [x1, y1, x2, y2].every(Number.isFinite);
    }

    // cartesian_canvas is a blank *drawing* plane: axes+grid only, no answer line.
    // Keep it out of INTENTIONALLY_BLANK so students still get a usable coordinate plane.
    const INTENTIONALLY_BLANK_KINDS = [
        'no_visual',
        'line_graph_choices',
        'cumulative_frequency_table',
        'table'
    ];

    const SCALE_MODE = {
        CARTESIAN_EQUAL_UNITS: 'cartesian_equal_units',
        CHART_INDEPENDENT_AXES: 'chart_independent_axes',
        IMAGE_CONTAIN: 'image_contain'
    };

    const CARTESIAN_EQUAL_KINDS = [
        'coordinate_plane',
        'coordinate_plane_spec',
        'coordinate_plane_multi_figure',
        'coordinate_line_graph',
        'function_graph',
        'linear_application_graph',
        'collinear_points',
        'cartesian_canvas'
    ];

    const CHART_INDEPENDENT_KINDS = [
        'cumulative_frequency_chart',
        'cumulative_frequency_polygon',
        'cumulative_frequency_graph',
        'histogram',
        'frequency_polygon',
        'statistical_chart',
        'line_chart'
    ];

    function getVisualKind(visualSpec) {
        if (!visualSpec || typeof visualSpec !== 'object') {
            return '';
        }
        return String(visualSpec.kind || visualSpec.type || '').trim().toLowerCase();
    }

    function normalizeStringPoints(points) {
        return (Array.isArray(points) ? points : []).map(function (point, index) {
            const normalized = normalizePointEntry(point, String.fromCharCode(65 + index));
            if (normalized && Number.isFinite(normalized.x) && Number.isFinite(normalized.y)) {
                return normalized;
            }
            return null;
        }).filter(Boolean);
    }

    function normalizeDataPoints(rawPoints) {
        return (Array.isArray(rawPoints) ? rawPoints : []).map(function (point) {
            if (Array.isArray(point)) {
                return {
                    x: parseFractionLike(point[0]),
                    y: parseFractionLike(point[1])
                };
            }
            if (point && typeof point === 'object') {
                return {
                    x: parseFractionLike(point.x),
                    y: parseFractionLike(point.y)
                };
            }
            return null;
        }).filter(function (point) {
            return point && Number.isFinite(point.x) && Number.isFinite(point.y);
        });
    }

    function buildCumulativeDataPointsFromRows(visualSpec) {
        const rows = Array.isArray(visualSpec.rows) ? visualSpec.rows : [];
        const cumulativeValues = Array.isArray(visualSpec.cumulative_values)
            ? visualSpec.cumulative_values
            : [];
        const points = [];
        rows.forEach(function (row, index) {
            const xRaw = Array.isArray(row) ? row[0] : row;
            const xValue = parseFractionLike(xRaw);
            const yValue = parseFractionLike(cumulativeValues[index]);
            if (Number.isFinite(xValue) && Number.isFinite(yValue)) {
                points.push({ x: xValue, y: yValue });
            }
        });
        return points;
    }

    function normalizeExplicitScaleMode(value) {
        const mode = String(value || '').trim();
        if (mode === SCALE_MODE.CARTESIAN_EQUAL_UNITS
            || mode === SCALE_MODE.CHART_INDEPENDENT_AXES
            || mode === SCALE_MODE.IMAGE_CONTAIN) {
            return mode;
        }
        return '';
    }

    function resolveTieredLinearScaleMode(visualSpec) {
        const explicit = normalizeExplicitScaleMode(visualSpec.scale_mode);
        if (explicit) {
            return explicit;
        }
        const axisSemantics = visualSpec.axis_semantics || visualSpec.axisSemantics || {};
        const explicitSemantic = normalizeExplicitScaleMode(axisSemantics.scale_mode);
        if (explicitSemantic) {
            return explicitSemantic;
        }
        if (axisSemantics.equal_units === true || axisSemantics.same_coordinate_plane === true) {
            return SCALE_MODE.CARTESIAN_EQUAL_UNITS;
        }
        if (axisSemantics.equal_units === false || axisSemantics.independent_axes === true) {
            return SCALE_MODE.CHART_INDEPENDENT_AXES;
        }
        const labels = visualSpec.labels || {};
        const xAxis = String(labels.x_axis || labels.xAxis || axisSemantics.x_unit || '').trim();
        const yAxis = String(labels.y_axis || labels.yAxis || axisSemantics.y_unit || '').trim();
        const xSem = String(visualSpec.x_axis_semantics || axisSemantics.x || axisSemantics.x_axis || '').trim();
        const ySem = String(visualSpec.y_axis_semantics || axisSemantics.y || axisSemantics.y_axis || '').trim();
        if ((xAxis && yAxis && xAxis !== yAxis) || (xSem && ySem && xSem !== ySem)) {
            return SCALE_MODE.CHART_INDEPENDENT_AXES;
        }
        if (xAxis || yAxis || xSem || ySem) {
            return SCALE_MODE.CHART_INDEPENDENT_AXES;
        }
        return SCALE_MODE.CARTESIAN_EQUAL_UNITS;
    }

    function resolveScaleMode(visualSpec) {
        if (!visualSpec || typeof visualSpec !== 'object') {
            return null;
        }
        const explicit = normalizeExplicitScaleMode(visualSpec.scale_mode);
        if (explicit) {
            return explicit;
        }
        if (visualSpec.image_base64 && !hasDrawablePrimitives(visualSpec)) {
            return SCALE_MODE.IMAGE_CONTAIN;
        }
        const kind = getVisualKind(visualSpec);
        if (kind === 'tiered_linear_graph') {
            return resolveTieredLinearScaleMode(visualSpec);
        }
        if (CHART_INDEPENDENT_KINDS.indexOf(kind) >= 0 || kind.indexOf('cumulative_frequency') >= 0) {
            return SCALE_MODE.CHART_INDEPENDENT_AXES;
        }
        if (CARTESIAN_EQUAL_KINDS.indexOf(kind) >= 0 || kind.indexOf('coordinate_plane') >= 0) {
            return SCALE_MODE.CARTESIAN_EQUAL_UNITS;
        }
        if (isMultiFigureSpec(visualSpec)) {
            return SCALE_MODE.CARTESIAN_EQUAL_UNITS;
        }
        return null;
    }

    function computeNumericRange(values, fallbackMin, fallbackMax, padRatio) {
        const finite = values.filter(Number.isFinite);
        if (!finite.length) {
            return [fallbackMin, fallbackMax];
        }
        const minValue = Math.min.apply(null, finite);
        const maxValue = Math.max.apply(null, finite);
        const span = Math.max(1, maxValue - minValue);
        const pad = span * (Number.isFinite(padRatio) ? padRatio : 0.08);
        return [minValue - pad, maxValue + pad];
    }

    function normalizeVisualSpecForRendering(visualSpec) {
        if (!visualSpec || typeof visualSpec !== 'object') {
            return null;
        }
        const kind = getVisualKind(visualSpec);
        // Student drawing canvas: empty plane with axes/grid; never paint the solution line.
        if (kind === 'cartesian_canvas') {
            const axis = visualSpec.axis_range || {};
            const xRange = visualSpec.x_range
                || [firstDefined(axis.x_min, -6), firstDefined(axis.x_max, 6)];
            const yRange = visualSpec.y_range
                || [firstDefined(axis.y_min, -6), firstDefined(axis.y_max, 6)];
            return {
                kind: 'coordinate_plane',
                render_required: true,
                scale_mode: SCALE_MODE.CARTESIAN_EQUAL_UNITS,
                show_grid: visualSpec.show_grid !== false,
                editable: true,
                blank_drawing_plane: true,
                points: [],
                lines: [],
                x_range: xRange,
                y_range: yRange,
                axis_range: axis
            };
        }
        if (kind === 'coordinate_line_graph' || kind === 'function_graph') {
            const points = normalizeStringPoints(visualSpec.points);
            const primitives = Array.isArray(visualSpec.drawable_primitives)
                ? visualSpec.drawable_primitives
                : [];
            const primitiveLines = primitives.filter(function (item) {
                return item && item.type === 'line';
            });
            const axis = visualSpec.axis_range || {};
            return {
                kind: 'coordinate_plane',
                render_required: true,
                scale_mode: SCALE_MODE.CARTESIAN_EQUAL_UNITS,
                points: points,
                lines: []
                    .concat(Array.isArray(visualSpec.lines) ? visualSpec.lines : [])
                    .concat(primitiveLines),
                x_range: visualSpec.x_range || [firstDefined(axis.x_min, -10), firstDefined(axis.x_max, 10)],
                y_range: visualSpec.y_range || [firstDefined(axis.y_min, -10), firstDefined(axis.y_max, 10)],
                axis_range: axis
            };
        }
        if (kind === 'tiered_linear_graph') {
            const breakpoints = normalizeStringPoints(visualSpec.breakpoints);
            const scaleMode = resolveTieredLinearScaleMode(visualSpec);
            const lines = [];
            for (let index = 0; index < breakpoints.length - 1; index += 1) {
                const start = breakpoints[index];
                const end = breakpoints[index + 1];
                lines.push({
                    through_points: [
                        [start.x, start.y],
                        [end.x, end.y]
                    ]
                });
            }
            const xs = breakpoints.map(function (point) { return point.x; });
            const ys = breakpoints.map(function (point) { return point.y; });
            return {
                kind: 'line_chart',
                render_required: true,
                scale_mode: scaleMode,
                points: breakpoints,
                lines: lines,
                labels: visualSpec.labels || {},
                show_tiered_axis_guides: scaleMode === SCALE_MODE.CHART_INDEPENDENT_AXES,
                x_range: computeNumericRange(xs, 0, 10, 0.12),
                y_range: computeNumericRange(ys, 0, 10, 0.12)
            };
        }
        if (kind === 'linear_application_graph') {
            const line = visualSpec.line || {};
            const points = normalizeStringPoints(line.points);
            const lines = [];
            const slope = parseFractionLike(firstDefined(line.slope, line.m));
            const intercept = parseFractionLike(firstDefined(line.intercept, line.b));
            if (Number.isFinite(slope) && Number.isFinite(intercept)) {
                lines.push({ type: 'slope_intercept', m: slope, b: intercept });
            } else if (points.length >= 2) {
                lines.push({
                    through_points: [
                        [points[0].x, points[0].y],
                        [points[1].x, points[1].y]
                    ]
                });
            }
            const xRange = Array.isArray(visualSpec.x_range) && visualSpec.x_range.length >= 2
                ? [parseFractionLike(visualSpec.x_range[0]), parseFractionLike(visualSpec.x_range[1])]
                : computeNumericRange(points.map(function (point) { return point.x; }), 0, 10, 0.12);
            const yCandidates = points.map(function (point) { return point.y; });
            if (Number.isFinite(slope) && Number.isFinite(intercept)) {
                yCandidates.push(slope * xRange[0] + intercept, slope * xRange[1] + intercept);
            }
            return {
                kind: 'coordinate_plane',
                render_required: true,
                scale_mode: SCALE_MODE.CARTESIAN_EQUAL_UNITS,
                points: points,
                lines: lines,
                x_range: xRange,
                y_range: computeNumericRange(yCandidates, 0, 10, 0.12)
            };
        }
        if (kind === 'collinear_points') {
            const points = normalizeStringPoints(visualSpec.ordered_points);
            const lines = points.length >= 2
                ? [{
                    through_points: [
                        [points[0].x, points[0].y],
                        [points[points.length - 1].x, points[points.length - 1].y]
                    ]
                }]
                : [];
            return {
                kind: 'coordinate_plane',
                render_required: true,
                scale_mode: SCALE_MODE.CARTESIAN_EQUAL_UNITS,
                points: points,
                lines: lines,
                x_range: computeNumericRange(points.map(function (point) { return point.x; }), -10, 10, 0.12),
                y_range: computeNumericRange(points.map(function (point) { return point.y; }), -10, 10, 0.12)
            };
        }
        if (
            kind === 'cumulative_frequency_polygon'
            || kind === 'cumulative_frequency_graph'
            || kind.indexOf('cumulative_frequency') >= 0
        ) {
            let dataPoints = normalizeDataPoints(visualSpec.data_points);
            if (dataPoints.length < 2) {
                dataPoints = buildCumulativeDataPointsFromRows(visualSpec);
            }
            return {
                kind: 'cumulative_frequency_chart',
                render_required: true,
                scale_mode: SCALE_MODE.CHART_INDEPENDENT_AXES,
                data_points: dataPoints,
                title: visualSpec.title || '',
                labels: visualSpec.labels || {},
                x_label: visualSpec.x_label || (visualSpec.headers || [])[0] || '',
                y_label: visualSpec.y_label || (visualSpec.headers || [])[1] || '',
                x_range: visualSpec.x_range,
                y_range: visualSpec.y_range,
                x_axis_semantics: visualSpec.x_axis_semantics || '',
                y_axis_semantics: visualSpec.y_axis_semantics || ''
            };
        }
        const resolvedMode = resolveScaleMode(visualSpec);
        if (resolvedMode && !visualSpec.scale_mode) {
            return Object.assign({}, visualSpec, { scale_mode: resolvedMode });
        }
        return visualSpec;
    }

    function isLineChartSpec(visualSpec) {
        const kind = getVisualKind(visualSpec);
        return kind === 'line_chart'
            || kind === 'cumulative_frequency_chart'
            || (Array.isArray(visualSpec.data_points) && visualSpec.data_points.length >= 2);
    }

    function isChartSpec(visualSpec) {
        return isLineChartSpec(visualSpec)
            && resolveScaleMode(visualSpec) === SCALE_MODE.CHART_INDEPENDENT_AXES;
    }

    function chartSpecIsRenderable(visualSpec) {
        if (isLineChartSpec(visualSpec)) {
            const dataPoints = normalizeDataPoints(visualSpec.data_points);
            if (dataPoints.length >= 2) {
                return true;
            }
            if (buildCumulativeDataPointsFromRows(visualSpec).length >= 2) {
                return true;
            }
        }
        const points = Array.isArray(visualSpec.points) ? visualSpec.points : [];
        const lines = Array.isArray(visualSpec.lines) ? visualSpec.lines : [];
        return points.length >= 2 || lines.some(function (line) {
            return lineIsDrawable(line, points);
        });
    }

    function isVisualSpecRenderable(visualSpec) {
        if (!visualSpec || typeof visualSpec !== 'object' || Array.isArray(visualSpec)) {
            return false;
        }
        const kind = getVisualKind(visualSpec);
        if (INTENTIONALLY_BLANK_KINDS.indexOf(kind) >= 0) {
            return false;
        }
        if (visualSpec.image_base64 && !hasDrawablePrimitives(visualSpec)) {
            return false;
        }
        const normalized = normalizeVisualSpecForRendering(visualSpec);
        if (!normalized) {
            return false;
        }
        const scaleMode = normalized.scale_mode || resolveScaleMode(normalized);
        // Labelled coordinate givens (seat maps, points to read) need no line.
        // Only explicit authored point-only question specs, never infer that
        // an answer-coordinate array is a displayable figure.
        if (kind === 'coordinate_plane' && visualSpec.point_only_question === true) {
            const pts = normalized.points;
            return Array.isArray(pts) && pts.length > 0 && pts.every(p =>
                Number.isFinite(p.x) && Number.isFinite(p.y) && typeof p.label === 'string');
        }
        if (scaleMode === SCALE_MODE.CHART_INDEPENDENT_AXES && chartSpecIsRenderable(normalized)) {
            return true;
        }
        if (scaleMode === SCALE_MODE.CARTESIAN_EQUAL_UNITS && isMultiFigureSpec(normalized)) {
            const panels = buildMultiFigurePanels(normalized);
            return (['signed_angle_pair', 'junior_coordinate_practice_pair'].includes(normalized.diagram_role) ? panels.length === 2 : panels.length >= 6) && panels.every(function (panel) {
                return panelSpecIsRenderable(panel.spec);
            });
        }
        if (!hasRenderKind(normalized) && !hasRenderKind(visualSpec)) {
            return false;
        }
        if (!hasDrawablePrimitives(normalized) && !hasDrawablePrimitives(visualSpec)) {
            // Blank drawing planes still need axes+grid (student draws the answer).
            const blankPlane = normalized.blank_drawing_plane === true
                || visualSpec.blank_drawing_plane === true
                || visualSpec.editable === true
                || kind === 'cartesian_canvas';
            if (blankPlane && Array.isArray(normalized.x_range) && Array.isArray(normalized.y_range)) {
                return true;
            }
            if (!chartSpecIsRenderable(normalized)) {
                return false;
            }
        }
        if (isMultiFigureSpec(normalized)) {
            const panels = buildMultiFigurePanels(normalized);
            return (['signed_angle_pair', 'junior_coordinate_practice_pair'].includes(normalized.diagram_role) ? panels.length === 2 : panels.length >= 6) && panels.every(function (panel) {
                return panelSpecIsRenderable(panel.spec);
            });
        }
        if (isLineChartSpec(normalized) && chartSpecIsRenderable(normalized)) {
            return true;
        }
        const points = Array.isArray(normalized.points) ? normalized.points : [];
        const lines = []
            .concat(Array.isArray(normalized.lines) ? normalized.lines : [])
            .concat(Array.isArray(normalized.segments) ? normalized.segments : [])
            .concat(
                Array.isArray(normalized.drawable_primitives)
                    ? normalized.drawable_primitives.filter(function (item) {
                        return item && item.type === 'line';
                    })
                    : []
            );
        if (curvesAreDrawable(normalized.curves)) {
            return true;
        }
        const arrows = Array.isArray(normalized.arrows)
            ? normalized.arrows
            : (Array.isArray(visualSpec.arrows) ? visualSpec.arrows : []);
        const arrowDrawable = arrows.some(function (arrow) {
            if (!arrow || typeof arrow !== 'object') {
                return false;
            }
            const p1 = resolvePointReference(arrow.from || arrow.start || (arrow.points && arrow.points[0]), points);
            const p2 = resolvePointReference(arrow.to || arrow.end || (arrow.points && arrow.points[1]), points);
            return !!(p1 && p2 && [p1.x, p1.y, p2.x, p2.y].every(Number.isFinite));
        });
        if (arrowDrawable) {
            return true;
        }
        if (!lines.length) {
            return false;
        }
        return lines.some(function (line) {
            return lineIsDrawable(line, points);
        });
    }

    function curvesAreDrawable(curves) {
        return Array.isArray(curves) && curves.some(function (curve) {
            const samples = curve && Array.isArray(curve.points) ? curve.points : [];
            return samples.filter(function (p) {
                const x = Number(Array.isArray(p) ? p[0] : p && p.x);
                const y = Number(Array.isArray(p) ? p[1] : p && p.y);
                return Number.isFinite(x) && Number.isFinite(y);
            }).length >= 2;
        });
    }

    function lineIsDrawable(line, points) {
        if (!line || typeof line !== 'object') {
            return false;
        }
        if (hasNumericThroughPoints(line, points)) {
            return true;
        }
        if (String(line.type || '').trim() === 'slope_intercept') {
            const slope = parseFractionLike(line.m);
            if (!Number.isFinite(slope)) {
                return false;
            }
            if (line.b !== null && line.b !== undefined) {
                const intercept = parseFractionLike(line.b);
                if (Number.isFinite(intercept)) {
                    return true;
                }
            }
            return false;
        }
        const equation = line.equation || line;
        const coefficientA = parseFractionLike(firstDefined(equation.A, equation.a));
        const coefficientB = parseFractionLike(firstDefined(equation.B, equation.b));
        const constantC = parseFractionLike(firstDefined(equation.C, equation.c, 0));
        return [coefficientA, coefficientB, constantC].every(Number.isFinite)
            && (coefficientA !== 0 || coefficientB !== 0);
    }

    function panelSpecIsRenderable(panelSpec) {
        const points = Array.isArray(panelSpec.points) ? panelSpec.points : [];
        const lines = []
            .concat(Array.isArray(panelSpec.lines) ? panelSpec.lines : [])
            .concat(Array.isArray(panelSpec.segments) ? panelSpec.segments : []);
        if (panelSpec.point_only_question === true) {
            return points.length > 0 && points.every(p => Number.isFinite(p.x) && Number.isFinite(p.y) && typeof p.label === 'string');
        }
        if (panelSpec.blank_drawing_plane === true) {
            return points.length === 0 && lines.length === 0 && [panelSpec.x_range, panelSpec.y_range].every(r =>
                Array.isArray(r) && r.length === 2 && r.every(Number.isFinite) && r[0] < r[1]);
        }
        if (curvesAreDrawable(panelSpec.curves)) {
            return true;
        }
        if (!lines.length) {
            return false;
        }
        return lines.some(function (line) {
            return lineIsDrawable(line, points);
        });
    }

    function requiresVisualRendering(visualSpec) {
        return isVisualSpecRenderable(visualSpec);
    }

    function normalizeOptions(options) {
        const opts = options && typeof options === 'object' ? options : {};
        return {
            width: Number(opts.width),
            height: Number(opts.height),
            padding: Number.isFinite(opts.padding) ? opts.padding : 20,
            manageCanvasSize: opts.manageCanvasSize !== false,
            backgroundFill: opts.backgroundFill !== undefined ? opts.backgroundFill : '#ffffff',
            visualOpacity: Number.isFinite(opts.visualOpacity) ? opts.visualOpacity : 0.88,
            layoutRegion: opts.layoutRegion || null,
            devicePixelRatio: Number(
                opts.devicePixelRatio
                || (typeof globalThis !== 'undefined' && globalThis.devicePixelRatio)
                || 1
            )
        };
    }

    let lastRenderBounds = null;
    let lastRenderMeta = null;

    function setLastRenderBounds(bounds) {
        lastRenderBounds = bounds || null;
    }

    function getLastRenderBounds() {
        return lastRenderBounds;
    }

    function setLastRenderMeta(meta) {
        lastRenderMeta = meta || null;
    }

    function getLastRenderMeta() {
        return lastRenderMeta;
    }

    function mergeRenderBounds(existing, next) {
        if (!next) {
            return existing;
        }
        if (!existing) {
            return next;
        }
        const minX = Math.min(existing.minX, next.minX);
        const minY = Math.min(existing.minY, next.minY);
        const maxX = Math.max(existing.maxX, next.maxX);
        const maxY = Math.max(existing.maxY, next.maxY);
        return {
            minX: minX,
            minY: minY,
            maxX: maxX,
            maxY: maxY,
            width: maxX - minX + 1,
            height: maxY - minY + 1
        };
    }

    function trackRenderBounds(next) {
        lastRenderBounds = mergeRenderBounds(lastRenderBounds, next);
        return next;
    }

    function resolveCanvasSize(canvas, options) {
        const opts = normalizeOptions(options);
        const cssWidth = Math.max(
            1,
            Number.isFinite(opts.width) && opts.width > 0
                ? opts.width
                : Number(canvas.clientWidth || canvas.width || 640)
        );
        const cssHeight = Math.max(
            1,
            Number.isFinite(opts.height) && opts.height > 0
                ? opts.height
                : Number(canvas.clientHeight || canvas.height || 360)
        );
        return { cssWidth: cssWidth, cssHeight: cssHeight, opts: opts };
    }

    function applyFadedColor(color, opacity) {
        if (opacity >= 1) {
            return color;
        }
        const match = String(color).match(/^#([0-9a-f]{6})$/i);
        if (!match) {
            return color;
        }
        const hex = match[1];
        const r = parseInt(hex.slice(0, 2), 16);
        const g = parseInt(hex.slice(2, 4), 16);
        const b = parseInt(hex.slice(4, 6), 16);
        return 'rgba(' + r + ',' + g + ',' + b + ',' + opacity + ')';
    }

    function clipPixelLine(x1, y1, x2, y2, box) {
        if (!box) {
            return { x1: x1, y1: y1, x2: x2, y2: y2 };
        }
        const minX = box.minX;
        const minY = box.minY;
        const maxX = box.maxX;
        const maxY = box.maxY;
        function outCode(x, y) {
            let code = 0;
            if (x < minX) code |= 1;
            if (x > maxX) code |= 2;
            if (y < minY) code |= 4;
            if (y > maxY) code |= 8;
            return code;
        }
        let c1 = outCode(x1, y1);
        let c2 = outCode(x2, y2);
        for (let step = 0; step < 8; step += 1) {
            if (!(c1 | c2)) {
                return { x1: x1, y1: y1, x2: x2, y2: y2 };
            }
            if (c1 & c2) {
                return null;
            }
            const code = c1 || c2;
            let x = x1;
            let y = y1;
            if (c2 - c1 === 0 && x2 === x1 && y2 === y1) {
                return null;
            }
            if (code & 8) {
                x = x1 + (x2 - x1) * (maxY - y1) / ((y2 - y1) || 1e-9);
                y = maxY;
            } else if (code & 4) {
                x = x1 + (x2 - x1) * (minY - y1) / ((y2 - y1) || 1e-9);
                y = minY;
            } else if (code & 2) {
                y = y1 + (y2 - y1) * (maxX - x1) / ((x2 - x1) || 1e-9);
                x = maxX;
            } else {
                y = y1 + (y2 - y1) * (minX - x1) / ((x2 - x1) || 1e-9);
                x = minX;
            }
            if (code === c1) {
                x1 = x;
                y1 = y;
                c1 = outCode(x1, y1);
            } else {
                x2 = x;
                y2 = y;
                c2 = outCode(x2, y2);
            }
        }
        return null;
    }

    function drawLineSegment(context, mapX, mapY, x1, y1, x2, y2, clipBox) {
        if (![x1, y1, x2, y2].every(Number.isFinite)) {
            return;
        }
        const clipped = clipPixelLine(mapX(x1), mapY(y1), mapX(x2), mapY(y2), clipBox);
        if (!clipped) {
            return;
        }
        context.beginPath();
        context.moveTo(clipped.x1, clipped.y1);
        context.lineTo(clipped.x2, clipped.y2);
        context.stroke();
        return clipped;
    }

    function looksLikeMathDiagramLabel(raw) {
        const text = String(raw == null ? '' : raw);
        if (!text) {
            return false;
        }
        return /\\[a-zA-Z]+/.test(text) || /\$\$|\\\(|\\\[|\$/.test(text);
    }

    /**
     * Canvas diagrams cannot run MathJax/KaTeX inside fillText.
     * Convert common LaTeX math-label forms to Unicode display text while
     * leaving plain point labels (A/B/C/O) untouched.
     */
    function formatDiagramLabel(raw) {
        let text = String(raw == null ? '' : raw).trim();
        if (!text) {
            return '';
        }
        if (!looksLikeMathDiagramLabel(text)) {
            return text;
        }

        // Strip common math delimiters first.
        text = text
            .replace(/^\$\$([\s\S]*)\$\$$/g, '$1')
            .replace(/^\$([\s\S]*)\$$/g, '$1')
            .replace(/^\\\(([\s\S]*)\\\)$/g, '$1')
            .replace(/^\\\[([\s\S]*)\\\]$/g, '$1')
            .trim();

        // Vector / directed-segment notations → base glyph + combining arrow.
        text = text.replace(/\\overrightarrow\{([^{}]+)\}/g, function (_m, inner) {
            return String(inner) + '\u20D7';
        });
        text = text.replace(/\\vec\{([^{}]+)\}/g, function (_m, inner) {
            return String(inner) + '\u20D7';
        });

        // Simple fractions used by current B2 Ch3 diagram labels.
        text = text.replace(/\\frac\{([^{}]+)\}\{([^{}]+)\}/g, function (_m, num, den) {
            return '(' + String(num) + '/' + String(den) + ')';
        });

        text = text
            .replace(/\\cdot/g, '·')
            .replace(/\\times/g, '×')
            .replace(/\\pm/g, '±')
            .replace(/\\left/g, '')
            .replace(/\\right/g, '')
            .replace(/\\,/g, ' ')
            .replace(/\\;/g, ' ')
            .replace(/\\!/g, '');

        // Drop residual TeX braces / whitespace noise.
        text = text.replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();

        // If any control word remains, surface a readable fallback rather than raw TeX.
        if (/\\[a-zA-Z]+/.test(text)) {
            text = text.replace(/\\([a-zA-Z]+)/g, '');
            text = text.replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();
        }
        return text;
    }

    function diagramLabelExposesRawLatex(raw) {
        return /\\[a-zA-Z]+/.test(formatDiagramLabel(raw));
    }

    function drawArrowHead(context, x1, y1, x2, y2, color, opacity) {
        const dx = x2 - x1;
        const dy = y2 - y1;
        const len = Math.sqrt(dx * dx + dy * dy) || 1;
        const ux = dx / len;
        const uy = dy / len;
        const size = Math.min(12, Math.max(7, len * 0.18));
        const bx = x2 - ux * size;
        const by = y2 - uy * size;
        const px = -uy;
        const py = ux;
        context.fillStyle = applyFadedColor(color || '#1565c0', opacity);
        context.beginPath();
        context.moveTo(x2, y2);
        context.lineTo(bx + px * size * 0.45, by + py * size * 0.45);
        context.lineTo(bx - px * size * 0.45, by - py * size * 0.45);
        context.closePath();
        context.fill();
    }

    function drawArrows(context, mapX, mapY, visualSpec, points, clipBox, opacity) {
        const arrows = Array.isArray(visualSpec.arrows) ? visualSpec.arrows : [];
        arrows.forEach(function (arrow) {
            if (!arrow) {
                return;
            }
            const p1 = resolvePointReference(arrow.from || arrow.start || (arrow.points && arrow.points[0]), points);
            const p2 = resolvePointReference(arrow.to || arrow.end || (arrow.points && arrow.points[1]), points);
            if (!p1 || !p2) {
                return;
            }
            const color = String(arrow.color || '#1565c0');
            context.strokeStyle = applyFadedColor(color, opacity);
            context.lineWidth = Number.isFinite(Number(arrow.lineWidth)) ? Number(arrow.lineWidth) : 2.2;
            const clipped = drawLineSegment(context, mapX, mapY, p1.x, p1.y, p2.x, p2.y, clipBox);
            if (clipped) {
                drawArrowHead(context, clipped.x1, clipped.y1, clipped.x2, clipped.y2, color, opacity);
            }
            if (arrow.label) {
                drawLineLabel(context, mapX, mapY, p1.x, p1.y, p2.x, p2.y, arrow.label, color, opacity);
            }
        });
    }

    function extendLineToBounds(p1, p2, xMin, xMax, yMin, yMax) {
        if (!p1 || !p2) {
            return null;
        }
        if (Math.abs(p1.x - p2.x) < 1e-9) {
            return { x1: p1.x, y1: yMin, x2: p1.x, y2: yMax };
        }
        if (Math.abs(p1.y - p2.y) < 1e-9) {
            return { x1: xMin, y1: p1.y, x2: xMax, y2: p1.y };
        }
        const slope = (p2.y - p1.y) / (p2.x - p1.x);
        const intercept = p1.y - slope * p1.x;
        return {
            x1: xMin,
            y1: slope * xMin + intercept,
            x2: xMax,
            y2: slope * xMax + intercept
        };
    }

    function drawRightAngleMark(context, mapX, mapY, mark, opacity) {
        if (!mark) {
            return;
        }
        const at = mark.at || mark;
        const ax = Number(Array.isArray(at) ? at[0] : at.x);
        const ay = Number(Array.isArray(at) ? at[1] : at.y);
        if (!Number.isFinite(ax) || !Number.isFinite(ay)) {
            return;
        }
        const size = Number.isFinite(Number(mark.size)) ? Number(mark.size) : 0.45;
        const axes = String(mark.axes || mark.orientation || '').toLowerCase();
        let dx = size;
        let dy = size;
        if (axes === 'y' || axes === 'horizontal') {
            dx = size;
            dy = ay >= 0 ? -size : size;
        } else {
            dx = ax >= 0 ? -size : size;
            dy = size;
        }
        context.strokeStyle = applyFadedColor('#374151', Math.min(1, opacity + 0.2));
        context.lineWidth = 1.4;
        context.beginPath();
        context.moveTo(mapX(ax + dx), mapY(ay));
        context.lineTo(mapX(ax + dx), mapY(ay + dy));
        context.lineTo(mapX(ax), mapY(ay + dy));
        context.stroke();
    }

    function drawLineLabel(context, mapX, mapY, x1, y1, x2, y2, label, color, opacity) {
        if (!label) {
            return;
        }
        const display = formatDiagramLabel(label);
        if (!display) {
            return;
        }
        const t = 0.78;
        const x = x1 + (x2 - x1) * t;
        const y = y1 + (y2 - y1) * t;
        context.fillStyle = applyFadedColor(color || '#1565c0', Math.min(1, opacity + 0.25));
        context.font = '600 11px sans-serif';
        context.textAlign = 'left';
        context.textBaseline = 'bottom';
        context.fillText(display, mapX(x) + 4, mapY(y) - 2);
    }

    /**
     * Choose a readable major-tick spacing from the coordinate span and pixel density.
     * Prefers 1, 2, 5 × 10^k so labels do not crowd or clip.
     */
    function chooseNiceTickStep(span, pixelsPerUnit, targetLabelGapPx) {
        const safeSpan = Math.max(1e-6, Number(span) || 1);
        const pxPerUnit = Math.max(1e-6, Number(pixelsPerUnit) || 1);
        const targetGap = Math.max(18, Number(targetLabelGapPx) || 28);
        const raw = targetGap / pxPerUnit;
        const pow10 = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10));
        const candidates = [1, 2, 5, 10].map(function (m) { return m * pow10; });
        let step = candidates[candidates.length - 1];
        for (let i = 0; i < candidates.length; i += 1) {
            if (candidates[i] >= raw * 0.85) {
                step = candidates[i];
                break;
            }
        }
        // Keep at least ~3 major ticks across the span when possible.
        while (safeSpan / step < 2.5 && step > 1e-6) {
            step = step / 2;
        }
        return step;
    }

    function enumerateTicks(minValue, maxValue, step) {
        const ticks = [];
        if (!(maxValue > minValue) || !(step > 0)) {
            return ticks;
        }
        const start = Math.ceil((minValue + 1e-9) / step) * step;
        for (let value = start; value <= maxValue + 1e-9; value += step) {
            const rounded = Math.abs(value) < step * 1e-9 ? 0 : Number(value.toPrecision(12));
            if (rounded > minValue + 1e-9 && rounded < maxValue - 1e-9) {
                ticks.push(rounded);
            } else if (Math.abs(rounded - minValue) < 1e-9 || Math.abs(rounded - maxValue) < 1e-9) {
                // Keep endpoints only when they land exactly on a major tick.
                ticks.push(rounded);
            }
        }
        return ticks;
    }

    function formatTickNumber(value) {
        if (!Number.isFinite(value)) {
            return '';
        }
        if (Math.abs(value) < 1e-9) {
            return '0';
        }
        if (Number.isInteger(value)) {
            return String(value);
        }
        const fixed = Math.abs(value) >= 10 ? value.toFixed(1) : value.toFixed(2);
        return String(parseFloat(fixed));
    }

    function drawCartesianAxisDecorations(context, mapX, mapY, opts) {
        const xMin = opts.xMin;
        const xMax = opts.xMax;
        const yMin = opts.yMin;
        const yMax = opts.yMax;
        const clipBox = opts.clipBox;
        const opacity = opts.opacity;
        const unitScaleX = opts.unitScaleX;
        const unitScaleY = opts.unitScaleY;
        const compact = opts.compact === true;
        const showTicks = opts.showTicks !== false;
        if (!showTicks || !context || typeof context.fillText !== 'function') {
            return { xStep: 1, yStep: 1, labels: [] };
        }

        const xStep = chooseNiceTickStep(xMax - xMin, unitScaleX, compact ? 22 : 28);
        const yStep = chooseNiceTickStep(yMax - yMin, unitScaleY, compact ? 20 : 26);
        const xTicks = enumerateTicks(xMin, xMax, xStep);
        const yTicks = enumerateTicks(yMin, yMax, yStep);
        const hasOrigin = xMin <= 0 && xMax >= 0 && yMin <= 0 && yMax >= 0;
        const axisX = hasOrigin ? 0 : xMin;
        const axisY = hasOrigin ? 0 : yMin;
        const fontSize = compact ? 9 : 11;
        const tickLen = compact ? 3 : 4;
        const labelsDrawn = [];

        context.strokeStyle = applyFadedColor('#4b5563', opacity);
        context.fillStyle = applyFadedColor('#1f2937', Math.min(1, opacity + 0.15));
        context.lineWidth = 1;
        context.font = '600 ' + fontSize + 'px sans-serif';

        function placeLabel(text, x, y, align, baseline) {
            const tw = typeof context.measureText === 'function'
                ? Number(context.measureText(text).width) || text.length * fontSize * 0.55
                : text.length * fontSize * 0.55;
            const th = fontSize + 2;
            let px = x;
            let py = y;
            if (align === 'left') {
                px = Math.min(Math.max(x, clipBox.minX + 1), clipBox.maxX - tw - 1);
            } else if (align === 'right') {
                px = Math.max(Math.min(x, clipBox.maxX - 1), clipBox.minX + tw + 1);
            } else {
                px = Math.min(Math.max(x, clipBox.minX + tw / 2 + 1), clipBox.maxX - tw / 2 - 1);
            }
            if (baseline === 'top') {
                py = Math.min(Math.max(y, clipBox.minY + 1), clipBox.maxY - th - 1);
            } else if (baseline === 'bottom') {
                py = Math.max(Math.min(y, clipBox.maxY - 1), clipBox.minY + th + 1);
            } else {
                py = Math.min(Math.max(y, clipBox.minY + th / 2 + 1), clipBox.maxY - th / 2 - 1);
            }
            // Skip if it would collide with a previously placed tick/axis label.
            const box = {
                left: align === 'right' ? px - tw : (align === 'center' ? px - tw / 2 : px),
                right: align === 'right' ? px : (align === 'center' ? px + tw / 2 : px + tw),
                top: baseline === 'bottom' ? py - th : (baseline === 'middle' ? py - th / 2 : py),
                bottom: baseline === 'bottom' ? py : (baseline === 'middle' ? py + th / 2 : py + th)
            };
            const overlaps = labelsDrawn.concat(opts.avoidPointBoxes || []).some(function (prev) {
                return box.left < prev.right + 2 && box.right > prev.left - 2
                    && box.top < prev.bottom + 1 && box.bottom > prev.top - 1;
            });
            if (overlaps) {
                return false;
            }
            context.textAlign = align;
            context.textBaseline = baseline;
            context.fillText(text, px, py);
            labelsDrawn.push(box);
            return true;
        }

        xTicks.forEach(function (value) {
            const px = mapX(value);
            const py = mapY(axisY);
            context.beginPath();
            context.moveTo(px, py - tickLen);
            context.lineTo(px, py + tickLen);
            context.stroke();
            if (hasOrigin && Math.abs(value) < xStep * 1e-9) {
                return; // Origin uses "O" instead of dual zeros.
            }
            if (!placeLabel(formatTickNumber(value), px, py + tickLen + 2, 'center', 'top') && opts.avoidPointBoxes) {
                placeLabel(formatTickNumber(value), px, py - tickLen - 3, 'center', 'bottom');
            }
        });

        yTicks.forEach(function (value) {
            const px = mapX(axisX);
            const py = mapY(value);
            context.beginPath();
            context.moveTo(px - tickLen, py);
            context.lineTo(px + tickLen, py);
            context.stroke();
            if (hasOrigin && Math.abs(value) < yStep * 1e-9) {
                return;
            }
            if (!placeLabel(formatTickNumber(value), px - tickLen - 3, py, 'right', 'middle') && opts.avoidPointBoxes) {
                placeLabel(formatTickNumber(value), px + tickLen + 3, py, 'left', 'middle');
            }
        });

        if (hasOrigin) {
            placeLabel('O', mapX(0) - tickLen - 2, mapY(0) + tickLen + 1, 'right', 'top');
        }
        // Axis name labels near the positive ends (avoid covering the graph).
        if (xMax > (hasOrigin ? 0 : xMin)) {
            placeLabel('x', mapX(xMax) - 2, mapY(axisY) - tickLen - 2, 'right', 'bottom');
        }
        if (yMax > (hasOrigin ? 0 : yMin)) {
            placeLabel('y', mapX(axisX) + tickLen + 2, mapY(yMax) + 2, 'left', 'top');
        }

        return { xStep: xStep, yStep: yStep, labels: labelsDrawn.slice() };
    }

    function buildEqualScalePlotMapper(destRect, xMin, xMax, yMin, yMax, options) {
        const opts = normalizeOptions(options);
        const width = Math.max(1, destRect.width);
        const height = Math.max(1, destRect.height);
        const labelHeight = destRect.showLabel === false ? 0 : (width < 180 ? 12 : 14);
        // Reserve room for numeric tick labels without shrinking the handwriting canvas element.
        const padding = Math.max(18, Math.min(opts.padding, Math.min(width, height) * 0.14));
        const plotTop = destRect.y + labelHeight;
        const plotHeight = Math.max(1, height - labelHeight);
        const innerWidth = Math.max(1, width - padding * 2);
        const innerHeight = Math.max(1, plotHeight - padding * 2);
        const xSpan = Math.max(1e-6, xMax - xMin);
        const ySpan = Math.max(1e-6, yMax - yMin);
        const scaleX = innerWidth / xSpan;
        const scaleY = innerHeight / ySpan;
        const unitScale = Math.min(scaleX, scaleY);
        const usedWidth = xSpan * unitScale;
        const usedHeight = ySpan * unitScale;
        const plotLeft = destRect.x + padding + (innerWidth - usedWidth) / 2;
        const plotBottom = plotTop + plotHeight - padding - (innerHeight - usedHeight) / 2;
        return {
            scaleMode: SCALE_MODE.CARTESIAN_EQUAL_UNITS,
            labelHeight: labelHeight,
            padding: padding,
            plotTop: plotTop,
            plotHeight: plotHeight,
            plotLeft: plotLeft,
            plotBottom: plotBottom,
            unitScale: unitScale,
            unitScaleX: unitScale,
            unitScaleY: unitScale,
            usedWidth: usedWidth,
            usedHeight: usedHeight,
            mapX: function (value) {
                return plotLeft + (Number(value) - xMin) * unitScale;
            },
            mapY: function (value) {
                return plotBottom - (Number(value) - yMin) * unitScale;
            }
        };
    }

    function buildIndependentAxesPlotMapper(destRect, xMin, xMax, yMin, yMax, options) {
        const opts = normalizeOptions(options);
        const width = Math.max(1, destRect.width);
        const height = Math.max(1, destRect.height);
        const labelHeight = destRect.showLabel === false ? 0 : (width < 180 ? 12 : 14);
        const padding = Math.max(18, Math.min(opts.padding, Math.min(width, height) * 0.14));
        const plotTop = destRect.y + labelHeight;
        const plotHeight = Math.max(1, height - labelHeight);
        const innerWidth = Math.max(1, width - padding * 2);
        const innerHeight = Math.max(1, plotHeight - padding * 2);
        const xSpan = Math.max(1e-6, xMax - xMin);
        const ySpan = Math.max(1e-6, yMax - yMin);
        const unitScaleX = innerWidth / xSpan;
        const unitScaleY = innerHeight / ySpan;
        const plotLeft = destRect.x + padding;
        const plotBottom = plotTop + plotHeight - padding;
        return {
            scaleMode: SCALE_MODE.CHART_INDEPENDENT_AXES,
            labelHeight: labelHeight,
            padding: padding,
            plotTop: plotTop,
            plotHeight: plotHeight,
            plotLeft: plotLeft,
            plotBottom: plotBottom,
            unitScale: null,
            unitScaleX: unitScaleX,
            unitScaleY: unitScaleY,
            usedWidth: innerWidth,
            usedHeight: innerHeight,
            mapX: function (value) {
                return plotLeft + (Number(value) - xMin) * unitScaleX;
            },
            mapY: function (value) {
                return plotBottom - (Number(value) - yMin) * unitScaleY;
            }
        };
    }

    function buildPlotMapper(destRect, xMin, xMax, yMin, yMax, options, scaleMode) {
        if (scaleMode === SCALE_MODE.CHART_INDEPENDENT_AXES) {
            return buildIndependentAxesPlotMapper(destRect, xMin, xMax, yMin, yMax, options);
        }
        return buildEqualScalePlotMapper(destRect, xMin, xMax, yMin, yMax, options);
    }

    function recordPlotRenderMeta(plot, visualSpec, extra) {
        setLastRenderMeta(Object.assign({
            scaleMode: plot.scaleMode || resolveScaleMode(visualSpec) || null,
            unitScaleX: plot.unitScaleX,
            unitScaleY: plot.unitScaleY,
            unitScale: plot.unitScale,
            equalUnits: plot.unitScaleX === plot.unitScaleY
        }, extra && typeof extra === 'object' ? extra : {}));
    }

    function lineCoefficients(line) {
        const equation = (line && (line.equation || line)) || {};
        const a = parseFractionLike(firstDefined(equation.A, equation.a));
        const b = parseFractionLike(firstDefined(equation.B, equation.b));
        const c = parseFractionLike(firstDefined(equation.C, equation.c, 0));
        if (![a, b, c].every(Number.isFinite) || (a === 0 && b === 0)) {
            return null;
        }
        return { a: a, b: b, c: c };
    }

    function parseShadeInequality(text) {
        const raw = String(text || '').replace(/\s+/g, '');
        const matched = raw.match(/^([+-]?(?:\d+(?:\/\d+)?))x([+-](?:\d+(?:\/\d+)?))y([+-](?:\d+(?:\/\d+)?))(≤|≥|<=|>=|<|>)0$/);
        if (!matched) {
            return null;
        }
        const a = parseFractionLike(matched[1]);
        const b = parseFractionLike(matched[2]);
        const c = parseFractionLike(matched[3]);
        if (![a, b, c].every(Number.isFinite)) {
            return null;
        }
        return { a: a, b: b, c: c, op: matched[4] };
    }

    function inequalityHolds(parsed, x, y) {
        const value = parsed.a * x + parsed.b * y + parsed.c;
        if (parsed.op === '≤' || parsed.op === '<=') {
            return value <= 1e-8;
        }
        if (parsed.op === '≥' || parsed.op === '>=') {
            return value >= -1e-8;
        }
        if (parsed.op === '<') {
            return value < -1e-8;
        }
        if (parsed.op === '>') {
            return value > 1e-8;
        }
        return false;
    }

    function resolveShadeTestPoint(visualSpec, lines, xMin, xMax, yMin, yMax) {
        const shade = visualSpec && visualSpec.shade;
        if (!shade || typeof shade !== 'object') {
            return null;
        }
        if (Array.isArray(shade.test_point) && shade.test_point.length >= 2) {
            const x = Number(shade.test_point[0]);
            const y = Number(shade.test_point[1]);
            if (Number.isFinite(x) && Number.isFinite(y)) {
                return { x: x, y: y };
            }
        }
        const parsed = parseShadeInequality(shade.inequality);
        if (!parsed) {
            return null;
        }
        for (let i = 1; i < 13; i += 1) {
            for (let j = 1; j < 13; j += 1) {
                const x = xMin + (xMax - xMin) * i / 13;
                const y = yMin + (yMax - yMin) * j / 13;
                const onBoundary = lines.some(function (line) {
                    const coeff = lineCoefficients(line);
                    return coeff && Math.abs(coeff.a * x + coeff.b * y + coeff.c) < 1e-6;
                });
                if (!onBoundary && inequalityHolds(parsed, x, y)) {
                    return { x: x, y: y };
                }
            }
        }
        return null;
    }

    function clipPolygonHalfPlane(polygon, a, b, c, keepPositive) {
        function valueAt(point) {
            return a * point.x + b * point.y + c;
        }
        function isInside(point) {
            const value = valueAt(point);
            if (Math.abs(value) <= 1e-8) {
                return true;
            }
            return keepPositive ? value > 0 : value < 0;
        }
        function intersection(p, q) {
            const vp = valueAt(p);
            const vq = valueAt(q);
            const denom = vp - vq;
            const t = Math.abs(denom) < 1e-12 ? 0 : vp / denom;
            return { x: p.x + (q.x - p.x) * t, y: p.y + (q.y - p.y) * t };
        }
        if (!polygon.length) {
            return [];
        }
        const output = [];
        for (let index = 0; index < polygon.length; index += 1) {
            const current = polygon[index];
            const previous = polygon[(index + polygon.length - 1) % polygon.length];
            const currentIn = isInside(current);
            const previousIn = isInside(previous);
            if (currentIn) {
                if (!previousIn) {
                    output.push(intersection(previous, current));
                }
                output.push(current);
            } else if (previousIn) {
                output.push(intersection(previous, current));
            }
        }
        return output;
    }

    function drawInequalityShade(context, mapX, mapY, visualSpec, xMin, xMax, yMin, yMax, opacity) {
        const lines = []
            .concat(Array.isArray(visualSpec.lines) ? visualSpec.lines : [])
            .concat((Array.isArray(visualSpec.drawable_primitives) ? visualSpec.drawable_primitives : []).filter(function (item) {
                return item && item.type === 'line';
            }));
        const probe = resolveShadeTestPoint(visualSpec, lines, xMin, xMax, yMin, yMax);
        if (!probe || !lines.length || typeof context.fill !== 'function') {
            return;
        }
        let polygon = [
            { x: xMin, y: yMin },
            { x: xMax, y: yMin },
            { x: xMax, y: yMax },
            { x: xMin, y: yMax }
        ];
        lines.forEach(function (line) {
            const coeff = lineCoefficients(line);
            if (!coeff) {
                return;
            }
            const probeValue = coeff.a * probe.x + coeff.b * probe.y + coeff.c;
            if (Math.abs(probeValue) <= 1e-8) {
                return;
            }
            polygon = clipPolygonHalfPlane(polygon, coeff.a, coeff.b, coeff.c, probeValue > 0);
        });
        if (polygon.length < 3) {
            return;
        }
        context.save();
        context.beginPath();
        polygon.forEach(function (point, index) {
            const px = mapX(point.x);
            const py = mapY(point.y);
            if (index === 0) {
                context.moveTo(px, py);
            } else {
                context.lineTo(px, py);
            }
        });
        context.closePath();
        context.globalAlpha = Math.max(0.12, Math.min(0.28, opacity));
        context.fillStyle = '#2563eb';
        context.fill();
        context.restore();
    }

    function renderCoordinatePlaneInRect(context, visualSpec, destRect, options) {
        const opts = normalizeOptions(options);
        const axis = visualSpec.axis_range || {};
        const xRange = visualSpec.x_range || [axis.x_min, axis.x_max];
        const yRange = visualSpec.y_range || [axis.y_min, axis.y_max];
        const xMin = Number(firstDefined(xRange[0], axis.x_min, -10));
        const xMax = Number(firstDefined(xRange[1], axis.x_max, 10));
        const yMin = Number(firstDefined(yRange[0], axis.y_min, -10));
        const yMax = Number(firstDefined(yRange[1], axis.y_max, 10));
        if (!(xMax > xMin) || !(yMax > yMin)) {
            return false;
        }

        const width = Math.max(1, destRect.width);
        const height = Math.max(1, destRect.height);
        const scaleMode = visualSpec.scale_mode || resolveScaleMode(visualSpec) || SCALE_MODE.CARTESIAN_EQUAL_UNITS;
        const plot = buildPlotMapper(destRect, xMin, xMax, yMin, yMax, opts, scaleMode);
        const mapX = plot.mapX;
        const mapY = plot.mapY;
        const opacity = opts.visualOpacity;
        const plotTop = plot.plotTop;
        const plotHeight = plot.plotHeight;
        const padding = plot.padding;
        const gridLeft = plot.plotLeft;
        const gridRight = plot.plotLeft + plot.usedWidth;
        const gridTop = plotTop + padding;
        const gridBottom = plot.plotBottom;

        if (destRect.label) {
            context.fillStyle = applyFadedColor('#374151', Math.min(1, opacity + 0.2));
            context.font = width < 180 ? '600 10px sans-serif' : '600 12px sans-serif';
            context.textAlign = 'center';
            context.textBaseline = 'top';
            context.fillText(destRect.label, destRect.x + width / 2, destRect.y + 1);
        }

        const clipBox = {
            minX: destRect.x + 1,
            minY: destRect.y + (destRect.label ? 13 : 1),
            maxX: destRect.x + width - 1,
            maxY: destRect.y + height - 1
        };
        const canClip = typeof context.save === 'function' && typeof context.restore === 'function';
        if (canClip) {
            context.save();
            if (typeof context.rect === 'function' && typeof context.clip === 'function') {
                context.beginPath();
                context.rect(clipBox.minX, clipBox.minY, Math.max(1, clipBox.maxX - clipBox.minX), Math.max(1, clipBox.maxY - clipBox.minY));
                context.clip();
            }
        }

        context.strokeStyle = applyFadedColor('#e5e7eb', Math.min(1, opacity + 0.15));
        context.lineWidth = 1;
        // Measured-figure questions set show_grid=false so lengths cannot be read off unit squares.
        const showGrid = visualSpec.show_grid !== false;
        const showAxisTicks = visualSpec.show_axis_ticks !== false;
        const xNiceStep = chooseNiceTickStep(xMax - xMin, plot.unitScaleX, width < 220 ? 22 : 28);
        const yNiceStep = chooseNiceTickStep(yMax - yMin, plot.unitScaleY, width < 220 ? 20 : 26);
        const xTickStep = visualSpec.junior_workbook_readable_diagram === true ? Math.max(1, Math.ceil(xNiceStep)) : xNiceStep;
        const yTickStep = visualSpec.junior_workbook_readable_diagram === true ? Math.max(1, Math.ceil(yNiceStep)) : yNiceStep;
        // Minor grid follows major tick spacing when the plane is dense.
        const unitQuestionGrid = visualSpec.point_only_question === true || visualSpec.blank_drawing_plane === true;
        const xGridStep = showGrid ? (unitQuestionGrid ? 1 : (xTickStep >= 2 ? xTickStep : 1)) : 0;
        const yGridStep = showGrid ? (unitQuestionGrid ? 1 : (yTickStep >= 2 ? yTickStep : 1)) : 0;
        if (xGridStep > 0) {
            enumerateTicks(xMin, xMax, xGridStep).forEach(function (value) {
                context.beginPath();
                context.moveTo(mapX(value), gridTop);
                context.lineTo(mapX(value), gridBottom);
                context.stroke();
            });
        }
        if (yGridStep > 0) {
            enumerateTicks(yMin, yMax, yGridStep).forEach(function (value) {
                context.beginPath();
                context.moveTo(gridLeft, mapY(value));
                context.lineTo(gridRight, mapY(value));
                context.stroke();
            });
        }

        const points = Array.isArray(visualSpec.points) ? visualSpec.points : [];
        let axisDecor = {labels: []};
        if (visualSpec.show_cartesian_axes !== false) {
            context.strokeStyle = applyFadedColor('#374151', opacity);
            context.lineWidth = 1.5;
            if (xMin <= 0 && xMax >= 0) {
                context.beginPath();
                context.moveTo(mapX(0), gridTop);
                context.lineTo(mapX(0), gridBottom);
                context.stroke();
            }
            if (yMin <= 0 && yMax >= 0) {
                context.beginPath();
                context.moveTo(gridLeft, mapY(0));
                context.lineTo(gridRight, mapY(0));
                context.stroke();
            }

            axisDecor = drawCartesianAxisDecorations(context, mapX, mapY, {
                xMin: xMin,
                xMax: xMax,
                yMin: yMin,
                yMax: yMax,
                clipBox: clipBox,
                opacity: opacity,
                unitScaleX: plot.unitScaleX,
                unitScaleY: plot.unitScaleY,
                compact: width < 220,
                avoidPointBoxes: visualSpec.point_only_question === true ? points.filter(p=>!p.label_only).map(p=>{
                    const px=mapX(Number(Array.isArray(p)?p[0]:p.x)),py=mapY(Number(Array.isArray(p)?p[1]:p.y));
                    return {left:px-5,right:px+5,top:py-5,bottom:py+5};
                }) : undefined,
                showTicks: showAxisTicks
            });

        }

        drawInequalityShade(context, mapX, mapY, visualSpec, xMin, xMax, yMin, yMax, opacity);

        const marks = Array.isArray(visualSpec.right_angle_marks) ? visualSpec.right_angle_marks : [];
        marks.forEach(function (mark) {
            drawRightAngleMark(context, mapX, mapY, mark, opacity);
        });

        const primitives = Array.isArray(visualSpec.drawable_primitives)
            ? visualSpec.drawable_primitives
            : [];
        const lines = []
            .concat(Array.isArray(visualSpec.lines) ? visualSpec.lines : [])
            .concat(primitives.filter(function (item) {
                return item && item.type === 'line';
            }));
        const lineColors = ['#1565c0', '#c2410c'];
        const circleColors = ['#0f766e', '#7c3aed', '#b45309'];
        lines.forEach(function (line, lineIndex) {
            const color = visualSpec.render_explicit_line_styles && /^#[0-9a-fA-F]{6}$/.test(String(line.color || '')) ? line.color : lineColors[lineIndex % lineColors.length];
            context.strokeStyle = applyFadedColor(color, opacity);
            context.lineWidth = 2.2;
            if (typeof context.setLineDash === 'function') {
                context.setLineDash(String(line.style || '').toLowerCase() === 'dashed' ? [7, 5] : []);
            }
            if (hasNumericThroughPoints(line, points)) {
                const p1 = resolvePointReference(line.through_points[0], points);
                const p2 = resolvePointReference(line.through_points[1], points);
                if (p1 && p2) {
                    const extended = line.extend === false
                        ? { x1: p1.x, y1: p1.y, x2: p2.x, y2: p2.y }
                        : (extendLineToBounds(p1, p2, xMin, xMax, yMin, yMax) || { x1: p1.x, y1: p1.y, x2: p2.x, y2: p2.y });
                    drawLineSegment(context, mapX, mapY, extended.x1, extended.y1, extended.x2, extended.y2, clipBox);
                    drawLineLabel(context, mapX, mapY, extended.x1, extended.y1, extended.x2, extended.y2, line.label, color, opacity);
                    return;
                }
            }
            if (String(line.type || '').trim() === 'slope_intercept') {
                const slope = parseFractionLike(line.m);
                const intercept = line.b === null || line.b === undefined
                    ? NaN
                    : parseFractionLike(line.b);
                if (Number.isFinite(slope) && Number.isFinite(intercept)) {
                    drawLineSegment(
                        context,
                        mapX,
                        mapY,
                        xMin,
                        slope * xMin + intercept,
                        xMax,
                        slope * xMax + intercept,
                        clipBox
                    );
                }
                return;
            }
            const equation = line.equation || line;
            const coefficientA = parseFractionLike(firstDefined(equation.A, equation.a));
            const coefficientB = parseFractionLike(firstDefined(equation.B, equation.b));
            const constantC = parseFractionLike(firstDefined(equation.C, equation.c, 0));
            if (![coefficientA, coefficientB, constantC].every(Number.isFinite)) {
                return;
            }
            if (coefficientB !== 0) {
                drawLineSegment(
                    context,
                    mapX,
                    mapY,
                    xMin,
                    (-coefficientA * xMin - constantC) / coefficientB,
                    xMax,
                    (-coefficientA * xMax - constantC) / coefficientB,
                    clipBox
                );
            } else if (coefficientA !== 0) {
                const xValue = -constantC / coefficientA;
                drawLineSegment(context, mapX, mapY, xValue, yMin, xValue, yMax, clipBox);
            }
        });
        if (typeof context.setLineDash === 'function') {
            context.setLineDash([]);
        }

        // Circles (Ch4 circle.plane parametric visuals)
        const circles = Array.isArray(visualSpec.circles) ? visualSpec.circles : [];
        circles.forEach(function (circle, circleIndex) {
            const h = parseFractionLike(firstDefined(circle.h, circle.cx, circle.x));
            const k = parseFractionLike(firstDefined(circle.k, circle.cy, circle.y));
            const r = parseFractionLike(firstDefined(circle.r, circle.radius));
            if (![h, k, r].every(Number.isFinite) || r <= 0) {
                return;
            }
            const color = circleColors[circleIndex % circleColors.length];
            context.strokeStyle = applyFadedColor(color, opacity);
            context.lineWidth = 2.0;
            context.beginPath();
            const rx = Math.abs(mapX(h + r) - mapX(h));
            const ry = Math.abs(mapY(k + r) - mapY(k));
            const radiusPx = Math.max(1, (rx + ry) / 2);
            context.arc(mapX(h), mapY(k), radiusPx, 0, Math.PI * 2);
            context.stroke();
            if (circle.show_center !== false) {
                context.fillStyle = applyFadedColor(color, opacity);
                context.beginPath();
                context.arc(mapX(h), mapY(k), width < 180 ? 2 : 2.5, 0, Math.PI * 2);
                context.fill();
            }
            const clabel = String(circle.label || '');
            if (clabel) {
                context.fillStyle = applyFadedColor(color, opacity);
                context.font = width < 180 ? '600 10px sans-serif' : '600 12px sans-serif';
                context.textAlign = 'left';
                context.textBaseline = 'bottom';
                context.fillText(formatDiagramLabel(clabel) || clabel, mapX(h + r * 0.7), mapY(k + r * 0.7));
            }
        });

        // Curves: function graphs sampled server-side as [x, y] polylines. Samples
        // outside the y-range are omitted, so a jump in x starts a new segment.
        const curves = Array.isArray(visualSpec.curves) ? visualSpec.curves : [];
        const placedCurveLabels = [];
        const curveColors = ['#1565c0', '#c2410c', '#15803d', '#7c3aed'];
        curves.forEach(function (curve, curveIndex) {
            const samples = (curve && Array.isArray(curve.points) ? curve.points : []).map(function (p) {
                return Array.isArray(p) ? { x: Number(p[0]), y: Number(p[1]) } : { x: Number(p && p.x), y: Number(p && p.y) };
            }).filter(function (p) {
                return Number.isFinite(p.x) && Number.isFinite(p.y);
            });
            if (samples.length < 2) {
                return;
            }
            const isPolygon = getVisualKind(visualSpec) === 'polygon';
            let step = Infinity;
            for (let i = 1; i < samples.length; i += 1) {
                const dx = Math.abs(samples[i].x - samples[i - 1].x);
                if (dx > 0) {
                    step = Math.min(step, dx);
                }
            }
            const color = curve.color || curveColors[curveIndex % curveColors.length];
            context.strokeStyle = applyFadedColor(color, opacity);
            context.lineWidth = 2.2;
            if (typeof context.setLineDash === 'function') {
                context.setLineDash(String(curve.style || '').toLowerCase() === 'dashed' ? [7, 5] : []);
            }
            context.beginPath();
            samples.forEach(function (p, i) {
                // Polygon vertices are ordered by perimeter, not by x-coordinate.
                const gap = !isPolygon && i > 0 && Math.abs(p.x - samples[i - 1].x) > step * 1.5 + 1e-9;
                if (i === 0 || gap) {
                    context.moveTo(mapX(p.x), mapY(p.y));
                } else {
                    context.lineTo(mapX(p.x), mapY(p.y));
                }
            });
            context.stroke();
            if (typeof context.setLineDash === 'function') {
                context.setLineDash([]);
            }
            const curveLabel = String(curve.label || '');
            if (!curveLabel) {
                return;
            }
            const anchor = Array.isArray(curve.label_at) && curve.label_at.length >= 2
                ? { x: Number(curve.label_at[0]), y: Number(curve.label_at[1]) }
                : samples[samples.length - 1];
            if (!Number.isFinite(anchor.x) || !Number.isFinite(anchor.y)) {
                return;
            }
            const display = formatDiagramLabel(curveLabel) || curveLabel;
            context.font = width < 180 ? '600 12px sans-serif' : '600 13px sans-serif';
            const textWidth = typeof context.measureText === 'function'
                ? Number(context.measureText(display).width) || 0
                : display.length * 7;
            const px = Math.min(Math.max(mapX(anchor.x) + 4, clipBox.minX + 2), clipBox.maxX - textWidth - 2);
            let py = Math.min(Math.max(mapY(anchor.y) - 4, clipBox.minY + 14), clipBox.maxY - 2);
            // Curves that end close together must not print their labels on top of each other:
            // step the label down (then up) until it clears every label already placed.
            const labelHeight = width < 180 ? 13 : 15;
            const overlaps = function (top) {
                return placedCurveLabels.some(function (box) {
                    return px < box.right && px + textWidth > box.left && top - labelHeight < box.bottom && top > box.top;
                });
            };
            const baseline = py;
            for (let step = 1; step <= 6 && overlaps(py); step += 1) {
                const down = baseline + Math.ceil(step / 2) * (labelHeight + 1) * (step % 2 === 1 ? 1 : -1);
                if (down >= clipBox.minY + 14 && down <= clipBox.maxY - 2) {
                    py = down;
                }
            }
            placedCurveLabels.push({ left: px, right: px + textWidth, top: py - labelHeight, bottom: py });
            context.fillStyle = applyFadedColor(color, opacity);
            context.textAlign = 'left';
            context.textBaseline = 'bottom';
            context.fillText(display, px, py);
        });

        drawArrows(context, mapX, mapY, visualSpec, points, clipBox, opacity);

        const hideUnlabeled = visualSpec.hide_unlabeled_points === true;
        const pointLabelBoxes = (axisDecor.labels || []).slice();
        if (visualSpec.point_only_question === true) {
            points.forEach(point => {
                const x=mapX(Number(Array.isArray(point)?point[0]:point.x));
                const y=mapY(Number(Array.isArray(point)?point[1]:point.y));
                if (Number.isFinite(x) && Number.isFinite(y) && !point.label_only) {
                    pointLabelBoxes.push({left:x-4,right:x+4,top:y-4,bottom:y+4});
                }
            });
        }
        points.forEach(function (point) {
            const xValue = Number(Array.isArray(point) ? point[0] : point.x);
            const yValue = Number(Array.isArray(point) ? point[1] : point.y);
            const label = String(Array.isArray(point) ? '' : (point.label || ''));
            if (!Number.isFinite(xValue) || !Number.isFinite(yValue)) {
                return;
            }
            if (hideUnlabeled && !label) {
                return;
            }
            if (!point.label_only) {
                context.fillStyle = applyFadedColor('#111827', opacity);
                context.beginPath();
                context.arc(mapX(xValue), mapY(yValue), width < 180 ? 2 : 2.5, 0, Math.PI * 2);
                context.fill();
            }
            if (label) {
                const display = formatDiagramLabel(label);
                context.font = width < 180 ? '600 10px sans-serif' : '600 12px sans-serif';
                if (display) {
                    const textWidth = typeof context.measureText === 'function'
                        ? Number(context.measureText(display).width) || 0
                        : display.length * 7;
                    // The writable Kangxuan rectangle uses an exterior F
                    // label even if a transport adapter drops per-point styling.
                    const isKangxuanCorner = visualSpec.kangxuan_33_geometry === true
                        && label === 'F' && !point.label_only;
                    const juniorAxisOffset = visualSpec.point_only_question === true && visualSpec.show_cartesian_axes !== false
                        ? (Math.abs(yValue) < 1e-9 ? [xValue < 0 ? -7 : 7, -9]
                            : Math.abs(xValue) < 1e-9 ? [9, -4] : null) : null;
                    const offset = isKangxuanCorner ? [-9, 4]
                        : juniorAxisOffset || (Array.isArray(point.label_offset_px) && point.label_offset_px.length === 2
                        && point.label_offset_px.every(Number.isFinite) ? point.label_offset_px : null);
                    let preferLeft = offset ? offset[0] >= 0 : xValue >= 0;
                    let px = mapX(xValue) + (offset ? offset[0] : (preferLeft ? 5 : -5));
                    let py = mapY(yValue) + (offset ? offset[1] : (yValue >= 0 ? 4 : -3));
                    if (visualSpec.point_only_question === true && visualSpec.show_cartesian_axes !== false) {
                        const used = pointLabelBoxes;
                        const baseX=mapX(xValue), baseY=mapY(yValue);
                        // Pick a measured label box, not merely a fixed
                        // offset; avoid the actual tick/name labels at this
                        // viewport and earlier point labels.
                        const offsets=[[8,-7],[-8,-7],[8,19],[-8,19],[12,-14],[-12,-14],[12,23],[-12,23],[18,-9],[-18,-9],[18,20],[-18,20]];
                        for (const [ox,oy] of offsets) {
                            const align=ox>=0;
                            const xx=align ? Math.min(Math.max(baseX+ox,clipBox.minX+2),clipBox.maxX-textWidth-2)
                                : Math.max(Math.min(baseX+ox,clipBox.maxX-2),clipBox.minX+textWidth+2);
                            const yy=Math.min(Math.max(baseY+oy,clipBox.minY+12),clipBox.maxY-2);
                            const box={left:align?xx:xx-textWidth,right:align?xx+textWidth:xx,top:yy-13,bottom:yy};
                            if (!used.some(o=>box.left<o.right+3 && box.right>o.left-3 && box.top<o.bottom+3 && box.bottom>o.top-3)) {
                                preferLeft=align;px=xx;py=yy;used.push(box);break;
                            }
                        }
                    }
                    // Keep labels inside the clipped plot so edge ticks/points stay readable.
                    if (preferLeft) {
                        px = Math.min(Math.max(px, clipBox.minX + 2), clipBox.maxX - textWidth - 2);
                        context.textAlign = 'left';
                    } else {
                        px = Math.max(Math.min(px, clipBox.maxX - 2), clipBox.minX + textWidth + 2);
                        context.textAlign = 'right';
                    }
                    py = Math.min(Math.max(py, clipBox.minY + 12), clipBox.maxY - 2);
                    context.textBaseline = 'bottom';
                    context.fillText(display, px, py);
                }
            }
        });
        if (canClip) {
            context.restore();
        }
        trackRenderBounds({
            minX: plot.plotLeft,
            minY: destRect.y + (destRect.showLabel === false ? 0 : plot.labelHeight),
            maxX: plot.plotLeft + plot.usedWidth,
            maxY: plot.plotBottom,
            width: plot.usedWidth,
            height: plot.plotBottom - (destRect.y + (destRect.showLabel === false ? 0 : plot.labelHeight)) + 1
        });
        recordPlotRenderMeta(plot, visualSpec, {
            axisTickStepX: axisDecor.xStep,
            axisTickStepY: axisDecor.yStep,
            axisTickLabelCount: (axisDecor.labels || []).length
        });
        return true;
    }

    function renderCoordinatePlane(context, visualSpec, width, height, options, destRect) {
        const rect = destRect || { x: 0, y: 0, width: width, height: height, showLabel: false };
        return renderCoordinatePlaneInRect(context, visualSpec, rect, options);
    }

    function renderMultiFigureGrid(context, visualSpec, width, height, options) {
        const panels = buildMultiFigurePanels(visualSpec);
        if (!panels.length) {
            return false;
        }
        const opts = normalizeOptions(options);
        const offsetX = Number.isFinite(opts.offsetX) ? opts.offsetX : 0;
        const offsetY = Number.isFinite(opts.offsetY) ? opts.offsetY : 0;
        const grid = (visualSpec.diagram_role === 'junior_coordinate_practice_pair' && width < 500 && panels.length === 2)
            ? {cells:[0,1].map(i => ({x:5,y:5+i*(height/2),width:width-10,height:height/2-10}))}
            : computeMultiFigureGrid(panels.length, width, height, opts.padding);
        let bounds = null;
        panels.forEach(function (panel, index) {
            const cell = grid.cells[index];
            if (!cell) {
                return;
            }
            renderCoordinatePlaneInRect(context, panel.spec, {
                x: offsetX + cell.x,
                y: offsetY + cell.y,
                width: cell.width,
                height: cell.height,
                label: panel.label,
                showLabel: true
            }, Object.assign({}, opts, { padding: Math.max(4, Math.min(opts.padding, 8)) }));
            bounds = mergeRenderBounds(bounds, getLastRenderBounds());
        });
        trackRenderBounds(bounds);
        return true;
    }

    function renderLineChartInRect(context, visualSpec, destRect, options) {
        const opts = normalizeOptions(options);
        let dataPoints = normalizeDataPoints(visualSpec.data_points);
        if (dataPoints.length < 2) {
            dataPoints = buildCumulativeDataPointsFromRows(visualSpec);
        }
        if (dataPoints.length < 2) {
            const points = Array.isArray(visualSpec.points) ? visualSpec.points : [];
            dataPoints = points.map(function (point) {
                return {
                    x: Number(Array.isArray(point) ? point[0] : point.x),
                    y: Number(Array.isArray(point) ? point[1] : point.y)
                };
            }).filter(function (point) {
                return Number.isFinite(point.x) && Number.isFinite(point.y);
            });
        }
        if (dataPoints.length < 2) {
            return false;
        }
        const xRange = Array.isArray(visualSpec.x_range) && visualSpec.x_range.length >= 2
            ? [Number(visualSpec.x_range[0]), Number(visualSpec.x_range[1])]
            : computeNumericRange(dataPoints.map(function (point) { return point.x; }), 0, 10, 0.08);
        const cumulative = getVisualKind(visualSpec).indexOf('cumulative_frequency') >= 0;
        const yRange = Array.isArray(visualSpec.y_range) && visualSpec.y_range.length >= 2
            ? [Number(visualSpec.y_range[0]), Number(visualSpec.y_range[1])]
            : computeNumericRange(dataPoints.map(function (point) { return point.y; }), 0, 10, 0.08);
        if (cumulative) {
            yRange[0] = Math.max(0, yRange[0]);
            yRange[1] = Math.max(yRange[0] + 1, yRange[1]);
        }
        const tiered = visualSpec.show_tiered_axis_guides === true;
        const labelled = (tiered || cumulative) && typeof context.fillText === 'function';
        const axisLabels = visualSpec.labels || {};
        // Reserve space for numbers and unit labels within the figure, not the ink area.
        const chartRect = labelled ? Object.assign({}, destRect, {
            x: destRect.x + (cumulative ? 30 : 22),
            y: destRect.y + (cumulative ? 14 : 0),
            width: Math.max(1, destRect.width - (cumulative ? 30 : 22)),
            height: Math.max(1, destRect.height - (cumulative ? 44 : 20))
        }) : destRect;
        const plot = buildIndependentAxesPlotMapper(chartRect, xRange[0], xRange[1], yRange[0], yRange[1], opts);
        const mapX = plot.mapX;
        const mapY = plot.mapY;
        const opacity = opts.visualOpacity;
        const chartTop = mapY(yRange[1]);
        const chartRight = mapX(xRange[1]);
        const allX = Array.from(new Set(dataPoints.map(point => point.x))).sort((a, b) => a - b);
        const tickStride = cumulative ? Math.max(1, Math.ceil(allX.length / Math.max(3, Math.floor(chartRect.width / 38)))) : 1;
        const xTicks = labelled ? allX.filter((_, index) => index % tickStride === 0 || index === allX.length - 1) : [];
        const yTicks = cumulative && labelled
            ? enumerateTicks(yRange[0], yRange[1], Math.max(1, Math.ceil(24 / plot.unitScaleY), Math.ceil(chooseNiceTickStep(yRange[1] - yRange[0], plot.unitScaleY, 30))))
            : tiered && labelled ? Array.from(new Set(dataPoints.map(point => point.y))) : [];

        if (cumulative && labelled && yRange[0] === 0) yTicks.unshift(0);

        context.strokeStyle = applyFadedColor('#e5e7eb', Math.min(1, opacity + 0.15));
        context.lineWidth = 1;
        function drawVertical(tick) {
            context.beginPath();
            context.moveTo(mapX(tick), chartTop);
            context.lineTo(mapX(tick), plot.plotBottom);
            context.stroke();
        }
        function drawHorizontal(tick) {
            context.beginPath();
            context.moveTo(plot.plotLeft, mapY(tick));
            context.lineTo(chartRight, mapY(tick));
            context.stroke();
        }
        if (labelled) {
            // Fees are large relative to the canvas; a grid line on every dollar
            // makes a solid gray block. Use guides only at graph breakpoints.
            xTicks.forEach(drawVertical);
            if (cumulative && plot.unitScaleY >= 2.8 && yRange[1] - yRange[0] <= 60) {
                // Minor lines make the exact counts readable without crowding the labels.
                context.strokeStyle = applyFadedColor('#f1f5f9', opacity);
                enumerateTicks(yRange[0], yRange[1], 1).forEach(drawHorizontal);
                context.strokeStyle = applyFadedColor('#cbd5e1', opacity);
            }
            yTicks.forEach(drawHorizontal);
        } else {
            for (let tick = Math.ceil(xRange[0]); tick <= Math.floor(xRange[1]); tick += 1) drawVertical(tick);
            for (let tick = Math.ceil(yRange[0]); tick <= Math.floor(yRange[1]); tick += 1) drawHorizontal(tick);
        }

        context.strokeStyle = applyFadedColor('#374151', opacity);
        context.lineWidth = 1.5;
        context.beginPath();
        if (labelled) {
            context.moveTo(plot.plotLeft, chartTop);
            context.lineTo(plot.plotLeft, plot.plotBottom);
            context.lineTo(chartRight, plot.plotBottom);
        } else {
            context.moveTo(plot.plotLeft, plot.plotBottom);
            context.lineTo(plot.plotLeft, chartTop);
            context.lineTo(chartRight, chartTop);
        }
        context.stroke();

        context.strokeStyle = applyFadedColor('#1565c0', opacity);
        context.lineWidth = 2.2;
        context.beginPath();
        dataPoints.forEach(function (point, index) {
            const xPos = mapX(point.x);
            const yPos = mapY(point.y);
            if (index === 0) {
                context.moveTo(xPos, yPos);
            } else {
                context.lineTo(xPos, yPos);
            }
        });
        context.stroke();

        const lines = Array.isArray(visualSpec.lines) ? visualSpec.lines : [];
        lines.forEach(function (line) {
            if (!hasNumericThroughPoints(line, dataPoints)) {
                return;
            }
            const p1 = resolvePointReference(line.through_points[0], dataPoints);
            const p2 = resolvePointReference(line.through_points[1], dataPoints);
            if (!p1 || !p2) {
                return;
            }
            context.beginPath();
            context.moveTo(mapX(p1.x), mapY(p1.y));
            context.lineTo(mapX(p2.x), mapY(p2.y));
            context.stroke();
        });

        context.fillStyle = applyFadedColor('#dc2626', opacity);
        dataPoints.forEach(function (point) {
            context.beginPath();
            context.arc(mapX(point.x), mapY(point.y), destRect.width < 180 ? 2.5 : 3.5, 0, Math.PI * 2);
            context.fill();
        });
        if (labelled) {
            context.save();
            context.fillStyle = '#334155';
            const fontSize = destRect.width < 220 ? 11 : 13;
            context.font = `${fontSize}px sans-serif`;
            context.textBaseline = 'top';
            context.textAlign = 'center';
            xTicks.forEach(tick => context.fillText(formatTickNumber(tick), mapX(tick), plot.plotBottom + 4));
            context.textBaseline = 'middle';
            context.textAlign = 'right';
            yTicks.forEach(tick => context.fillText(formatTickNumber(tick), plot.plotLeft - 5, mapY(tick)));
            context.textBaseline = 'top';
            context.textAlign = 'left';
            context.fillText(axisLabels.y_axis || axisLabels.yAxis || visualSpec.y_label || '', destRect.x + 4, destRect.y + 1);
            context.textAlign = 'right';
            context.textBaseline = 'bottom';
            context.fillText(axisLabels.x_axis || axisLabels.xAxis || visualSpec.x_label || '', chartRight, destRect.y + destRect.height - 1);
            context.restore();
            trackRenderBounds({
                minX: destRect.x, minY: destRect.y,
                maxX: destRect.x + destRect.width, maxY: destRect.y + destRect.height,
                width: destRect.width, height: destRect.height
            });
        } else {
            trackRenderBounds({
                minX: plot.plotLeft,
                minY: plot.plotTop,
                maxX: plot.plotLeft + plot.usedWidth,
                maxY: plot.plotBottom,
                width: plot.usedWidth,
                height: plot.plotBottom - plot.plotTop + 1
            });
        }
        recordPlotRenderMeta(plot, visualSpec);
        return true;
    }

    function renderCumulativeFrequencyChartInRect(context, visualSpec, destRect, options) {
        return renderLineChartInRect(context, visualSpec, destRect, options);
    }

    function renderToContext(context, visualSpec, width, height, options) {
        if (!context || !isVisualSpecRenderable(visualSpec)) {
            return false;
        }
        const normalized = normalizeVisualSpecForRendering(visualSpec);
        const opts = normalizeOptions(options);
        const cssWidth = Math.max(1, Number(width) || 1);
        const cssHeight = Math.max(1, Number(height) || 1);
        const region = opts.layoutRegion || {
            x: 0,
            y: 0,
            width: cssWidth,
            height: cssHeight
        };
        setLastRenderBounds(null);
        setLastRenderMeta(null);
        if (!opts.layoutRegion) {
            // Canvas callers draw in CSS pixels into a potentially HiDPI backing store.
            const scale = Number(options && options.canvasBackingScale) || 1;
            context.setTransform(scale, 0, 0, scale, 0, 0);
            context.clearRect(0, 0, cssWidth, cssHeight);
            if (opts.backgroundFill) {
                context.fillStyle = opts.backgroundFill;
                context.fillRect(0, 0, cssWidth, cssHeight);
            }
        }
        const scaleMode = normalized.scale_mode || resolveScaleMode(normalized);
        if (scaleMode === SCALE_MODE.CHART_INDEPENDENT_AXES && chartSpecIsRenderable(normalized)) {
            return renderLineChartInRect(context, normalized, region, opts);
        }
        if (isMultiFigureSpec(normalized)) {
            return renderMultiFigureGrid(
                context,
                normalized,
                region.width,
                region.height,
                Object.assign({}, opts, { offsetX: region.x, offsetY: region.y })
            );
        }
        return renderCoordinatePlaneInRect(context, normalized, {
            x: region.x,
            y: region.y,
            width: region.width,
            height: region.height,
            showLabel: false
        }, opts);
    }

    function renderToCanvas(canvas, visualSpec, options) {
        if (!canvas || !isVisualSpecRenderable(visualSpec)) {
            return false;
        }
        const context = canvas.getContext && canvas.getContext('2d');
        if (!context) {
            return false;
        }
        const resolved = resolveCanvasSize(canvas, options);
        const opts = resolved.opts;
        if (opts.manageCanvasSize) {
            canvas.width = Math.round(resolved.cssWidth * opts.devicePixelRatio);
            canvas.height = Math.round(resolved.cssHeight * opts.devicePixelRatio);
            context.setTransform(opts.devicePixelRatio, 0, 0, opts.devicePixelRatio, 0, 0);
        }
        return renderToContext(context, visualSpec, resolved.cssWidth, resolved.cssHeight,
            Object.assign({}, opts, { canvasBackingScale: opts.manageCanvasSize ? opts.devicePixelRatio : 1 }));
    }

    function computeContainRect(naturalWidth, naturalHeight, containerWidth, containerHeight, padding) {
        const pad = Number.isFinite(padding) ? padding : 20;
        const innerWidth = Math.max(1, containerWidth - pad * 2);
        const innerHeight = Math.max(1, containerHeight - pad * 2);
        const nw = Math.max(1, Number(naturalWidth) || 1);
        const nh = Math.max(1, Number(naturalHeight) || 1);
        const scale = Math.min(innerWidth / nw, innerHeight / nh);
        const drawWidth = nw * scale;
        const drawHeight = nh * scale;
        return {
            x: (containerWidth - drawWidth) / 2,
            y: (containerHeight - drawHeight) / 2,
            width: drawWidth,
            height: drawHeight,
            scale: scale
        };
    }

    function projectLabeledPoints(visualSpec, destRect, options) {
        const opts = normalizeOptions(options || {});
        const spec = normalizeVisualSpecForRendering(visualSpec) || visualSpec || {};
        const points = Array.isArray(spec.points) ? spec.points : [];
        const axis = spec.axis_range || {};
        const xRange = spec.x_range || [axis.x_min, axis.x_max];
        const yRange = spec.y_range || [axis.y_min, axis.y_max];
        const xMin = Number(firstDefined(xRange[0], axis.x_min, -10));
        const xMax = Number(firstDefined(xRange[1], axis.x_max, 10));
        const yMin = Number(firstDefined(yRange[0], axis.y_min, -10));
        const yMax = Number(firstDefined(yRange[1], axis.y_max, 10));
        const rect = destRect || { x: 0, y: 0, width: 300, height: 200, showLabel: false };
        if (!(xMax > xMin) || !(yMax > yMin)) {
            return { points: {}, unitScale: null };
        }
        const scaleMode = spec.scale_mode || resolveScaleMode(spec) || SCALE_MODE.CARTESIAN_EQUAL_UNITS;
        const plot = buildPlotMapper(rect, xMin, xMax, yMin, yMax, opts, scaleMode);
        const out = {};
        points.forEach(function (point) {
            const label = String(Array.isArray(point) ? '' : (point.label || '')).trim();
            const xValue = Number(Array.isArray(point) ? point[0] : point.x);
            const yValue = Number(Array.isArray(point) ? point[1] : point.y);
            if (!label || !Number.isFinite(xValue) || !Number.isFinite(yValue)) {
                return;
            }
            out[label] = { x: plot.mapX(xValue), y: plot.mapY(yValue) };
        });
        return {
            points: out,
            unitScale: plot.unitScale,
            unitScaleX: plot.unitScaleX,
            unitScaleY: plot.unitScaleY,
            plotLeft: plot.plotLeft,
            plotBottom: plot.plotBottom
        };
    }

    return {
        SCALE_MODE: SCALE_MODE,
        hasDrawablePrimitives: hasDrawablePrimitives,
        getVisualKind: getVisualKind,
        resolveScaleMode: resolveScaleMode,
        normalizeVisualSpecForRendering: normalizeVisualSpecForRendering,
        isVisualSpecRenderable: isVisualSpecRenderable,
        requiresVisualRendering: requiresVisualRendering,
        isMultiFigureSpec: isMultiFigureSpec,
        isChartSpec: isChartSpec,
        buildMultiFigurePanels: buildMultiFigurePanels,
        computeMultiFigureGrid: computeMultiFigureGrid,
        buildEqualScalePlotMapper: buildEqualScalePlotMapper,
        buildIndependentAxesPlotMapper: buildIndependentAxesPlotMapper,
        buildPlotMapper: buildPlotMapper,
        projectLabeledPoints: projectLabeledPoints,
        getLastRenderBounds: getLastRenderBounds,
        getLastRenderMeta: getLastRenderMeta,
        renderToContext: renderToContext,
        renderToCanvas: renderToCanvas,
        computeContainRect: computeContainRect,
        looksLikeMathDiagramLabel: looksLikeMathDiagramLabel,
        formatDiagramLabel: formatDiagramLabel,
        diagramLabelExposesRawLatex: diagramLabelExposesRawLatex,
        chooseNiceTickStep: chooseNiceTickStep,
        enumerateTicks: enumerateTicks,
        formatTickNumber: formatTickNumber
    };
}));
