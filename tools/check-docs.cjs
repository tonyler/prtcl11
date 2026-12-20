// Run with Node 22+ after packaging. Uses only synthetic cases and embedded templates.
const fs = require("node:fs");
const assert = require("node:assert/strict");
const path = require("node:path");
global.window = global;
const html = fs.readFileSync(path.join(__dirname, "../index.html"), "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
for (const source of scripts) new Function(source);
const first = scripts.findIndex(s => s.includes("window.ETOIMA ="));
const last = scripts.findIndex(s => s.includes("D.paperRank ="));
assert.ok(first >= 0 && last > first);
for (const source of scripts.slice(first, last + 1)) (0, eval)(source);

async function check() {
  assert.equal(await D.loadReady(), 0);
  let count = 0;
  const tested = new Set();
  for (const r of KATALOGOS.periptoseis) {
    const c = D.newCase("Δοκιμή", r.adikima);
    for (let i = 0; i < 2 ** r.erotiseis.length; i++) {
      c.apantiseis = Object.fromEntries(r.erotiseis.map(([k], j) => [k, !!(i & (1 << j))]));
      D.applyRules(c);
      const docs = D.ordered(c);
      assert.match(docs.at(-1).docId, /\/diavivastiko_/);
      if (c.apantiseis.syllipsi) {
        assert.match(docs[0].docId, /\/syllipsi$/);
        assert.equal(D.paperRank(D.entry(c, docs[1])), 1);
      }
      assert.equal(D.val(c, docs[0], D.byId.get("offence.article")), r.arthro);
      D.check(c);
      count++;
    }
    for (const d of c.docs) {
      const key = D.entry(c, d).protypo;
      if (tested.has(key)) continue;
      const def = D.docDef(c, d);
      const bytes = await D.fillTemplate(await D.docOf(def), def.points.map(() => "Δοκιμή"));
      const part = (await D.unzip(bytes)).find(f => f.name === "word/document.xml");
      const xml = new TextDecoder().decode(part.data);
      assert.doesNotMatch(xml, /[\ue5d0\ue5d1]/);
      if (key === "akinitopoiisi") assert.match(xml, /> 50 <\/w:t>/);
      if (key === "dikaiomata") assert.match(xml, /<w:pageBreakBefore\/>/);
      tested.add(key);
    }
  }
  assert.equal(tested.size, ETOIMA.length);
  const c = D.newCase("Δοκιμή", "Κλοπή");
  c.apantiseis = { syllipsi: true };
  D.applyRules(c);
  const [a, b] = D.ordered(c);
  c.values = { "time.report_date": "2026-12-01", "arrest.date": "2026-12-01", "arrest.time": "10:05" };
  for (const d of [a, b]) d.values = { "time.doc_start_time": "10:00", "time.doc_end_time": "10:20" };
  const warnings = () => D.check(c).filter(x => x.kind === "elegxos").map(x => x.text);
  assert.equal(warnings().filter(x => x.includes("Ίδιες")).length, 2);
  assert.ok(warnings().some(x => x.includes("πριν από τη σύλληψη")));
  b.values["time.doc_date"] = "2026-12-02";
  assert.ok(!warnings().some(x => x.includes("Ίδιες")));
  a.values["time.doc_start_time"] = "10:25";
  assert.ok(warnings().some(x => x.includes("προηγείται")));
  a.values["time.doc_start_time"] = "10:10";
  assert.deepEqual(warnings(), []);
  assert.equal(b.values["time.doc_start_time"], "10:00");
  console.log(count, "answer combinations,", tested.size, "DOCX templates, timing checks passed");
}
check().catch(error => { console.error(error); process.exitCode = 1; });
