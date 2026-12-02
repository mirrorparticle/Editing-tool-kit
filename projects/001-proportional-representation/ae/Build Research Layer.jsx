/*  001 Proportional Representation  -  RESEARCH LAYER (documentary style)
    Open "G:\Claude Projects\Proportional representation.aep" first, then
    File > Scripts > Run Script File... > this file (it must sit in the "PR Assets" folder,
    next to the "Research" folder with the captures and the "lib" folder with kit.jsxinc).

    Adds 4 transparent comps "R1..R6 Research - ..." (1080x1920): a browser window with the URL typing in,
    the REAL page/PDF capture playing inside (cursor + highlighter), and a hand-drawn circle that
    draws itself when the highlight lands. Put them on a track ABOVE the graphics in Premiere.
*/
#include "lib/kit.jsxinc"

(function () {
    var DIR = File($.fileName).parent;
    var RES = DIR.fsName + "/Research/";
    var W = 1080, H = 1920;
    if (!app.project || app.project.numItems === 0) { alert("Open Proportional representation.aep first."); return; }
    app.beginUndoGroup("Research layer");
    KIT.setupStyle(W, H);
    var fRes = KIT.folder("Research (documentary)");
    var fFoot = KIT.folder("Research captures");

    // file, url text, comp duration, source in-offset, content zoom, highlights [x,y,w,h,atInClip]
    var clips = [
        ["R1 Research - BSP 2014 row", "R1_bsp_2014_row.mp4", "en.wikipedia.org/wiki/Bahujan_Samaj_Party", 2.85, 0.87, 1.0,
            [[15, 420, 931, 101, 3.17]]],
        ["R2 Research - 2014 result 31pct 282", "R2_2014_31pct_282.mp4", "en.wikipedia.org/wiki/2014_Indian_general_election", 4.8, 0.33, 1.55,
            [[281, 420, 55, 32, 2.43], [285, 299, 47, 32, 4.13]]],
        ["R3 Research - ADR report 331 MPs", "R3_adr_331.mp4", "adrindia.org  \u203A  Lok Sabha 2014 Vote Share & Representativeness Report (PDF)", 3.95, 0.67, 1.0,
            [[195, 420, 570, 34, 2.87]]],
        ["R6 Research - Ambedkar 25 Nov 1949", "R6_ambedkar_25nov1949.mp4", "constitutionofindia.net/debates/25-nov-1949", 2.5, 0.73, 1.0,
            [[152, 420, 432, 33, 2.53]]]
    ];
    var made = 0, missing = [];
    for (var i = 0; i < clips.length; i++) {
        var C = clips[i];
        var f = new File(RES + C[1]);
        if (!f.exists) { missing.push(C[1]); continue; }
        var item = app.project.importFile(new ImportOptions(f));
        item.parentFolder = fFoot;
        var comp = app.project.items.addComp(C[0], W, H, 1, C[3], 30);
        comp.parentFolder = fRes;
        comp.comment = "Transparent: sits over the graphics. Source: " + C[2];
        var bw = KIT.browserWindow(comp, "PAGE", item, { url: C[2], x: 60, y: 700, cw: 960, ch: 1000, inOffset: C[4], scale: C[5], t0: 0, rot: i % 2 ? 1.2 : -1.2 });
        for (var k = 0; k < C[6].length; k++) {
            var h = C[6][k], s = bw.scale;
            var at = h[4] - C[4];
            var cx = bw.origin[0] + s * (h[0] + h[2] / 2), cy = bw.origin[1] + s * (h[1] + h[3] / 2);
            var circ = KIT.handCircle(comp, "Hand circle " + (k + 1), cx, cy, s * h[2], s * h[3], at, "Negative", i * 3 + k + 1);
            KIT.parentAtRest(comp, circ, bw.win, 1.0);
        }
        KIT.addOuts(comp);
        made++;
    }
    app.endUndoGroup();
    app.project.save();
    alert("Research layer: " + made + " comps built in folder \"Research (documentary)\"." +
        (missing.length ? "\nMissing files in PR Assets\\Research: " + missing.join(", ") : "") +
        "\nNext: Premiere > File > Adobe Dynamic Link > Import After Effects Composition > pick the R comps.");
})();
