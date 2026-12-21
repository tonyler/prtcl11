// Run with Node 22+ after packaging. Uses only synthetic cases and embedded templates.
const fs = require("node:fs");
const assert = require("node:assert/strict");
const path = require("node:path");
global.window = global;
const html = fs.readFileSync(path.join(__dirname, "../index.html"), "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const { createHash } = require("node:crypto");
const allowed = new Set(html.match(/<meta http-equiv="Content-Security-Policy" content="[^"]*?script-src ([^;]+);/)[1].split(/\s+/));
for (const [index, source] of scripts.entries()) {
  const hash = createHash("sha256").update(source.replace(/\r\n?/g, "\n")).digest("base64");
  assert.ok(allowed.has(`'sha256-${hash}'`), `CSP blocks script ${index + 1}. Run tools/paketo.py to refresh script hashes.`);
  new Function(source);
}
const first = scripts.findIndex(s => s.includes("window.ETOIMA ="));
const last = scripts.findIndex(s => s.includes("D.paperRank ="));
assert.ok(first >= 0 && last > first);
for (const source of scripts.slice(first, last + 1)) (0, eval)(source);

// Preview sizing must preserve Word geometry through rotation and desktop resize.
{
  const sheet = { style: {}, offsetHeight: 1123, querySelectorAll() {
    assert.equal(this.style.transform, "none");
    return [];
  } };
  global.getComputedStyle = () => ({ width: "793.7px" });
  let compact;
  const frame = { firstElementChild: sheet, style: {}, classList: { toggle(_, on) { compact = on; } } };
  for (const width of [320, 375, 430, 768, 900, 360]) {
    frame.clientWidth = width;
    D.fitPaper(frame);
    const scale = Math.min(1, width / 794);
    assert.equal(compact, width < 794);
    assert.equal(sheet.style.transform, compact ? "scale(" + scale + ")" : "none");
    assert.equal(frame.style.height, compact ? Math.ceil(1123 * scale) + "px" : "");
  }
  delete global.getComputedStyle;
}

// Expected native tables, rows and cells. Drawing fallbacks must not duplicate a table.
const tableShape = {
  deltio: [1, 2, 4], listeia_enorki: [1, 2, 4], apati_parochos: [2, 10, 15],
  reyma_astynomikos: [1, 2, 6], listeia_astynomikos: [1, 1, 3], apati_minysi: [1, 2, 6],
  enorki: [1, 2, 4], diavivastiko_syllipsi: [1, 1, 2], enimerosi: [2, 2, 4],
  apati_astynomikos: [1, 2, 6], astynomikos: [1, 2, 6],
};
const layoutTable = /<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="\d+"\/><w:jc w:val="center"\/><w:tblBorders><w:top w:val="nil"\/>[\s\S]*?<\/w:tbl>/g;
function nativeTables(xml) {
  for (const t of xml.match(layoutTable) || []) {
    assert.match(t, /<w:tblLayout w:type="fixed"\/>/);
    assert.doesNotMatch(t, /<w:(tab|noWrap|tcFitText)\b/);
    const grid = [...t.matchAll(/<w:gridCol w:w="(\d+)"/g)].map(m=>m[1]);
    for (const row of t.match(/<w:tr>.*?<\/w:tr>/gs))
      assert.deepEqual([...row.matchAll(/<w:tcW w:w="(\d+)"/g)].map(m=>m[1]),grid);
  }
  return xml.replace(layoutTable,"");
}
function checkLayout(key, xml) {
  const shape = ["tbl", "tr", "tc"].map(tag => nativeTables(xml).split("<w:" + tag + ">").length - 1);
  assert.deepEqual(shape, tableShape[key] || [0, 0, 0], key);
  if (["apati_astynomikos", "reyma_astynomikos"].includes(key)) {
    assert.match(xml, /<w:body><w:tbl><w:tblPr><w:tblpPr /);
    assert.doesNotMatch(xml, /<w:txbxContent>/);
  }
  if (key === "dikaiomata") {
    assert.match(xml, /<w:keepNext\/><w:keepLines\/>/);
    assert.doesNotMatch(xml, /<w:pageBreakBefore\/>/);
  }
}

