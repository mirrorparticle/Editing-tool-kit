/*  Proportional Representation — motion graphics builder for After Effects
    ---------------------------------------------------------------------------
    HOW TO RUN: After Effects > File > Scripts > Run Script File... > pick this file.
    It builds every motion-graphics comp (1080x1920, 30 fps) with plain, editable
    layers and saves the project next to the Premiere project as:
        <parent of this folder>\Proportional representation.aep

    EDITING LATER
    - Every comp has a layer "BG (turn off to show footage)". Turn it off and the
      graphic sits on top of whatever is below it in Premiere (your real footage).
    - The background design lives once in "00 BG (shared)". Change it there and
      every graphic updates.
    - Numbers that count up are driven by a "Value" / "Count" slider on the layer
      (Effects panel). Change the last keyframe to change the number.
    - 3D words: edit the text of the layer ending in "FRONT"; the depth layers
      behind it copy it automatically.
    - Fonts: Impact + Arial Black (installed on every Windows PC).
*/
(function () {
    var DIR = File($.fileName).parent;           // ...\PR Assets
    var ROOT = DIR.parent;                       // ...\Claude Projects
    var SAVE = new File(ROOT.fsName + "/Proportional representation.aep");

    var W = 1080, H = 1920, FPS = 30;
    var F_DISP = "Impact", F_BODY = "Arial-Black", F_DOT = "ArialMT";
    var DOT = "●";

    var C = {
        bg: "07090F", white: "F5F7FA", dim: "8A93A6", grey: "3B4456",
        saffron: "FF8A1F", blue: "2F7BFF", red: "FF3B4E", teal: "1FE0A8",
        gold: "FFC83D", purple: "A970FF", pink: "FF5FA2", card: "141B2B"
    };

    function rgb(h) {
        return [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255, parseInt(h.substr(4, 2), 16) / 255];
    }
    function shade(h, k) {
        var c = rgb(h);
        return [c[0] * k, c[1] * k, c[2] * k];
    }

    /* ---------- keyframe helpers ---------- */
    function easeAll(prop) {
        try {
            var n = 1;
            var t = prop.propertyValueType;
            if (t != PropertyValueType.TwoD_SPATIAL && t != PropertyValueType.ThreeD_SPATIAL && prop.value instanceof Array) n = prop.value.length;
            var e = [];
            for (var j = 0; j < n; j++) e.push(new KeyframeEase(0, 80));
            for (var k = 1; k <= prop.numKeys; k++) prop.setTemporalEaseAtKey(k, e, e);
        } catch (err) {}
    }
    function K(prop, times, vals, linear) {
        for (var i = 0; i < times.length; i++) prop.setValueAtTime(Math.max(0, times[i]), vals[i]);
        if (!linear) easeAll(prop);
        return prop;
    }
    function P(l) { return l.property("ADBE Transform Group"); }
    function pop(l, t, big) {
        var s = P(l).property("ADBE Scale");
        var v = s.value;
        var o = big ? 260 : 0;
        if (l.nullLayer) {
            // a null's opacity does not reach its children, so hide them with scale 0
            if (t > 0.03) K(s, [t - 0.03, t, t + 0.18, t + 0.3], [[0, 0, 100], [o, o, 100], [v[0] * 1.1, v[1] * 1.1, v[2]], v]);
            else K(s, [t, t + 0.18, t + 0.3], [[o, o, 100], [v[0] * 1.1, v[1] * 1.1, v[2]], v]);
            return;
        }
        K(s, [t, t + 0.18, t + 0.3], [[o, o, 100], [v[0] * 1.1, v[1] * 1.1, v[2]], v]);
        K(P(l).property("ADBE Opacity"), [t, t + 0.08], [0, 100]);
    }
    function hideUntil(n, t) { // 3D nulls: scale 0 until t
        var s = P(n).property("ADBE Scale");
        if (t > 0.02) K(s, [t - 0.02, t], [[0, 0, 0], [100, 100, 100]], true);
    }
    function zIn(n, t1, t2, zFrom) {
        var p = P(n).property("ADBE Position"), v = p.value;
        K(p, [t1, t2], [[v[0], v[1], zFrom], [v[0], v[1], 0]]);
    }
    function fadeIn(l, t, d) { K(P(l).property("ADBE Opacity"), [t, t + (d || 0.25)], [0, 100]); }
    function fadeOut(l, t, d) { K(P(l).property("ADBE Opacity"), [t, t + (d || 0.25)], [100, 0]); }
    function rise(l, t) {
        var p = P(l).property("ADBE Position"), v = p.value;
        K(p, [t, t + 0.35], [[v[0], v[1] + 90], v]);
        fadeIn(l, t, 0.2);
    }

    /* ---------- layer helpers ---------- */
    function txt(comp, name, str, o) {
        var l = comp.layers.addText(str);
        l.name = name;
        var sp = l.property("ADBE Text Properties").property("ADBE Text Document");
        var d = sp.value;
        d.resetCharStyle();
        d.font = o.font || F_DISP;
        var fsz = o.size || 100, boost = 1;
        if (fsz > 1200) { boost = fsz / 1200; fsz = 1200; } // AE max font size is 1296
        d.fontSize = fsz;
        d.applyFill = true;
        d.fillColor = rgb(o.color || C.white);
        d.applyStroke = false;
        if (o.stroke) { d.applyStroke = true; d.strokeColor = rgb(o.stroke); d.strokeWidth = o.strokeW || 6; d.strokeOverFill = false; }
        d.justification = o.just || ParagraphJustification.CENTER_JUSTIFY;
        if (o.tracking) d.tracking = o.tracking;
        if (o.leading) { d.autoLeading = false; d.leading = o.leading; }
        sp.setValue(d);
        P(l).property("ADBE Position").setValue(o.pos || [W / 2, H / 2]);
        if (boost != 1) P(l).property("ADBE Scale").setValue([100 * boost, 100 * boost, 100]);
        return l;
    }
    function shapeLayer(comp, name) {
        var l = comp.layers.addShape();
        l.name = name;
        return l;
    }
    function addGroup(l, gname) {
        var g = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
        g.name = gname || "Shape";
        return g.property("ADBE Vectors Group");
    }
    function rect(comp, name, w, h, col, pos, o) {
        o = o || {};
        var l = shapeLayer(comp, name);
        var c = addGroup(l, "Box");
        var r = c.addProperty("ADBE Vector Shape - Rect");
        r.property("ADBE Vector Rect Size").setValue([w, h]);
        r.property("ADBE Vector Rect Roundness").setValue(o.round || 0);
        if (o.left) r.property("ADBE Vector Rect Position").setValue([w / 2, 0]);
        if (col) {
            var f = c.addProperty("ADBE Vector Graphic - Fill");
            f.property("ADBE Vector Fill Color").setValue(rgb(col));
        }
        if (o.stroke) {
            var s = c.addProperty("ADBE Vector Graphic - Stroke");
            s.property("ADBE Vector Stroke Color").setValue(rgb(o.stroke));
            s.property("ADBE Vector Stroke Width").setValue(o.strokeW || 8);
        }
        P(l).property("ADBE Position").setValue(pos);
        return l;
    }
    function ring(comp, name, r, width, col, pos, trimTo) {
        var l = shapeLayer(comp, name);
        var c = addGroup(l, "Ring");
        var e = c.addProperty("ADBE Vector Shape - Ellipse");
        e.property("ADBE Vector Ellipse Size").setValue([r * 2, r * 2]);
        var s = c.addProperty("ADBE Vector Graphic - Stroke");
        s.property("ADBE Vector Stroke Color").setValue(rgb(col));
        s.property("ADBE Vector Stroke Width").setValue(width);
        if (trimTo !== undefined) {
            var tr = c.addProperty("ADBE Vector Filter - Trim");
            tr.property("ADBE Vector Trim End").setValue(trimTo);
        }
        P(l).property("ADBE Position").setValue(pos);
        return l;
    }
    function trimProp(l) {
        return l.property("ADBE Root Vectors Group").property(1).property("ADBE Vectors Group").property("ADBE Vector Filter - Trim").property("ADBE Vector Trim End");
    }
    function slider(l, name, v) {
        var fx = l.property("ADBE Effect Parade").addProperty("ADBE Slider Control");
        fx.name = name;
        fx.property(1).setValue(v || 0);
        return fx.property(1);
    }
    function setExpr(prop, e) { try { prop.expression = e; } catch (err) {} }
    function srcText(l) { return l.property("ADBE Text Properties").property("ADBE Text Document"); }
    function nul(comp, name, pos, three) {
        var n = comp.layers.addNull();
        n.name = name;
        n.enabled = true;
        if (three) n.threeDLayer = true;
        P(n).property("ADBE Position").setValue(pos || [W / 2, H / 2]);
        return n;
    }
    function parentAll(arr, p) { for (var i = 0; i < arr.length; i++) arr[i].parent = p; }

    /* pill = rounded box + text, grouped under a null; returns the null */
    function pill(comp, name, str, fill, textCol, pos, size, o) {
        o = o || {};
        var t = txt(comp, name + " TEXT", str, { font: F_DISP, size: size || 80, color: textCol, pos: [pos[0], pos[1]] });
        var r = t.sourceRectAtTime(0, false);
        var bx = rect(comp, name + " BOX", r.width + 70, r.height + 34, o.outline ? null : fill,
            [pos[0], pos[1] + r.top + r.height / 2], { round: 18, stroke: o.outline ? fill : null, strokeW: 10 });
        bx.moveAfter(t);
        var n = nul(comp, name, [pos[0], pos[1]]);
        parentAll([t, bx], n);
        if (o.rot) P(n).property("ADBE Rotate Z").setValue(o.rot);
        return n;
    }

    /* Indian-format counter text driven by a slider */
    function counter(comp, name, target, t1, t2, o) {
        // AE sliders stop at 1,000,000, so the slider is a 0-100% progress and
        // the target number lives in the expression (edit TARGET to change it)
        var l = txt(comp, name, "0", o);
        var s = slider(l, "Progress %", 0);
        K(s, [t1, t2], [0, 100]);
        setExpr(srcText(l),
            'var TARGET=' + target + ';' +
            'var n=Math.round(effect("Progress %")(1)/100*TARGET);' +
            'function inr(x){var s=String(x);if(s.length<=3)return s;var a=s.slice(-3),b=s.slice(0,-3);' +
            'b=b.replace(/\\B(?=(\\d{2})+(?!\\d))/g,",");return b+","+a;}' +
            'inr(n)+"' + (o.suffix || "") + '"');
        return l;
    }

    /* 543-dot grid; colour layer reveals `Count` dots in reading order */
    function dotGrid(comp, name, total, cols, col, pos, o) {
        o = o || {};
        var s = "";
        for (var i = 0; i < total; i++) {
            s += DOT;
            if ((i + 1) % cols == 0 && i < total - 1) s += "\r";
        }
        var l = txt(comp, name, s, { font: F_DOT, size: o.size || 44, color: col, pos: pos, just: ParagraphJustification.LEFT_JUSTIFY, tracking: o.tracking || 150, leading: o.leading || 33 });
        if (o.count !== undefined) {
            var cnt = slider(l, "Count", 0);
            if (o.countKeys) K(cnt, o.countKeys[0], o.countKeys[1]);
            var an = l.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator");
            an.name = "Reveal";
            an.property("ADBE Text Animator Properties").addProperty("ADBE Text Opacity").setValue(0);
            var sel = an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
            try {
                sel.property("ADBE Text Range Advanced").property("ADBE Text Range Units").setValue(2); // index
            } catch (e1) {}
            var ok = false;
            try {
                var st = sel.property("ADBE Text Index Start");
                st.expression = 'var n=Math.round(effect("Count")(1));n+Math.floor(n/' + cols + ')';
                sel.property("ADBE Text Index End").setValue(total + Math.floor(total / cols) + 5);
                ok = true;
            } catch (e2) {}
            if (!ok) {
                try {
                    var all = total + Math.floor(total / cols);
                    sel.property("ADBE Text Percent Start").expression = 'var n=Math.round(effect("Count")(1));(n+Math.floor(n/' + cols + '))/' + all + '*100';
                    sel.property("ADBE Text Percent End").setValue(100);
                } catch (e3) {}
            }
        }
        return l;
    }

    /* fake-extruded 3D word: FRONT layer + depth copies, all under a 3D null */
    function word3D(comp, name, str, size, col, side, pos, depth) {
        depth = depth || 10;
        var n = nul(comp, name + " (3D CTRL)", [pos[0], pos[1], 0], true);
        var front = txt(comp, name + " FRONT", str, { font: F_DISP, size: size, color: col, pos: [pos[0], pos[1]] });
        front.threeDLayer = true;
        var made = [front];
        for (var i = 1; i <= depth; i++) {
            var b = txt(comp, name + " depth " + i, str, { font: F_DISP, size: size, color: side, pos: [pos[0], pos[1]] });
            b.threeDLayer = true;
            var k = 1 - i / (depth * 1.8);
            var d = srcText(b).value;
            d.fillColor = shade(side, k);
            srcText(b).setValue(d);
            setExpr(srcText(b), 'thisComp.layer("' + name + ' FRONT").text.sourceText');
            b.moveAfter(made[made.length - 1]);
            P(b).property("ADBE Position").setValue([pos[0] + i * 0.8, pos[1] + i * 0.8, i * 4]);
            made.push(b);
        }
        parentAll(made, n);
        return n;
    }

    /* ---------- project ---------- */
    if (!app.project) app.newProject();
    if (app.project.numItems > 0) app.newProject();
    app.beginUndoGroup("Build PR motion graphics");

    var fShared = app.project.items.addFolder("_Shared");
    var fMG = app.project.items.addFolder("Motion Graphics");
    var fImg = app.project.items.addFolder("Images");

    // shared background
    var BG = app.project.items.addComp("00 BG (shared)", W, H, 1, 120, FPS);
    BG.parentFolder = fShared;
    BG.layers.addSolid(rgb(C.bg), "Base colour", W, H, 1);
    try {
        var grid = BG.layers.addSolid([0, 0, 0], "Grid", W, H, 1);
        grid.property("ADBE Effect Parade").addProperty("ADBE Grid");
        grid.blendingMode = BlendingMode.SCREEN;
        P(grid).property("ADBE Opacity").setValue(7);
    } catch (e) {}
    try {
        var glow = shapeLayer(BG, "Top glow");
        var gc = addGroup(glow, "Glow");
        gc.addProperty("ADBE Vector Shape - Ellipse").property("ADBE Vector Ellipse Size").setValue([1500, 1100]);
        gc.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(rgb("1A2440"));
        P(glow).property("ADBE Position").setValue([540, 560]);
        glow.property("ADBE Effect Parade").addProperty("ADBE Gaussian Blur 2").property(1).setValue(260);
        P(glow).property("ADBE Opacity").setValue(70);
    } catch (e) {}

    var order = [];
    function scene(name, dur, threeD) {
        var c = app.project.items.addComp(name, W, H, 1, dur, FPS);
        c.parentFolder = fMG;
        var b = c.layers.add(BG);
        b.name = "BG (turn off to show footage)";
        b.outPoint = dur;
        if (threeD) {
            var cam = c.layers.addCamera("Camera", [W / 2, H / 2]);
        }
        order.push(c);
        return c;
    }

    /* ===== 01 HOOK: 2.3 crore votes, 0 MPs  (0.00 – 7.82) ===== */
    (function () {
        var c = scene("01 Hook - Votes Counter", 7.82);
        var lab = txt(c, "Label - Lok Sabha", "LOK SABHA ELECTION", { font: F_BODY, size: 40, color: C.saffron, tracking: 120, pos: [540, 210] });
        fadeIn(lab, 0, 0.3);
        var yr = txt(c, "Year", "2014", { size: 330, pos: [540, 640] });
        pop(yr, 0.05);
        K(P(yr).property("ADBE Position"), [1.8, 2.2], [[540, 640], [540, 360]]);
        K(P(yr).property("ADBE Scale"), [1.8, 2.2], [[100, 100, 100], [48, 48, 100]]);
        var cnt = counter(c, "Votes counter", 22946182, 1.96, 3.9, { size: 175, pos: [540, 820] });
        pop(cnt, 1.9);
        var l2 = txt(c, "Label - voted for", "INDIANS VOTED FOR", { font: F_BODY, size: 46, pos: [540, 905], tracking: 60 });
        fadeIn(l2, 2.0);
        var one = txt(c, "One party", "ONE PARTY", { size: 120, pos: [540, 1050] });
        pop(one, 4.6);
        var bsp = pill(c, "Party chip", "BSP", C.blue, C.white, [540, 1190], 80);
        pop(bsp, 5.3);
        var grp = nul(c, "VOTES GROUP", [540, 960]);
        parentAll([cnt, l2, one, bsp], grp);
        K(P(grp).property("ADBE Position"), [5.8, 6.3], [[540, 960], [540, 700]]);
        K(P(grp).property("ADBE Scale"), [5.8, 6.3], [[100, 100, 100], [72, 72, 100]]);
        var mps = txt(c, "Label - their MPs", "THEIR MPs IN PARLIAMENT", { font: F_BODY, size: 44, color: C.dim, pos: [540, 1170], tracking: 60 });
        fadeIn(mps, 6.0);
        var zero = txt(c, "Zero", "0", { size: 620, color: C.red, pos: [540, 1720] });
        pop(zero, 6.8, true);
        setExpr(P(zero).property("ADBE Position"), '(time>6.8&&time<7.25)?wiggle(30,22):value');
    })();

    /* ===== 02 ZERO (7.82 – 8.97) ===== */
    (function () {
        var c = scene("02 Zero", 1.15, true);
        var w = word3D(c, "ZERO", "0", 1000, C.red, "5A0B17", [540, 1250], 14);
        K(P(w).property("ADBE Rotate Y"), [0, 0.4], [300, -12]);
        zIn(w, 0, 0.4, 1500);
        P(w).property("ADBE Rotate X").setValue(6);
        var r = ring(c, "Shockwave", 220, 30, C.red, [540, 900]);
        K(P(r).property("ADBE Scale"), [0.2, 0.9], [[100, 100, 100], [420, 420, 100]]);
        K(P(r).property("ADBE Opacity"), [0.2, 0.9], [100, 0]);
        var lab = txt(c, "Label", "MPs FOR 2.3 CRORE VOTERS", { font: F_BODY, size: 46, pos: [540, 1500], tracking: 40 });
        fadeIn(lab, 0.2);
    })();

    /* ===== 03 MAJORITY: 31% votes -> 282 seats (8.97 – 18.97) ===== */
    (function () {
        var c = scene("03 Majority - 31 percent", 10.0);
        var lab = txt(c, "Label", "SAME ELECTION · 2014", { font: F_BODY, size: 40, color: C.dim, pos: [540, 190], tracking: 100 });
        fadeIn(lab, 0.7);
        var v = txt(c, "31 percent", "31% OF VOTES", { size: 190, color: C.saffron, pos: [540, 430] });
        pop(v, 2.88);
        var grey = dotGrid(c, "Seats - all 543", 543, 23, C.grey, [160, 600]);
        fadeIn(grey, 0.3, 0.6);
        var won = dotGrid(c, "Seats - won (Count)", 543, 23, C.saffron, [160, 600], { count: 0, countKeys: [[5.1, 6.8], [0, 282]] });
        var seats = txt(c, "Seats counter", "0", { size: 150, pos: [540, 1530] });
        setExpr(srcText(seats), 'Math.round(thisComp.layer("Seats - won (Count)").effect("Count")(1))+" / 543 SEATS"');
        fadeIn(seats, 5.0);
        var stamp = pill(c, "Stamp - full majority", "FULL MAJORITY", C.gold, C.gold, [540, 1000], 100, { outline: true, rot: -8 });
        pop(stamp, 6.3, true);
        P(stamp).property("ADBE Scale").setValueAtTime(8.1, [100, 100, 100]);
        P(stamp).property("ADBE Scale").setValueAtTime(8.3, [0, 0, 100]);
        // votes vs seats bars
        var rows = [["VOTES", 31, C.saffron, 3.6, 1640], ["SEATS", 52, C.gold, 6.3, 1730]];
        for (var i = 0; i < rows.length; i++) {
            var R = rows[i];
            var lb = txt(c, "Bar label " + R[0], R[0], { font: F_BODY, size: 36, color: C.dim, pos: [120, R[4] + 14], just: ParagraphJustification.LEFT_JUSTIFY });
            var bg = rect(c, "Bar track " + R[0], 600, 56, "1A2030", [300, R[4]], { left: true, round: 12 });
            var fl = rect(c, "Bar fill " + R[0], 600 * R[1] / 100, 56, R[2], [300, R[4]], { left: true, round: 12 });
            K(P(fl).property("ADBE Scale"), [R[3], R[3] + 0.8], [[0, 100, 100], [100, 100, 100]]);
            var pc = txt(c, "Bar % " + R[0], R[1] + "%", { size: 64, color: R[2], pos: [960, R[4] + 24], just: ParagraphJustification.RIGHT_JUSTIFY });
            fadeIn(lb, R[3]); fadeIn(bg, R[3]); fadeIn(pc, R[3] + 0.6);
        }
        var gov = pill(c, "Formed the govt", "FORMED THE GOVT", C.saffron, C.bg, [540, 1010], 100);
        pop(gov, 8.42);
        var src = txt(c, "Source", "Source: Election Commission of India", { font: F_BODY, size: 22, color: C.dim, pos: [1040, 60], just: ParagraphJustification.RIGHT_JUSTIFY });
    })();

    /* ===== 04 FIRST PAST THE POST (18.97 – 22.47) ===== */
    (function () {
        var c = scene("04 First Past The Post", 3.5, true);
        try {
            var floor = c.layers.addSolid(rgb("120A02"), "Floor grid", 2600, 2600, 1);
            floor.property("ADBE Effect Parade").addProperty("ADBE Grid");
            floor.blendingMode = BlendingMode.SCREEN;
            floor.threeDLayer = true;
            P(floor).property("ADBE Rotate X").setValue(80);
            P(floor).property("ADBE Position").setValue([540, 1500, 400]);
            setExpr(P(floor).property("ADBE Position"), 'value+[0,0,-((time*900)%200)]');
            P(floor).property("ADBE Opacity").setValue(35);
        } catch (e) {}
        var lab = txt(c, "Label", "THIS IS CALLED", { font: F_BODY, size: 46, color: C.dim, pos: [540, 330], tracking: 120 });
        fadeIn(lab, 0.1);
        var words = [["FIRST", 1.3, C.white, "3A4256", 640], ["PAST", 1.75, C.white, "3A4256", 880], ["THE POST", 2.4, C.saffron, "7A3B00", 1120]];
        for (var i = 0; i < words.length; i++) {
            var w = word3D(c, words[i][0], words[i][0], 230, words[i][2], words[i][3], [540, words[i][4]], 10);
            K(P(w).property("ADBE Rotate X"), [words[i][1], words[i][1] + 0.35], [-95, 0]);
            hideUntil(w, words[i][1]);
            setExpr(P(w).property("ADBE Rotate Y"), 'Math.sin(time*1.6+' + i + ')*7');
        }
    })();

    /* ===== 05 BAR RACE (22.47 – 33.11) ===== */
    (function () {
        var c = scene("05 Bar Race - 35 percent wins", 10.64);
        var lab = txt(c, "Label", "ONE SEAT · 5 CANDIDATES", { font: F_BODY, size: 40, color: C.dim, pos: [540, 230], tracking: 100 });
        var ttl = txt(c, "Title", "MOST VOTES WINS", { size: 130, pos: [540, 380] });
        fadeIn(lab, 0.5); pop(ttl, 0.55);
        var fin = rect(c, "Finish line", 8, 880, C.white, [850, 1000], {});
        P(fin).property("ADBE Opacity").setValue(35);
        var cand = [["A", 35, C.saffron], ["B", 25, C.blue], ["C", 20, C.teal], ["D", 12, C.purple], ["E", 8, C.pink]];
        var maxW = 620;
        for (var i = 0; i < cand.length; i++) {
            var y = 620 + i * 165, cd = cand[i];
            var n = nul(c, "Candidate " + cd[0], [540, y]);
            var badge = shapeLayer(c, "Badge " + cd[0]);
            var bc = addGroup(badge, "Circle");
            bc.addProperty("ADBE Vector Shape - Ellipse").property("ADBE Vector Ellipse Size").setValue([96, 96]);
            var bfill = bc.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color");
            bfill.setValue(rgb(cd[2]));
            P(badge).property("ADBE Position").setValue([140, y]);
            var bl = txt(c, "Badge letter " + cd[0], cd[0], { size: 64, color: C.bg, pos: [140, y + 24] });
            var bar = rect(c, "Bar " + cd[0], maxW * cd[1] / 35, 100, cd[2], [220, y], { left: true, round: 16 });
            var sp = [1, 1.15, 1.05, 1.1, 1.12][i];
            K(P(bar).property("ADBE Scale"), [1.1, 1.1 + 2.64 / sp], [[0, 100, 100], [100, 100, 100]]);
            var pc = txt(c, "Percent " + cd[0], cd[1] + "%", { size: 66, color: cd[2], pos: [240 + maxW * cd[1] / 35, y + 24], just: ParagraphJustification.LEFT_JUSTIFY });
            fadeIn(pc, 3.6);
            if (i > 0) {
                var bfc = bar.property("ADBE Root Vectors Group").property(1).property("ADBE Vectors Group").property("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color");
                K(bfc, [6.49, 6.75], [rgb(cd[2]), rgb(C.grey)]);
                K(bfill, [6.49, 6.75], [rgb(cd[2]), rgb(C.grey)]);
                parentAll([badge, bl, bar, pc], n);
                K(P(n).property("ADBE Position"), [9.89, 10.5], [[540, y], [540 + (i % 2 ? 80 : -60), y + 1300]]);
                K(P(n).property("ADBE Rotate Z"), [9.89, 10.5], [0, i % 2 ? 14 : -12]);
            } else {
                parentAll([badge, bl, bar, pc], n);
            }
        }
        var win = pill(c, "Tag - winner", "WINNER", C.gold, C.bg, [700, 520], 70);
        pop(win, 3.88);
        var p35 = txt(c, "Big 35", "35%", { size: 200, color: C.gold, pos: [860, 700] });
        pop(p35, 5.6);
        fadeOut(p35, 6.9, 0.2);
        var brk = rect(c, "65 bracket", 10, 640, C.red, [1010, 1110], {});
        K(P(brk).property("ADBE Scale"), [7.1, 7.45], [[100, 0, 100], [100, 100, 100]]);
        var p65 = txt(c, "65 percent", "65%", { size: 170, color: C.red, pos: [880, 1080] });
        var p65l = txt(c, "65 label", "VOTED AGAINST", { font: F_BODY, size: 32, pos: [880, 1130] });
        pop(p65, 7.1); fadeIn(p65l, 7.2);
        var st = pill(c, "Stamp - elect nobody", "ELECT NOBODY", C.red, C.red, [540, 1200], 140, { outline: true, rot: -7 });
        pop(st, 9.8, true);
    })();

    /* ===== 06 NOT RARE (33.11 – 34.46) ===== */
    (function () {
        var c = scene("06 Not Rare", 1.35, true);
        var a = word3D(c, "NOT", "NOT", 330, C.white, "3A4256", [540, 840], 10);
        zIn(a, 0.12, 0.45, 1600);
        hideUntil(a, 0.12);
        var b = word3D(c, "RARE", "RARE", 420, C.red, "5A0B17", [540, 1230], 12);
        zIn(b, 0.45, 0.75, -1200);
        hideUntil(b, 0.45);
        setExpr(P(a).property("ADBE Rotate Y"), '-14+Math.sin(time*3)*5');
        setExpr(P(b).property("ADBE Rotate Y"), '-14+Math.sin(time*3+1)*5');
    })();

    /* ===== 07 331 OF 543 (34.46 – 48.49) ===== */
    (function () {
        var c = scene("07 331 of 543 MPs", 14.03);
        var lab = txt(c, "Label", "LOK SABHA 2014", { font: F_BODY, size: 40, color: C.saffron, pos: [540, 190], tracking: 100 });
        fadeIn(lab, 0.1);
        var yr = txt(c, "Label 2", "THE LANDMARK YEAR", { font: F_BODY, size: 30, color: C.dim, pos: [540, 245], tracking: 100 });
        fadeIn(yr, 1.7);
        var cnt = counter(c, "MPs counter", 331, 2.84, 5.6, { size: 230, color: C.red, pos: [600, 470], just: ParagraphJustification.RIGHT_JUSTIFY });
        fadeIn(cnt, 2.8, 0.1);
        var of = txt(c, "Of 543", "/ 543 MPs", { size: 110, pos: [620, 470], just: ParagraphJustification.LEFT_JUSTIFY });
        fadeIn(of, 4.64);
        var grey = dotGrid(c, "MPs - all 543", 543, 23, C.grey, [160, 600]);
        fadeIn(grey, 0.2, 0.8);
        var red = dotGrid(c, "MPs - under 50% (Count)", 543, 23, C.red, [160, 600], { count: 0 });
        setExpr(red.property("ADBE Effect Parade").property("Count").property(1), 'thisComp.layer("MPs counter").effect("Progress %")(1)/100*331');
        var ban = pill(c, "Banner", "WON WITH < 50% OF VOTES", C.red, C.white, [540, 1520], 80);
        pop(ban, 7.15);
        var src = txt(c, "Source", "Source: ADR, Lok Sabha 2014 analysis", { font: F_BODY, size: 22, color: C.dim, pos: [1040, 60], just: ParagraphJustification.RIGHT_JUSTIFY });
        var g = nul(c, "GRID GROUP", [540, 960]);
        var kids = [lab, yr, cnt, of, grey, red, ban];
        parentAll(kids, g);
        for (var q = 0; q < kids.length; q++) {
            if (kids[q].nullLayer) continue;
            var op = P(kids[q]).property("ADBE Opacity");
            op.setValueAtTime(9.91, op.valueAtTime(9.9, false));
            op.setValueAtTime(10.3, 0);
        }
        P(ban).property("ADBE Scale").setValueAtTime(9.91, [100, 100, 100]);
        P(ban).property("ADBE Scale").setValueAtTime(10.3, [0, 0, 100]);
        K(P(g).property("ADBE Scale"), [9.91, 10.3], [[100, 100, 100], [80, 80, 100]]);
        // part 2: their own seat
        var l1 = txt(c, "Seat label", "IN THEIR OWN SEAT", { font: F_BODY, size: 40, color: C.dim, pos: [540, 330], tracking: 100 });
        var l2 = txt(c, "Seat title", "MOST VOTERS SAID NO", { size: 130, pos: [540, 470] });
        fadeIn(l1, 10.2); pop(l2, 10.3);
        var base = ring(c, "Donut base", 300, 150, C.grey, [540, 960]);
        var fill = ring(c, "Donut fill", 300, 150, C.red, [540, 960], 0);
        K(trimProp(fill), [10.73, 12.1], [0, 55]);
        fadeIn(base, 10.4); fadeIn(fill, 10.4);
        var mid = txt(c, "Donut text", ">50%", { size: 160, color: C.red, pos: [540, 1015] });
        fadeIn(mid, 11.0);
        var st = pill(c, "Stamp - did not want them", "DID NOT WANT THEM", C.red, C.red, [540, 1450], 110, { outline: true, rot: -6 });
        pop(st, 12.93, true);
    })();

    /* ===== 08 THE FIX - card flip (48.49 – 51.70) ===== */
    (function () {
        var c = scene("08 The Fix - Card Flip", 3.21, true);
        var t = txt(c, "The fix", "THE FIX", { size: 190, pos: [540, 360] });
        pop(t, 0.35);
        var card = nul(c, "CARD (flip)", [540, 1000, 0], true);
        var showFront = 'var r=thisComp.layer("CARD (flip)").transform.yRotation%360;(Math.abs(r)>90&&Math.abs(r)<270)?0:100';
        var showBack = 'var r=thisComp.layer("CARD (flip)").transform.yRotation%360;(Math.abs(r)>90&&Math.abs(r)<270)?100:0';
        var fr = rect(c, "Front - card", 900, 720, C.card, [540, 1000], { round: 40, stroke: C.saffron, strokeW: 6 });
        var f1 = txt(c, "Front - label", "TODAY", { font: F_BODY, size: 40, color: C.dim, pos: [540, 820] });
        var f2 = txt(c, "Front - title", "FIRST PAST\rTHE POST", { size: 170, color: C.saffron, pos: [540, 990], leading: 170 });
        var x1 = rect(c, "Front - cross 1", 760, 26, C.red, [540, 1020], { round: 13 });
        var x2 = rect(c, "Front - cross 2", 760, 26, C.red, [540, 1020], { round: 13 });
        P(x1).property("ADBE Rotate Z").setValue(32); P(x2).property("ADBE Rotate Z").setValue(-32);
        K(P(x1).property("ADBE Scale"), [0.6, 0.85], [[0, 100, 100], [100, 100, 100]]);
        K(P(x2).property("ADBE Scale"), [0.75, 1.0], [[0, 100, 100], [100, 100, 100]]);
        var b0 = rect(c, "Back - card", 900, 720, "0F3B33", [540, 1000], { round: 40, stroke: C.teal, strokeW: 8 });
        var b1 = txt(c, "Back - label", "INSTEAD", { font: F_BODY, size: 40, color: C.teal, pos: [540, 840] });
        var b2 = txt(c, "Back - line 1", "PROPORTIONAL", { size: 140, pos: [540, 1000] });
        var b3 = txt(c, "Back - line 2", "REPRESENTATION", { size: 120, color: C.teal, pos: [540, 1140] });
        var fronts = [fr, f1, f2, x1, x2], backs = [b0, b1, b2, b3];
        var all = fronts.concat(backs);
        for (var i = 0; i < all.length; i++) all[i].threeDLayer = true;
        for (i = 0; i < fronts.length; i++) { setExpr(P(fronts[i]).property("ADBE Opacity"), showFront); P(fronts[i]).property("ADBE Position").setValue([P(fronts[i]).property("ADBE Position").value[0], P(fronts[i]).property("ADBE Position").value[1], i == 0 ? 0 : -2]); }
        for (i = 0; i < backs.length; i++) {
            setExpr(P(backs[i]).property("ADBE Opacity"), showBack);
            P(backs[i]).property("ADBE Rotate Y").setValue(180);
            var pv = P(backs[i]).property("ADBE Position").value;
            P(backs[i]).property("ADBE Position").setValue([pv[0], pv[1], i == 0 ? 2 : 4]);
        }
        parentAll(all, card);
        K(P(card).property("ADBE Rotate Y"), [1.15, 1.65], [0, 180]);
        setExpr(P(card).property("ADBE Rotate X"), 'Math.sin(time*2)*5');
    })();

    /* ===== 09 VOTES = SEATS (51.70 – 55.89) ===== */
    (function () {
        var c = scene("09 Votes equals Seats", 4.19);
        var l = txt(c, "Label", "PROPORTIONAL REPRESENTATION", { font: F_BODY, size: 36, color: C.teal, pos: [540, 300], tracking: 80 });
        var t = txt(c, "Title", "VOTES = SEATS", { size: 150, pos: [540, 450] });
        fadeIn(l, 0); pop(t, 0.05);
        var sides = [["L", 290, "OF THE VOTES", 0.33], ["R", 790, "OF THE SEATS", 2.1]];
        for (var i = 0; i < sides.length; i++) {
            var S = sides[i];
            var bse = ring(c, "Donut " + S[0] + " base", 170, 70, "1E2534", [S[1], 900]);
            var fl = ring(c, "Donut " + S[0], 170, 70, C.teal, [S[1], 900], 0);
            K(trimProp(fl), [S[3], S[3] + 0.9], [0, 30]);
            var pc = txt(c, "Donut " + S[0] + " %", "30%", { size: 110, pos: [S[1], 940] });
            setExpr(srcText(pc), 'Math.round(thisComp.layer("Donut ' + S[0] + '").content("Ring").content("Trim Paths 1").end)+"%"');
            var lb = txt(c, "Donut " + S[0] + " label", S[2], { font: F_BODY, size: 38, pos: [S[1], 1160] });
            fadeIn(bse, S[3] - 0.2); fadeIn(lb, S[3]);
        }
        var eq = txt(c, "Equals", "=", { size: 200, color: C.teal, pos: [540, 970] });
        pop(eq, 2.2);
        var tag = txt(c, "Tagline", "NOBODY'S VOTE IS THROWN AWAY", { font: F_BODY, size: 38, color: C.dim, pos: [540, 1330], tracking: 40 });
        fadeIn(tag, 2.7);
    })();

    /* ===== 10 COUNTRIES (55.89 – 59.76) ===== */
    (function () {
        var c = scene("10 Countries using PR", 3.87, true);
        var l = txt(c, "Label", "ALREADY USING IT", { font: F_BODY, size: 40, color: C.teal, pos: [540, 330], tracking: 120 });
        fadeIn(l, 0);
        var list = [["GERMANY", 0.1, 560], ["NEW ZEALAND", 0.96, 860], ["NEPAL", 2.11, 1160]];
        for (var i = 0; i < list.length; i++) {
            var L = list[i], y = L[2];
            var n = nul(c, "Card " + L[0], [540, y, 0], true);
            var box = rect(c, L[0] + " card", 880, 240, C.card, [540, y], { round: 30, stroke: "1C5E50", strokeW: 4 });
            var name = txt(c, L[0] + " name", L[0], { size: 100, pos: [400, y + 36], just: ParagraphJustification.LEFT_JUSTIFY });
            var parts = [box, name];
            if (i == 0) {
                var st = [["000000", -40], ["DD0000", 0], ["FFCE00", 40]];
                for (var j = 0; j < 3; j++) parts.push(rect(c, "Flag DE " + (j + 1), 200, 40, st[j][0], [250, y + st[j][1]], {}));
            } else {
                var ph = rect(c, "FLAG " + L[0] + " (replace with flag image)", 200, 120, "222A3C", [250, y], { round: 8, stroke: C.dim, strokeW: 3 });
                var pt = txt(c, "Flag code " + L[0], i == 1 ? "NZ" : "NP", { font: F_BODY, size: 50, color: C.dim, pos: [250, y + 18] });
                parts.push(ph, pt);
            }
            var ck = txt(c, L[0] + " check", "✓", { font: "SegoeUISymbol", size: 90, color: C.teal, pos: [900, y + 32] });
            fadeIn(ck, 2.5 + i * 0.12);
            parts.push(ck);
            for (var k = 0; k < parts.length; k++) parts[k].threeDLayer = true;
            parentAll(parts, n);
            K(P(n).property("ADBE Rotate Y"), [L[1], L[1] + 0.45], [i % 2 ? -100 : 100, 0]);
            hideUntil(n, L[1]);
        }
    })();

    /* ===== 11 AMBEDKAR QUOTE (59.76 – 64.58) ===== */
    (function () {
        var c = scene("11 Ambedkar Quote", 4.82, true);
        var imgFile = new File(DIR.fsName + "/ambedkar.jpg");
        if (imgFile.exists) {
            var it = app.project.importFile(new ImportOptions(imgFile));
            it.parentFolder = fImg;
            var ph = c.layers.add(it);
            ph.name = "Photo (Dr. B.R. Ambedkar, public domain)";
            var sc = 1080 / it.width * 100;
            P(ph).property("ADBE Position").setValue([540, it.height * sc / 200]);
            K(P(ph).property("ADBE Scale"), [0, 4.82], [[sc * 1.04, sc * 1.04, 100], [sc * 1.16, sc * 1.16, 100]], true);
            fadeIn(ph, 0, 0.4);
            try {
                var tint = ph.property("ADBE Effect Parade").addProperty("ADBE Tint");
                var lw = ph.property("ADBE Effect Parade").addProperty("ADBE Linear Wipe");
                lw.property(1).setValue(42); lw.property(2).setValue(180); lw.property(3).setValue(380);
            } catch (e) {}
        } else {
            var ph2 = rect(c, "PHOTO (drop the Ambedkar photo here)", 1080, 1000, "222A3C", [540, 500], {});
        }
        var nm = txt(c, "Name", "DR. B.R. AMBEDKAR · 25 NOV 1949", { font: F_BODY, size: 34, color: C.saffron, pos: [80, 1060], just: ParagraphJustification.LEFT_JUSTIFY, tracking: 60 });
        fadeIn(nm, 0.59);
        var lines = [["ONE MAN,", 2.35, C.white, 1240], ["ONE VOTE,", 3.43, C.white, 1420], ["ONE VALUE.", 4.29, C.saffron, 1600]];
        for (var i = 0; i < lines.length; i++) {
            var L = lines[i];
            var t = txt(c, "Quote " + (i + 1), L[0], { size: 190, color: L[2], pos: [80, L[3]], just: ParagraphJustification.LEFT_JUSTIFY });
            t.threeDLayer = true;
            K(P(t).property("ADBE Rotate X"), [L[1], L[1] + 0.35], [-85, 0]);
            fadeIn(t, L[1], 0.12);
        }
    })();

    /* ===== 12 SO TELL ME (64.58 – 65.89) ===== */
    (function () {
        var c = scene("12 So Tell Me", 1.31, true);
        var q = word3D(c, "QUESTION", "?", 1300, C.gold, "6B4A00", [540, 1400], 12);
        var qv = P(q).property("ADBE Position").value;
        P(q).property("ADBE Position").setValue([qv[0], qv[1], 900]);
        P(q).property("ADBE Opacity").setValue(35);
        setExpr(P(q).property("ADBE Rotate Y"), 'time*160');
        var a = word3D(c, "SO", "SO", 280, C.white, "3A4256", [540, 860], 10);
        zIn(a, 0.41, 0.7, 1800);
        hideUntil(a, 0.41);
        var b = word3D(c, "TELL ME", "TELL ME", 300, C.saffron, "7A3B00", [540, 1160], 10);
        zIn(b, 0.55, 0.85, 1800);
        hideUntil(b, 0.55);
    })();

    /* ===== 13 VALUE = 0? (65.89 – 72.10) ===== */
    (function () {
        var c = scene("13 Value equals Zero", 6.21);
        var l = txt(c, "Label", "BSP VOTES · 2014", { font: F_BODY, size: 42, color: C.blue, pos: [540, 420], tracking: 100 });
        fadeIn(l, 0.1);
        var cnt = counter(c, "Votes counter", 22946182, 1.8, 4.1, { size: 175, pos: [540, 620] });
        pop(cnt, 0.1);
        var v = txt(c, "Value =", "VALUE =", { size: 160, color: C.dim, pos: [540, 900] });
        pop(v, 0.76);
        var z = txt(c, "Zero", "0", { size: 640, color: C.red, pos: [470, 1500] });
        pop(z, 4.2, true);
        setExpr(P(z).property("ADBE Position"), '(time>4.2&&time<4.6)?wiggle(30,25):value');
        var q = txt(c, "Question mark", "?", { size: 360, pos: [820, 1500] });
        pop(q, 4.7);
    })();

    app.endUndoGroup();
    try {
        app.project.save(SAVE);
        alert("Done: " + order.length + " motion graphics comps built.\nSaved to:\n" + SAVE.fsName);
    } catch (e) {
        alert("Comps built. Please save the project manually to:\n" + SAVE.fsName + "\n\n" + e.toString());
    }
})();
