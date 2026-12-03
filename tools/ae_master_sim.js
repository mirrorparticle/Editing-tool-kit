/* ae_master_sim.js - run a generated master builder in a STATEFUL fake After Effects + fake disk.
   node tools/ae_master_sim.js <kit_root_dir>      (the folder that holds "Part 1a/", "Part 1b/", "Build Full Video.jsx")
   Scenarios: A) fresh: nothing built yet   B) run again (must add nothing)   C) owner already has "Part 1a/Part 1a.aep"
   (edited) + a new Part 1b: 1a is imported, not rebuilt; 1b appended after it.  Prints the FULL VIDEO layout. */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.argv[2]);
const ENGINE = fs.readFileSync(path.join(ROOT, 'Build Full Video.jsx'), 'utf8');

function world(extraFiles) {
  const saved = {};                       // fake disk: saved .aep projects (by path) -> items snapshot
  const extra = new Set(extraFiles || []);
  let ids = 0, log = [];
  class Item { constructor(name) { this.name = name; this.id = ++ids; this.parentFolder = null; } }
  class FolderItem extends Item {}
  class FootageItem extends Item { constructor(f) { super(path.basename(f)); this.duration = 5; } }
  class CompItem extends Item {
    constructor(n, w, h, pa, d, fps) { super(n); this.duration = d; this.frameRate = fps; this._layers = []; this.comment = '';
      const comp = this;
      this.layers = { add(src) { const L = { source: src, name: src.name, startTime: 0, get inPoint() { return this.startTime; },
                                   get outPoint() { return this.startTime + (src.duration || 0); }, moveToEnd() {} };
                                 comp._layers.unshift(L); return L; } };
      this.markers = []; this.markerProperty = { setValueAtTime: (t, mv) => this.markers.push([t, mv.comment]) }; }
    get numLayers() { return this._layers.length; } layer(i) { return this._layers[i - 1]; } openInViewer() {} }
  function Project(file, items) { this.file = file; this._items = items || [];
    const pr = this;
    this.items = { addFolder(n) { const f = new FolderItem(n); pr._items.push(f); return f; },
                   addComp(n, w, h, pa, d, fps) { const c = new CompItem(n, w, h, pa, d, fps); pr._items.push(c); return c; } };
  }
  Project.prototype = {
    get numItems() { return this._items.length; }, item(i) { return this._items[i - 1]; },
    importFile(io) { const f = io.file;
      if (f.fsName.endsWith('.aep')) { const fo = new FolderItem(path.basename(f.fsName)); this._items.push(fo);
        for (const it of saved[f.fsName]) this._items.push(it); log.push('import aep ' + path.basename(f.fsName)); return fo; }
      const ft = new FootageItem(f.fsName); this._items.push(ft); return ft; },
    save(f) { saved[f.fsName] = this._items.slice(); this.file = f; log.push('save ' + path.basename(f.fsName)); } };
  function File(p) { if (!(this instanceof File)) return new File(p); this.fsName = path.resolve(String(p)); }   // AE: File() works without new
  Object.defineProperties(File.prototype, {
    exists: { get() { return fs.existsSync(this.fsName) || this.fsName in saved || extra.has(this.fsName); } },
    parent: { get() { return new Folder(path.dirname(this.fsName)); } } });
  class Folder { constructor(p) { this.fsName = path.resolve(String(p)); }
    get parent() { return new Folder(path.dirname(this.fsName)); }
    getFiles() { return fs.readdirSync(this.fsName).map(n => { const q = path.join(this.fsName, n);
      return fs.statSync(q).isDirectory() ? new Folder(q) : new File(q); }); } }
  const app = { project: new Project(null), beginUndoGroup() {}, endUndoGroup() {},
    newProject() { app.project = new Project(null); log.push('new project'); },
    open(f) { app.project = new Project(f, saved[f.fsName].slice()); log.push('open ' + path.basename(f.fsName)); } };
  const G = { app, File, Folder, CompItem, FolderItem, ImportOptions: function (f) { this.file = f; },
    MarkerValue: function (c) { this.comment = c; }, alert: m => log.push('ALERT ' + m.replace(/\n+/g, ' | ')),
    $: { fileName: '', evalFile: f => eval(fs.readFileSync(f.fsName, 'utf8')) }, saved, log };
  G.run = (scriptPath) => { G.$.fileName = scriptPath; log = []; G.log = log;
    new Function(...Object.keys(G).filter(k => k !== 'run'), ENGINE)(...Object.keys(G).filter(k => k !== 'run').map(k => G[k])); return log; };
  G.full = () => { const c = app.project._items.find(i => i instanceof CompItem && / FULL VIDEO$/.test(i.name));
    return c ? c._layers.slice().sort((a, b) => a.startTime - b.startTime).map(L => `${L.name}: ${L.startTime.toFixed(2)}-${L.outPoint.toFixed(2)}`).join('  |  ') + `  (comp ${c.duration.toFixed(2)} s)` : 'none'; };
  G.count = n => app.project._items.filter(i => i.name === n).length;
  return G;
}
let ok = true; const check = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) ok = false; };
const parts = fs.readdirSync(ROOT).filter(n => fs.existsSync(path.join(ROOT, n, 'part_manifest.jsx'))).sort();
console.log('parts on disk:', parts.join(', '));

let w = world(); console.log('\nA) fresh run from the newest part folder'); console.log(' ', w.run(path.join(ROOT, parts[parts.length - 1], `Build ${parts[parts.length - 1]}.jsx`)).join('\n  '));
console.log('  FULL:', w.full());
check(parts.every(p => w.count(p + ' MASTER') === 1), 'every part MASTER exists once');
console.log('\nB) run again (Build Full Video.jsx in the main folder)'); console.log(' ', w.run(path.join(ROOT, 'Build Full Video.jsx')).join('\n  '));
console.log('  FULL:', w.full());
check(parts.every(p => w.count(p + ' MASTER') === 1), 'second run duplicates nothing');

if (parts.length > 1) {
  const first = parts[0]; const oldAep = path.join(ROOT, first, first + '.aep');
  w = world([oldAep]);
  // the owner's own edited Part 1a.aep: build it once as a standalone project, then pretend he retimed it
  const P = eval(fs.readFileSync(path.join(ROOT, first, 'part_manifest.jsx'), 'utf8'));
  const proj = w.app.project; const m = proj.items.addComp(first + ' MASTER', 1920, 1080, 1, P.end + 1.5, 30); m.comment = 'OWNER EDIT';
  w.saved[path.resolve(oldAep)] = proj._items.slice(); w.app.newProject();
  console.log(`\nC) owner already has ${first}.aep (edited, now ${(P.end + 1.5).toFixed(2)} s) + new parts`);
  console.log(' ', w.run(path.join(ROOT, parts[parts.length - 1], `Build ${parts[parts.length - 1]}.jsx`)).join('\n  '));
  console.log('  FULL:', w.full());
  const kept = w.app.project._items.find(i => i.name === first + ' MASTER');
  check(kept && kept.comment === 'OWNER EDIT', `${first}: the owner's edited comp is used, not rebuilt`);
  check(w.full().includes(`${parts[1]}: ${(P.end + 1.5).toFixed(2)}`), `${parts[1]} starts where the edited ${first} ends`);
}
console.log(ok ? '\nALL PASS' : '\nSOMETHING FAILED'); process.exit(ok ? 0 : 1);