// Δηλώσεις απώλειας και ανεύρεσης: το πρωτότυπο έντυπο, οι ετικέτες του και η ενημέρωση για ό,τι λείπει.
async function checkForms() {
  const forms = D.worksheets.filter(t => !t.palio);
  assert.deepEqual(forms.map(t => t.id), ["dilosi/apoleia", "dilosi/anevresi"]);
  for (const def of forms) {
    const c = D.newCase(def.title, null), d = D.newDoc(def.id);
    c.single = true; c.docs = [d];
    const text = async values => {
      const bytes = await D.fillTemplate(await D.docOf(def), values);
      const xml = new TextDecoder().decode((await D.unzip(bytes)).find(f => f.name === "word/document.xml").data);
      assert.deepEqual(["tbl", "tr", "tc"].map(tag => nativeTables(xml).split("<w:" + tag + ">").length - 1), [3, 18, 45], def.id);
      // κάθε γεμάτο κελί των δύο πινάκων στοιχείων, εκτός από την περιγραφή, είναι κεντραρισμένο χωρίς κενά γύρω
      const cells = nativeTables(xml).match(/<w:tbl>[\s\S]*?<\/w:tbl>/g).slice(1).join("").match(/<w:tc>[\s\S]*?<\/w:tc>/g).filter(x => x.replace(/<[^>]+>/g, "").trim());
      const loose = cells.filter(x => !/<w:vAlign w:val="center"\/>/.test(x) || !(x.match(/<w:p[ >][\s\S]*?<\/w:p>/g).every(p => /<w:jc w:val="center"\/>/.test(p) && !/^\s|\s$/.test(p.replace(/<[^>]+>/g, "")))));
      assert.ok(loose.length <= 1, loose.map(x => x.replace(/<[^>]+>/g, "")).join(" | "));
      return xml.replace(/<[^>]+>/g, "");
    };
    const tags = await text(D.tagValues(def));
    assert.match(tags, /ΥΠΟΔΕΙΓΜΑ 4/);
    assert.match(await text(D.blankValues(def)), /ΤΑΧ\. Δ\/ΝΣΗ/);
    // τα στοιχεία της υπηρεσίας (ypiresies/*.json) φτάνουν σε κάθε νέο έγγραφο
    const station = await text(D.blankValues(def));
    for (const k of ["Διεύθυνση", "Οδός", "Τηλέφωνο", "Διοικητής"]) if (YPIRESIA[k]) assert.ok(station.includes(YPIRESIA[k]), k);
    assert.equal(D.val(c, d, D.byId.get("place.report_in")), YPIRESIA["Στην πόλη"]);
    assert.match(tags, /\[Ονοματεπώνυμο\]/);
    assert.match(tags, /Ν\. 1599\/86/);
    for (const f of D.docFields(def)) if (f.id.startsWith("dilosi.")) assert.ok(f.odigia, f.id);
    const missing = () => D.check(c).filter(x => x.kind === "keno").map(x => x.text);
    assert.ok(["Ονοματεπώνυμο", "Περιγραφή αντικειμένου", "Ώρα δήλωσης", "Αριθμός πρωτοκόλλου"].every(x => missing().includes(x)));
    assert.ok(!missing().includes("Υπηρεσία φύλαξης"));
    c.values = { "time.report_date": "2026-12-21", "officer.rank": "Αρχιφύλακας", "officer.surname": "Δοκιμής", "officer.first_name": "Νίκος",
      "service.phone": "0000", "service.commander": "ΔΟΚΙΜΗΣ Άλλος", "service.commander_rank": "Αστυνόμος" };
    d.values = Object.fromEntries(["patronymo", "mitronymo", "topos_gennisis", "taytotita", "dieythynsi", "tilefono", "topos", "pote", "protokollo"].map(k => ["dilosi." + k, "Δοκιμή"]));
    Object.assign(d.values, { "dilosi.onoma": "ΔΟΚΙΜΗ Μαρία", "dilosi.gennisi": "1980-02-01", "dilosi.ora": "09:05",
      "dilosi.ti": D.byId.get("dilosi.ti").protaseis[def.id][0][1] });
    assert.deepEqual(missing(), []);
    assert.ok(D.check(c).some(x => x.kind === "elegxos" && x.text.includes("[αριθμός]")));
    d.values["dilosi.ti"] = "Δοκιμή αντικειμένου";
    assert.deepEqual(D.gaps(c), []);
    const done = await text(D.points(c, d, def).map(x => x.text));
    assert.match(done, /Η ΔΗΛΟΥΣΑ/);
    assert.match(done, /09:05’/);
    assert.ok(done.includes(YPIRESIA["Πόλη"] + ", 21-12-2026"));
    assert.match(done, new RegExp("ΑΝΕΥΡΕΣΗΣ" + (def.id.endsWith("apoleia") ? "[^Α-Ω]*ΑΠΩΛΕΙΑ" : "[^Α-Ω]*ΑΝΕΥΡΕΣΗ")));
    d.values["dilosi.onoma"] = "ΔΟΚΙΜΗΣ Γεώργιος";
    assert.equal(D.points(c, d, def).filter(x => x.text === "Ο ΔΗΛΩΝ").length, 1);
  }
}

