/*  story-studio  -  BUILD TEMPLATE LIBRARY
    After Effects > File > Scripts > Run Script File... > this file.

    Builds the reusable motion-graphics templates (see ae/TEMPLATES.md) into the current
    project or a new one, in 9:16 (Shorts) or 16:9 (long-form).
    Every template:
      - reads colours + fonts from "00 STYLE (edit me)"
      - has a "CONTROLS" null (sliders / checkboxes) and/or "EDIT: ..." guide text layers for values
      - animates in over ~1 s, HOLDS, and fades out in the last 0.3 s of the comp.
        -> to make it longer/shorter: Composition > Composition Settings > Duration.
      - has "BG (turn off to show footage)" so it can sit over real footage in Premiere.
    Duplicate a template comp (Ctrl+D) for each use in a video, then edit the copy.
*/
#include "lib/kit.jsxinc"

(function () {
    var vertical = confirm("Build the 9:16 SHORTS template library?\n\nOK = 9:16 (1080 x 1920)\nCancel = 16:9 long-form (1920 x 1080)");
    var W = vertical ? 1080 : 1920, H = vertical ? 1920 : 1080;
    var tag = vertical ? "9x16" : "16x9";
    if (!app.project) app.newProject();
    if (app.project.numItems > 0 && !confirm("Add the templates to the project that is open now?\n\nOK = add here\nCancel = start a new project")) app.newProject();

    app.beginUndoGroup("story-studio template library");
    var st = KIT.setupStyle(W, H);
    var BG = st.bg;
    var lib = KIT.folder("Templates " + tag);

    var cx = W / 2, cy = vertical ? H * 0.43 : H / 2;
    function X(d) { return cx + d; }
    function Y(d) { return cy + d; }
    function make(name, dur, threeD) { return KIT.newComp("T" + name + " [" + tag + "]", W, H, dur || 6, lib, BG, threeD); }
    function controls(c) { var n = KIT.nul(c, "CONTROLS", [60, 60]); n.comment = "Sliders/checkboxes for this template (Effect Controls panel)."; return n; }
    var K = KIT.K, P = KIT.P;

    /* ---------- 01 TITLE SLAM ---------- */
    (function () {
        var c = make("01 Title Slam");
        var k = KIT.txt(c, "Kicker", "KICKER LABEL", { fontRole: "BODY", size: 40, role: "Accent", tracking: 150, pos: [cx, Y(-230)] });
        KIT.fadeIn(k, 0.1);
        var t = KIT.txt(c, "Headline", "BIG\rHEADLINE", { size: 230, leading: 215, pos: [cx, Y(-20)] });
        KIT.pop(t, 0.2, 140);
        var bar = KIT.rect(c, "Underline", 520, 18, [X(-260), Y(250)], { left: true, fill: "Accent", round: 9 });
        K(P(bar).property("ADBE Scale"), [0.45, 0.9], [[0, 100, 100], [100, 100, 100]]);
        KIT.addOuts(c);
    })();

    /* ---------- 02 BIG NUMBER (counts up; any size number) ---------- */
    (function () {
        var c = make("02 Big Number");
        var C = controls(c);
        var prog = KIT.slider(C, "Progress %", 0);
        K(prog, [0.2, 2.0], [0, 100]);
        KIT.checkbox(C, "Indian format", true);
        KIT.editField(c, "target", "22946182");
        KIT.editField(c, "prefix", "");
        KIT.editField(c, "suffix", "");
        var ve = KIT.FMT + 'var C=thisComp.layer("CONTROLS");var p=C.effect("Progress %")(1)/100;' +
            'var T=parseFloat(String(' + KIT.fieldExpr("target") + ').replace(/,/g,""))||0;' +
            'var __v=String(' + KIT.fieldExpr("prefix") + ')+__fmt(T*p,C.effect("Indian format")(1)==1)+String(' + KIT.fieldExpr("suffix") + ');';
        var n = KIT.txt(c, "Number", "0", { size: 200, valueExpr: ve, pos: [cx, Y(40)] });
        KIT.pop(n, 0.15);
        var lab = KIT.txt(c, "Label", "INDIANS VOTED FOR ONE PARTY", { fontRole: "BODY", size: 44, role: "Muted", tracking: 60, pos: [cx, Y(140)] });
        KIT.rise(lab, 0.4);
        var src = KIT.txt(c, "Source", "Source: name the source here", { fontRole: "BODY", size: 26, role: "Muted", pos: [cx, Y(400)] });
        KIT.fadeIn(src, 1.0);
        KIT.addOuts(c);
    })();

    /* ---------- 03 COMPARE BARS (2 rows) ---------- */
    (function () {
        var c = make("03 Compare Bars");
        var C = controls(c);
        KIT.slider(C, "Value A", 31); KIT.slider(C, "Value B", 52); KIT.slider(C, "Max", 100);
        K(KIT.slider(C, "Grow", 0), [0.4, 1.4], [0, 1]);
        var title = KIT.txt(c, "Title", "VOTES vs SEATS", { size: 130, pos: [cx, Y(-260)] });
        KIT.pop(title, 0.05);
        var rows = [["A", "VOTES", "Accent", -40], ["B", "SEATS", "Highlight", 140]];
        for (var i = 0; i < rows.length; i++) {
            var R = rows[i], y = Y(R[3]);
            var lb = KIT.txt(c, "Label " + R[0], R[1], { fontRole: "BODY", size: 38, role: "Muted", pos: [X(-450), y + 14], just: ParagraphJustification.LEFT_JUSTIFY });
            var tr = KIT.rect(c, "Track " + R[0], 620, 76, [X(-230), y], { left: true, fill: "Surface", round: 14 });
            var bar = KIT.rect(c, "Bar " + R[0], 620, 76, [X(-230), y], { left: true, fill: R[2], round: 14 });
            KIT.setExpr(P(bar).property("ADBE Scale"), 'var C=thisComp.layer("CONTROLS");[100*C.effect("Value ' + R[0] + '")(1)/Math.max(1,C.effect("Max")(1))*C.effect("Grow")(1),100]');
            var pc = KIT.txt(c, "Percent " + R[0], "0%", { size: 70, role: R[2], just: ParagraphJustification.RIGHT_JUSTIFY, pos: [X(470), y + 26],
                valueExpr: 'var C=thisComp.layer("CONTROLS");var __v=Math.round(C.effect("Value ' + R[0] + '")(1)*C.effect("Grow")(1))+"%";' });
            KIT.fadeIn(lb, 0.3); KIT.fadeIn(tr, 0.3); KIT.fadeIn(pc, 0.4);
        }
        KIT.addOuts(c);
    })();

    /* ---------- 04 RANKED BARS (5 rows, race) ---------- */
    (function () {
        var c = make("04 Ranked Bars");
        var C = controls(c);
        var vals = [35, 25, 20, 12, 8];
        for (var i = 0; i < 5; i++) KIT.slider(C, "Value " + (i + 1), vals[i]);
        K(KIT.slider(C, "Grow", 0), [0.5, 2.3], [0, 1]);
        var maxE = 'var C=thisComp.layer("CONTROLS");var m=1;for(var j=1;j<=5;j++)m=Math.max(m,C.effect("Value "+j)(1));';
        var title = KIT.txt(c, "Title", "MOST VOTES WINS", { size: 120, pos: [cx, Y(-360)] });
        KIT.pop(title, 0.05);
        var letters = ["A", "B", "C", "D", "E"];
        for (i = 0; i < 5; i++) {
            var y = Y(-200 + i * 140), role = i == 0 ? "Accent" : "Accent 2";
            var b = KIT.ellipse(c, "Badge " + letters[i], 92, [X(-400), y], { fill: role });
            var bl = KIT.txt(c, "Badge letter " + letters[i], letters[i], { size: 62, role: "BG", pos: [X(-400), y + 22] });
            var bar = KIT.rect(c, "Bar " + letters[i], 620, 96, [X(-330), y], { left: true, fill: role, round: 16 });
            KIT.setExpr(P(bar).property("ADBE Scale"), maxE + '[100*C.effect("Value ' + (i + 1) + '")(1)/m*C.effect("Grow")(1),100]');
            var pc = KIT.txt(c, "Value text " + letters[i], "0%", { size: 64, role: role, just: ParagraphJustification.LEFT_JUSTIFY, pos: [X(-300), y + 24],
                valueExpr: 'var C=thisComp.layer("CONTROLS");var __v=Math.round(C.effect("Value ' + (i + 1) + '")(1)*C.effect("Grow")(1))+"%";' });
            KIT.setExpr(P(pc).property("ADBE Position"), maxE + '[' + X(-310) + '+620*C.effect("Value ' + (i + 1) + '")(1)/m*C.effect("Grow")(1),' + (y + 24) + ']');
            KIT.pop(b, 0.2 + i * 0.08);
            KIT.fadeIn(bl, 0.25 + i * 0.08);
        }
        KIT.addOuts(c);
    })();

    /* ---------- 05 UNIT GRID (dots: total vs highlighted) ---------- */
    (function () {
        var c = make("05 Unit Grid");
        var C = controls(c);
        KIT.slider(C, "Total", 543); KIT.slider(C, "Highlight", 282); KIT.slider(C, "Columns", 23);
        K(KIT.slider(C, "Reveal", 0), [0.8, 2.6], [0, 1]);
        var build = 'var C=thisComp.layer("CONTROLS");var n=Math.round(C.effect("Total")(1)),k=Math.max(1,Math.round(C.effect("Columns")(1)));' +
            'var s="";for(var i=0;i<n;i++){s+="\\u25CF";if((i+1)%k==0&&i<n-1)s+="\\r";}';
        function dots(name, role) {
            var l = KIT.txt(c, name, "●", { fontRole: "DOTS", size: 44, role: role, tracking: 150, leading: 33, just: ParagraphJustification.LEFT_JUSTIFY, pos: [X(-372), Y(-330)], noStyle: true });
            KIT.setExpr(l.property("ADBE Text Properties").property("ADBE Text Document"),
                'var S=comp("' + KIT.STYLE_NAME + '");var c=S.layer("PALETTE").effect("' + role + '")("Color");' + build +
                'text.sourceText.style.setFillColor([c[0],c[1],c[2]]).setText(s)');
            return l;
        }
        var all = dots("Dots - all", "Muted");
        KIT.fadeIn(all, 0.2, 0.6);
        var hi = dots("Dots - highlighted", "Accent");
        var an = hi.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator");
        an.name = "Reveal";
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Opacity").setValue(0);
        var sel = an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        var ok = false;
        try {
            sel.property("ADBE Text Range Advanced").property("ADBE Text Range Units").setValue(2);
            sel.property("ADBE Text Index Start").expression = 'var C=thisComp.layer("CONTROLS");var k=Math.max(1,Math.round(C.effect("Columns")(1)));var h=Math.round(C.effect("Highlight")(1)*C.effect("Reveal")(1));h+Math.floor(h/k)';
            sel.property("ADBE Text Index End").setValue(5000);
            ok = true;
        } catch (e) {}
        if (!ok) {
            try {
                sel.property("ADBE Text Percent Start").expression = 'var C=thisComp.layer("CONTROLS");var n=C.effect("Total")(1);C.effect("Highlight")(1)*C.effect("Reveal")(1)/Math.max(1,n)*100';
            } catch (e2) {}
        }
        var cap = KIT.txt(c, "Count", "0", { size: 130, pos: [X(0), Y(560)],
            valueExpr: 'var C=thisComp.layer("CONTROLS");var __v=Math.round(C.effect("Highlight")(1)*C.effect("Reveal")(1))+" / "+Math.round(C.effect("Total")(1));' });
        if (!vertical) { P(cap).property("ADBE Position").setValue([X(620), Y(60)]); }
        KIT.fadeIn(cap, 0.8);
        var lab = KIT.txt(c, "Label", "SEATS", { fontRole: "BODY", size: 40, role: "Muted", tracking: 80, pos: vertical ? [X(0), Y(640)] : [X(620), Y(140)] });
        KIT.fadeIn(lab, 1.0);
        KIT.addOuts(c);
    })();

    /* ---------- 06 PERCENT RING ---------- */
    (function () {
        var c = make("06 Percent Ring");
        var C = controls(c);
        KIT.slider(C, "Percent", 30);
        K(KIT.slider(C, "Grow", 0), [0.3, 1.4], [0, 1]);
        var base = KIT.ring(c, "Ring base", 230, 80, "Surface", [cx, Y(-40)], false);
        var fl = KIT.ring(c, "Ring fill", 230, 80, "Accent", [cx, Y(-40)], true);
        KIT.setExpr(KIT.trimEnd(fl), 'var C=thisComp.layer("CONTROLS");C.effect("Percent")(1)*C.effect("Grow")(1)');
        var pc = KIT.txt(c, "Percent text", "0%", { size: 170, pos: [cx, Y(20)],
            valueExpr: 'var C=thisComp.layer("CONTROLS");var __v=Math.round(C.effect("Percent")(1)*C.effect("Grow")(1))+"%";' });
        var lab = KIT.txt(c, "Label", "OF THE VOTES", { fontRole: "BODY", size: 44, role: "Text", tracking: 60, pos: [cx, Y(330)] });
        KIT.pop(base, 0.05); KIT.pop(fl, 0.05); KIT.fadeIn(pc, 0.3); KIT.rise(lab, 0.5);
        KIT.addOuts(c);
    })();

    /* ---------- 07 STAMP ---------- */
    (function () {
        var c = make("07 Stamp", 4);
        var s = KIT.tag(c, "STAMP", "ELECT NOBODY", [cx, Y(0)], { size: 150, textRole: "Negative", boxRole: "Negative", outline: true, rot: -7 });
        KIT.pop(s, 0.25, 260);
        KIT.addOuts(c);
    })();

    /* ---------- 08 QUOTE CARD ---------- */
    (function () {
        var c = make("08 Quote Card", 7);
        var ph = KIT.rect(c, "PHOTO: replace (Alt-drag footage onto this layer)", 520, 520, [cx, Y(-250)], { fill: "Surface", round: 26 });
        KIT.pop(ph, 0.1);
        var q = KIT.txt(c, "Quote", "“One man, one vote,\rone value.”", { size: 110, leading: 112, pos: [cx, Y(160)] });
        var an = q.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator");
        an.name = "Word reveal";
        an.property("ADBE Text Animator Properties").addProperty("ADBE Text Opacity").setValue(0);
        var sel = an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        try { sel.property("ADBE Text Range Advanced").property("ADBE Text Range Type2").setValue(3); } catch (e) {}
        try { K(sel.property("ADBE Text Percent Start"), [0.6, 2.6], [0, 100], true); } catch (e2) {}
        var who = KIT.txt(c, "Attribution", "DR. B.R. AMBEDKAR · 25 NOV 1949", { fontRole: "BODY", size: 34, role: "Accent", tracking: 60, pos: [cx, Y(420)] });
        KIT.fadeIn(who, 2.4);
        KIT.addOuts(c);
    })();

    /* ---------- 09 LOWER THIRD ---------- */
    (function () {
        var c = make("09 Lower Third", 5);
        var lx = vertical ? 90 : 140, ly = vertical ? H * 0.70 : H * 0.80;
        var bar = KIT.rect(c, "Accent bar", 16, 170, [lx, ly], { fill: "Accent", round: 8 });
        K(P(bar).property("ADBE Scale"), [0.1, 0.4], [[100, 0, 100], [100, 100, 100]]);
        var nm = KIT.txt(c, "Name", "NAME SURNAME", { size: 96, just: ParagraphJustification.LEFT_JUSTIFY, pos: [lx + 40, ly + 5] });
        var rl = KIT.txt(c, "Role", "ROLE / CONTEXT LINE", { fontRole: "BODY", size: 34, role: "Muted", tracking: 60, just: ParagraphJustification.LEFT_JUSTIFY, pos: [lx + 44, ly + 62] });
        KIT.slideX(nm, 0.25, -60); KIT.slideX(rl, 0.4, -60);
        KIT.addOuts(c);
    })();

    /* ---------- 10 VERSUS SPLIT ---------- */
    (function () {
        var c = make("10 Versus");
        var sides = [["L", "Accent", -250, "FIRST PAST\rTHE POST", "31%", -600], ["R", "Accent 2", 250, "PROPORTIONAL", "52%", 600]];
        for (var i = 0; i < 2; i++) {
            var S = sides[i];
            var p = KIT.rect(c, "Panel " + S[0], 470, 760, [X(S[2]), Y(0)], { fill: "Surface", stroke: S[1], strokeW: 6, round: 30 });
            var t = KIT.txt(c, "Title " + S[0], S[3], { size: 70, leading: 70, role: S[1], pos: [X(S[2]), Y(-180)] });
            var v = KIT.txt(c, "Value " + S[0], S[4], { size: 190, pos: [X(S[2]), Y(120)] });
            var l = KIT.txt(c, "Note " + S[0], "LABEL", { fontRole: "BODY", size: 32, role: "Muted", pos: [X(S[2]), Y(220)] });
            KIT.slideX(p, 0.1, S[5]); KIT.slideX(t, 0.2, S[5]); KIT.slideX(v, 0.25, S[5]); KIT.fadeIn(l, 0.6);
        }
        var vs = KIT.ellipse(c, "VS badge", 170, [cx, Y(0)], { fill: "Highlight" });
        var vt = KIT.txt(c, "VS", "VS", { size: 90, role: "BG", pos: [cx, Y(32)] });
        KIT.pop(vs, 0.6); KIT.fadeIn(vt, 0.65, 0.1);
        KIT.addOuts(c);
    })();

    /* ---------- 11 DOCUMENT HIGHLIGHT (screenshot / screen recording evidence) ---------- */
    (function () {
        var c = make("11 Document Highlight", 6);
        var zoom = KIT.nul(c, "ZOOM", [cx, Y(0)]);
        var doc = KIT.rect(c, "SCREENSHOT: replace (Alt-drag a screenshot or screen recording)", 900, 760, [cx, Y(0)], { fill: "Text", round: 12 });
        var lines = [];
        for (var i = 0; i < 6; i++) lines.push(KIT.rect(c, "placeholder line " + (i + 1), 700 - (i % 3) * 120, 22, [X(-350), Y(-260 + i * 95)], { left: true, fill: "Muted", round: 11 }));
        var hl = KIT.rect(c, "Highlighter", 720, 70, [X(-360), Y(-70)], { left: true, fill: "Highlight", round: 6 });
        hl.blendingMode = BlendingMode.MULTIPLY;
        P(hl).property("ADBE Opacity").setValue(70);
        K(P(hl).property("ADBE Scale"), [1.0, 1.6], [[0, 100, 100], [100, 100, 100]]);
        KIT.parentAll([doc, hl].concat(lines), zoom);
        K(P(zoom).property("ADBE Scale"), [0.6, 2.4], [[100, 100, 100], [128, 128, 100]]);
        K(P(zoom).property("ADBE Position"), [0.6, 2.4], [[cx, Y(0)], [cx, Y(90)]]);
        KIT.pop(doc, 0.05, 80);
        var src = KIT.txt(c, "Source", "Source: eci.gov.in", { fontRole: "BODY", size: 28, role: "Muted", pos: [cx, Y(460)] });
        KIT.fadeIn(src, 0.8);
        KIT.addOuts(c);
    })();

    /* ---------- 12 TIMELINE ---------- */
    (function () {
        var c = make("12 Timeline", 7);
        var line = KIT.rect(c, "Line", 880, 8, [X(-440), Y(0)], { left: true, fill: "Muted" });
        var prog = KIT.rect(c, "Progress", 880, 8, [X(-440), Y(0)], { left: true, fill: "Accent" });
        K(P(prog).property("ADBE Scale"), [0.4, 3.4], [[0, 100, 100], [100, 100, 100]], true);
        var years = ["1947", "1950", "1977", "2014"], notes = ["EVENT ONE", "EVENT TWO", "EVENT THREE", "EVENT FOUR"];
        for (var i = 0; i < 4; i++) {
            var x = X(-440 + i * 293), t = 0.4 + i;
            var dot = KIT.ellipse(c, "Marker " + (i + 1), 40, [x, Y(0)], { fill: "Accent" });
            var yr = KIT.txt(c, "Year " + (i + 1), years[i], { size: 90, pos: [x, Y(-50)] });
            var nt = KIT.txt(c, "Note " + (i + 1), notes[i], { fontRole: "BODY", size: 26, role: "Muted", pos: [x, Y(70)] });
            KIT.pop(dot, t); KIT.rise(yr, t + 0.05, 40); KIT.fadeIn(nt, t + 0.2);
        }
        KIT.addOuts(c);
    })();

    /* ---------- 13 LOCATION PIN ---------- */
    (function () {
        var c = make("13 Location Pin");
        var map = KIT.rect(c, "MAP: replace (Alt-drag a map image)", 900, 760, [cx, Y(0)], { fill: "Surface", round: 24 });
        KIT.fadeIn(map, 0, 0.4);
        var pin = KIT.nul(c, "PIN", [X(40), Y(-20)]);
        var head = KIT.ellipse(c, "Pin head", 80, [X(40), Y(-60)], { fill: "Negative" });
        var stem = KIT.rect(c, "Pin stem", 12, 60, [X(40), Y(-10)], { fill: "Negative", round: 6 });
        var hole = KIT.ellipse(c, "Pin hole", 28, [X(40), Y(-60)], { fill: "BG" });
        KIT.parentAll([head, stem, hole], pin);
        K(P(pin).property("ADBE Position"), [0.3, 0.7, 0.8, 0.9], [[X(40), Y(-700)], [X(40), Y(-20)], [X(40), Y(-45)], [X(40), Y(-20)]]);
        var pulse = KIT.ring(c, "Pulse", 30, 6, "Negative", [X(40), Y(30)], false);
        KIT.setExpr(P(pulse).property("ADBE Scale"), 'var t=(time-0.9)%1.2;t<0?[0,0]:[100+t*400,100+t*400]');
        KIT.setExpr(P(pulse).property("ADBE Opacity"), 'var t=(time-0.9)%1.2;time<0.9?0:100*(1-t/1.2)');
        var lab = KIT.tag(c, "PLACE", "PLACE NAME", [X(40), Y(-160)], { size: 60, textRole: "Text", boxRole: "Surface" });
        KIT.pop(lab, 0.9);
        KIT.addOuts(c);
    })();

    /* ---------- 14 3D WORD ---------- */
    (function () {
        var c = make("14 3D Word", 3, true);
        var w = KIT.word3D(c, "WORD", "ZERO", 420, "Negative", [cx, Y(140)], 12);
        K(P(w).property("ADBE Rotate Y"), [0, 0.5], [300, -12]);
        KIT.zIn(w, 0, 0.5, 1500);
        KIT.setExpr(P(w).property("ADBE Rotate X"), '6+Math.sin(time*2)*3');
        var lab = KIT.txt(c, "Label", "SUBLINE", { fontRole: "BODY", size: 44, role: "Text", tracking: 60, pos: [cx, Y(320)] });
        KIT.fadeIn(lab, 0.4);
        KIT.addOuts(c);
    })();

    /* ---------- 15 END CARD QUESTION ---------- */
    (function () {
        var c = make("15 End Card Question", 5);
        var q = KIT.txt(c, "Question", "SHOULD INDIA\rSWITCH?", { size: 170, leading: 165, pos: [cx, Y(-40)] });
        KIT.pop(q, 0.1);
        var mark = KIT.txt(c, "Big ?", "?", { size: 600, role: "Accent", pos: [X(vertical ? 300 : 650), Y(180)] });
        P(mark).property("ADBE Opacity").setValue(25);
        KIT.setExpr(P(mark).property("ADBE Rotate Z"), 'Math.sin(time*2)*8');
        var cta = KIT.tag(c, "CTA", "TELL ME IN THE COMMENTS", [cx, Y(260)], { size: 54, fontRole: "BODY", textRole: "BG", boxRole: "Accent" });
        KIT.pop(cta, 0.6);
        KIT.addOuts(c);
    })();

    /* ---------- 16 BROWSER WINDOW (research footage) ---------- */
    (function () {
        var c = make("16 Browser Window", 6);
        var cw = vertical ? 960 : 1500, ch = vertical ? 1000 : 820;
        KIT.browserWindow(c, "PAGE", null, { url: "source-site.org/page-you-are-citing", x: (W - cw) / 2, y: vertical ? 700 : 110, cw: cw, ch: ch, t0: 0.1 });
        KIT.addOuts(c);
    })();

    /* ---------- 17 HAND-DRAWN CIRCLE (annotation over footage) ---------- */
    (function () {
        var c = make("17 Hand Circle", 4);
        KIT.handCircle(c, "Hand circle", cx, cy, 420, 70, 0.4, "Negative", 2);
        var note = KIT.txt(c, "Note", "LOOK AT THIS", { fontName: "SegoePrint-Bold", size: 60, role: "Negative", pos: [X(180), Y(-120)], noStyle: true });
        P(note).property("ADBE Rotate Z").setValue(-6);
        KIT.fadeIn(note, 0.8);
        KIT.addOuts(c);
    })();

    app.endUndoGroup();

    var f = app.project.file;
    if (!f) {
        f = File.saveDialog("Save the template library as...", "After Effects:*.aep");
        if (f) app.project.save(f);
    } else app.project.save();
    alert("story-studio: 17 templates built in folder \"Templates " + tag + "\".\nEdit colours/fonts in \"" + KIT.STYLE_NAME + "\".");
})();