async function check() {
  (0, eval)(scripts.find(s => s.includes("S.exportDocs =")));
  const downloads = [];
  const files = ["01 Έκθεση", "02 Διαβιβαστικό"].map(name => ({ name, blob: new Blob([name]) }));
  D.store.download = (blob, name) => downloads.push({ blob, name });
  for (const batch of [files.slice(0, 1), files]) {
    downloads.length = 0;
    const result = await D.store.exportDocs(batch, null);
    assert.equal(result.n, batch.length);
    assert.equal(downloads.length, batch.length);
    batch.forEach((f, i) => {
      assert.equal(downloads[i].name, f.name + ".docx");
      assert.equal(downloads[i].blob, f.blob);
    });
  }
  assert.equal(D.store.downloadZip, undefined);
  assert.equal(await D.loadReady(), 0);
  D.installAdditional(JSON.parse(html.match(/<script id="additional-forms" type="application\/json">(.*?)<\/script>/)[1]));
  for (const id of ["extra/inspection","extra/written"]) {
    const c=D.newCase("Δοκιμή","Κλοπή");
    c.apantiseis={syllipsi:true,gnostos:true};
    D.applyRules(c);
    c.values={"service.name":"Α.Τ. Δοκιμής","time.report_date":"2026-03-05","arrest.time":"09:20",
      "officer.surname":"Δοκιμής","officer.first_name":"Νίκος","officer.rank":"Αστυνόμος"};
    const d=D.addDoc(c,id);
    d.cheiro=true;
    const def=D.docDef(c,d), get=()=>D.points(c,d,def).map(x=>x.text);
    assert.ok(get().some(x=>x.includes("Δοκιμής")));
    assert.ok(get().includes("Μαρτίου"));
    assert.ok(!get().includes("09:20"));
    c.values["officer.surname"]="Αλλαγή";
    assert.ok(get().some(x=>x.includes("ΑΛΛΑΓ")));
    if (id==="extra/written") {
      const person=D.newPerson();
      person.values["suspect.surname"]="Επώνυμο";
      c.roles.suspect.push(person);
      assert.ok(get().includes("Επώνυμο"));
    }
    const before=D.val(c,null,D.byId.get("case.attachments"));
    assert.ok(before.includes(def.entry.syn[0]));
    const copy=D.parseCase(JSON.stringify(c));
    assert.equal(D.docDef(copy,copy.docs.find(x=>x.uid===d.uid)).id,id);
    const bytes=await D.fillTemplate(await D.docOf(def),get());
    const xml=new TextDecoder().decode((await D.unzip(bytes)).find(x=>x.name==="word/document.xml").data);
    assert.ok(xml.includes("ΑΛΛΑΓ"));
    assert.doesNotMatch(xml,/[\ue5d0\ue5d1]/);
    d.on=false;
    assert.ok(!D.val(c,null,D.byId.get("case.attachments")).includes(def.entry.syn[0]));
  }

  {
    const c=D.newCase("Δοκιμή","Οδήγηση υπό την επήρεια αλκοόλ");
    const d=c.docs.find(d=>D.docKind(c,d)==="akinitopoiisi");
    c.vehicles=[{uid:"v1",plate:"TEST-1",owner:"Δοκιμή"}];
    const def=D.docDef(c,d), get=()=>D.point(c,d,def,def.points.find(p=>p.free==="k3")).text;
    assert.ok(get().includes("TEST-1"));
    c.vehicles[0].plate="TEST-2";
    assert.ok(get().includes("TEST-2"));
    d.free.k3="Χειροκίνητη περιγραφή";
    assert.equal(get(),d.free.k3);
  }
  const shapes={service:[1,2,4],traffic:[2,7,29],theft:[10,17,47],recovery:[0,0,0],blood:[2,2,4]};
  for (const [kind,shape] of Object.entries(shapes)) {
    const c=D.newCase("Δοκιμή","Κλοπή");
    c.apantiseis={gnostos:true,syllipsi:true};
    D.applyRules(c);
    c.values={"time.report_date":"2026-03-05","time.incident_date_from":"2026-03-03",
      "time.incident_time_from":"20:45","service.name":"Α.Τ. Δοκιμής","numbers.protocol":"TEST99"};
    c.vehicles=[{uid:"A",plate:"ABC123",color:"μπλε",vin:"VIN123",owner:"Δοκιμή"}];
    const d=D.addDoc(c,"extra/"+kind);
    d.cheiro=true;
    const def=D.docDef(c,d);
    assert.ok(def,kind);
    if (def.personRole) {
      const person=D.newPerson();
      person.values["complainant.surname"]="ΔΟΚΙΜΗ";
      c.roles.complainant.push(person);
      d.personRole="complainant";
      d.who.complainant=[person.uid];
    }
    const values=()=>D.points(c,d,D.docDef(c,d)).map(x=>x.text);
    if (def.personRole) assert.ok(values().includes("ΔΟΚΙΜΗ"));
    if (def.vehicles) {
      assert.ok(values().includes("ABC123"));
      c.vehicles[0].plate="CHANGED";
      assert.ok(values().includes("CHANGED"));
      c.vehicles.unshift({uid:"B",plate:"NEW"});
      assert.ok(!values().includes("NEW"));
      if(kind==="traffic") {
        d.vehicleIds=["B","A"];
        assert.ok(values().indexOf("NEW")<values().indexOf("CHANGED"));
      }
      assert.ok(!D.linkIssues(c).some(x=>x.doc===d.uid));
    }
    const bytes=await D.fillTemplate(await D.docOf(def),values());
    const parts=await D.unzip(bytes);
    assert.ok(!parts.some(p=>p.name.includes("embeddings/")));
    const xml=new TextDecoder().decode(parts.find(p=>p.name==="word/document.xml").data);
    assert.deepEqual(["tbl","tr","tc"].map(tag=>nativeTables(xml).split("<w:"+tag+">").length-1),shape);
    assert.doesNotMatch(xml,/[\ue5d0\ue5d1]|Καρδίτσας|43500\/5691|<w:object/);
    if (def.vehicles) assert.match(xml,/CHANGED/);
    if (kind==="blood") assert.match(xml,/TEST99/);
    const copy=D.parseCase(JSON.stringify(c));
    const saved=copy.docs.find(x=>x.uid===d.uid);
    assert.deepEqual(D.points(copy,saved,D.docDef(copy,saved)).map(x=>x.text),values());
    const list=()=>D.val(c,null,D.byId.get("case.attachments"));
    assert.ok(list().includes(def.entry.syn[0]));
    if (def.vehicles) {
      c.vehicles=c.vehicles.filter(v=>v.uid!=="A");
      assert.ok(D.linkIssues(c).some(x=>x.doc===d.uid && x.kind==="stop"));
    }
    d.on=false;
    assert.ok(!list().includes(def.entry.syn[0]));
  }
  for (const category of ["Κλοπή", "Διακίνηση ναρκωτικών"]) {
    const file = D.newCase("Δοκιμή", category);
    file.apantiseis = { syllipsi:true, gnostos:true, katasxesi:true, apodosi:true };
    D.applyRules(file);
    const source = D.seizures(file)[0];
    const target = D.ordered(file).find(d => D.needsSeizure(file,d));
    file.values["time.report_date"] = "2026-12-10";
    source.values["time.doc_date"] = "2026-12-11";
    assert.equal(D.points(file,target,D.docDef(file,target))[2].text, "11-12-2026");
    const blockedSigner = () => D.check(file).filter(x=>x.key==="c|arrest.who" && x.kind==="stop");
    assert.ok(blockedSigner().some(x=>x.doc===source.uid));
    assert.ok(blockedSigner().some(x=>x.doc===target.uid));
    assert.ok(blockedSigner().some(x=>file.docs.find(d=>d.uid===x.doc).docId.includes("/diavivastiko")));
    file.values["arrest.who"] = "Δοκιμή";
    assert.equal(blockedSigner().length,0);
    source.cheiro = true;
    source.free.k1 = "Δοκιμή";
    const old = JSON.parse(JSON.stringify(file));
    old.apantiseis.syllipsi = false;
    const reopened = D.parseCase(JSON.stringify(old));
    assert.ok(!D.ordered(reopened).some(d=>D.requiresArrest(d.docId)));
    assert.equal(D.addDoc(reopened,source.docId),null);
    assert.doesNotMatch(D.val(reopened,null,D.byId.get("case.attachments")),/Παράδοσης και Κατάσχεσης/);
    reopened.apantiseis.syllipsi = true;
    D.applyRules(reopened);
    assert.equal(D.seizures(reopened)[0].free.k1,"Δοκιμή");
    source.on = false;
    D.addDoc(file,source.docId);
    assert.equal(D.sourceDate(file,target), "");
    const blocked = D.check(file).filter(x=>x.kind==="stop" && x.key==="source|"+target.uid);
    assert.ok(blocked.some(x=>x.doc===target.uid));
    assert.ok(blocked.some(x=>x.doc!==target.uid));
    target.seizure = "external";
    target.externalDate = "2026-12-09";
    const copy = D.parseCase(JSON.stringify(file));
    assert.equal(D.sourceDate(copy,copy.docs.find(d=>d.uid===target.uid)),target.externalDate);
  }
  {
    const file = D.newCase("Δοκιμή","Απάτη");
    D.applyRules(file);
    const oral = D.oralDocs(file)[0];
    oral.free.k1 = "Δοκιμή";
    const role = D.docRoles(D.docDef(file,oral))[0];
    const person = D.newPerson();
    file.roles[role].push(person);
    file.interpreters = [{doc:oral.uid,person:person.uid,appointment:true,oath:false}];
    assert.equal(D.recordLines(file).length,1);
    file.roles[role].pop();
    assert.equal(D.recordLines(file).length,0);
    D.setEcho(file,D.writtenChoices(file)[0],true);
    assert.ok(D.filingConflict(file));
    D.setFiling(file,"written");
    assert.ok(!oral.on && D.hasWritten(file));
    D.setFiling(file,"both");
    assert.ok(oral.on && !D.filingConflict(file));
    D.setFiling(file,"oral");
    assert.equal(oral.free.k1,"Δοκιμή");
    assert.ok(!D.hasWritten(file));
  }
  for (const def of [...new Map(D.templates.map(t=>[t.id.split("/").at(-1),t])).values(),...D.worksheets]) {
    const values = D.blankValues(def);
    assert.ok(values.every((x,i)=>/^[. ]*$/.test(x) || (def.id.startsWith("dilosi/") && x===D.formFixed(def.points[i]))));
    const bytes = await D.fillTemplate(await D.docOf(def),values);
    const part = (await D.unzip(bytes)).find(x=>x.name==="word/document.xml");
    assert.doesNotMatch(new TextDecoder().decode(part.data),/[\ue5d0\ue5d1]/);
  }
  // Check real exports with long unbroken words and multi-line prose.
  const editable = [...new Map(D.templates.map(t=>[t.id.split("/").at(-1),t])).values(),
    ...D.worksheets.filter(t=>!t.palio), ...D.additional.values()];
  for (const def of editable) {
    const key = def.id.split("/").at(-1);
    const values = def.points.map((_,i)=>"Μ".repeat(145)+"\n"+"Δοκιμή ".repeat(35)+"END_"+i+"_");
    const bytes = await D.fillTemplate(await D.docOf(def),values);
    const xml = new TextDecoder().decode((await D.unzip(bytes)).find(x=>x.name==="word/document.xml").data);
    nativeTables(xml);
    assert.equal(xml.split("<w:tbl>").length,xml.split('<w:tblLayout w:type="fixed"/>').length,key);
    assert.doesNotMatch(xml, /w:hRule="exact"|<w:(noWrap|tcFitText)\b/,key);
    const expected = {apologia:2, iatriki:2, endo_choris_orko:2, apoleia:3,
      anevresi:3, traffic:3, diavivastiko_syllipsi:0, enimerosi:0, vas:0, inspection:0, theft:0};
    assert.equal((xml.match(layoutTable)||[]).length,expected[key] ?? 1,key);
    for (const i of values.keys()) assert.ok(xml.includes("END_"+i+"_"),key+" "+i);
  }
  const store = D.store;
  const previous = { name: "original" }, entries = [{ id: "original" }];
  store.root = previous;
  store.list = entries;
  const templates = D.templates;
  await assert.rejects(store.scan({ getFileHandle: async () => { throw new Error("unreadable"); } }), /unreadable/);
  assert.equal(store.root, previous);
  assert.equal(store.list, entries);
  assert.equal(D.templates, templates);
  store.root = null;
  store.list = [];
  let count = 0;
  const tested = new Set();
  for (const r of KATALOGOS.periptoseis) {
    const c = D.newCase("Δοκιμή", r.adikima);
    for (let i = 0; i < 2 ** r.erotiseis.length; i++) {
      c.apantiseis = Object.fromEntries(r.erotiseis.map(([k], j) => [k, !!(i & (1 << j))]));
      D.applyRules(c);
      const docs = D.ordered(c);
      if (!c.apantiseis.syllipsi) {
        assert.ok(!docs.some(d=>D.requiresArrest(d.docId)));
        assert.ok(!D.questions(r,c.apantiseis).some(([k])=>["katasxesi","apodosi"].includes(k)));
      }
      assert.equal(docs.some(d => D.entry(c, d).protypo === "dikaiomata"), !!D.answers(c).gnostos);
      const extras = D.attachmentChoices(c);
      assert.equal(new Set(extras.map(x => x.titlos)).size, extras.length);
      const list = () => D.val(c, docs.at(-1), D.byId.get("case.attachments"));
      for (const x of extras) {
        assert.equal(x.syn.length, 1);
        assert.ok(!D.echo(c, x));
        if (x.group) {
          c.echo = [x.group.titlos];
          for (const line of x.group.syn) assert.ok(list().includes(line));
          D.setEcho(c, x, false);
          for (const line of x.group.syn) assert.equal(list().includes(line), line !== x.syn[0]);
          c.echo = [];
        }
        D.setEcho(c, x, true);
        assert.ok(list().includes(x.syn[0]));
        D.setEcho(c, x, false);
        assert.ok(!list().includes(x.syn[0]));
      }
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
      checkLayout(key, xml);
      tested.add(key);
    }
  }
  assert.equal(tested.size, ETOIMA.length - DILOSEIS.length);
  await checkForms();
  for (const known of [false, true]) for (const manual of [false, true]) {
    const test = D.newCase("Δοκιμή", "Κλοπή");
    test.apantiseis = { syllipsi: known };
    D.applyRules(test);
    const cover = D.ordered(test).find(d => d.docId.includes("/diavivastiko_"));
    cover.on = false;
    cover.cheiro = true;
    test.apantiseis.syllipsi = !known;
    D.applyRules(test);
    D.restoreRemoved(test, cover, test.docs.indexOf(cover), manual);
    const active = D.ordered(test).filter(d => d.docId.includes("/diavivastiko_"));
    assert.equal(active.length, 1);
    assert.ok(D.needed(test, D.entry(test, active[0])));
  }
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
  console.log(count, "answer combinations,", tested.size, "case templates,", D.additional.size, "additional forms, timing checks passed");
}
check().catch(error => { console.error(error); process.exitCode = 1; });
