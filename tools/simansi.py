"""Σημειώνει στα μετατρεμμένα πρωτότυπα τι αλλάζει και βγάζει τα παλιά στοιχεία. Γράφει ERGASIA/protypa/*.protypo.

Οι παλιές τιμές κάθε πρωτοτύπου είναι στο ERGASIA/simeia.json (έχει προσωπικά στοιχεία, ποτέ στο git). Εδώ είναι μόνο
οι κοινές φράσεις των εντύπων. Το σημάδι και η μορφή του .protypo είναι ίδια με του index.html (D.makeTemplate).

    python3 -I tools/simansi.py
"""
import html
import io
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archeio import ERGASIA  # noqa: E402
from kanones import FRASEIS  # noqa: E402
from nomos import enimerose  # noqa: E402
from stiles import kleidose, signatures, witness_table, columns  # noqa: E402

OMADES = {"suspect": "κατηγορούμενος / δράστης", "complainant": "μηνυτής / παθών", "witness": "μάρτυρας", "officer2": "συντάκτης"}
A, B = "\ue5d0", "\ue5d1"
UP = "[Α-ΩΆΈΉΊΌΎΏΪΫ]"
STORY = re.compile(r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$")
NAME = rf"\w+ {UP}{{3,}} \w+"
# (έκφραση, πεδίο για κάθε ομάδα). Εφαρμόζονται μετά τα ειδικά σημεία του εγγράφου, μόνο σε κείμενο που περισσεύει.
KOINA = [
    (r"σήμερα την (\d+) του μήνα (\w+), του έτους (\d{4}), ημέρα(?: της εβδομάδ[αο]ς)? (\w+) και ώρα (\d\d:\d\d)",
     ["time.doc_date|d", "time.doc_date|MMMM", "time.doc_date|yyyy", "time.doc_date|WWWW", "time.doc_start_time|HH:MM"]),
    (r"(Στο \w+), σήμερα την", ["place.report_in"]),
    (r"άρχισε να συντάσσεται την (\d\d:\d\d).{0,40}?(?:περατώθηκε|περαιώθηκε) την (\d\d:\d\d)", ["time.doc_start_time|HH:MM", "time.doc_end_time|HH:MM"]),
    (rf"ενώπιον εμού (του {NAME})", ["officer.gen"]),
    (rf"(?:παρουσία|παρισταμένου) και (του κάτωθι προσυπογεγραμμένου) ({NAME})", ["fylo:officer2:του κάτωθι προσυπογεγραμμένου|της κάτωθι προσυπογεγραμμένης", "officer2.gen"]),
    (rf"(παρισταμένου και του|παρισταμένου και της) ({NAME})", ["fylo:officer2:παρισταμένου και του|παρισταμένης και της", "officer2.gen"]),
    (r"(προσληφθέντος)", ["fylo:officer2:προσληφθέντος|προσληφθείσας"]),
    (rf"[Ππ]ροανάκριση από (\w+ {UP}{{3,}} \w+)", ["officer.ait"]),
    (rf"ΑΡΜΟΔ(?:ΙΟΣ|\.): (\w+\. {UP}{{3,}} \w+\.?)", ["officer.short"]),
    (r"(?:ΑΡΙΘ\. ΠΡΩΤ\.?|Αριθμός Πρωτοκόλλου): (\d+/\d+/\d+)", ["numbers.protocol"]),
    (r"άρθρου (\d{3} Π\.Κ\.) [«(](Κλοπή Ηλεκτρικής Ενέργειας|Κλοπή|Απάτη)", ["offence.article", "offence.name"]),
]


class Meros:
    """Ένα μέρος του docx: οι παράγραφοι με τα κομμάτια κειμένου και τη θέση τους στο XML."""

    def __init__(self, xml):
        self.xml, self.paras = xml, []
        stack, r, box, cell, fb = [], None, 0, 0, 0
        for m in re.finditer(r"<(/?)([\w:]+)((?:\s[^<>]*?)?)(/?)>", xml):
            end, n, at, self_ = m[1], m[2], m[3], m[4]
            if n == "w:p" and not self_:
                if end:
                    stack.pop()
                else:
                    p = dict(s=m.end(), items=[], pts=[], text="", box=box > 0, cell=cell > 0 and not box, fb=fb > 0)
                    stack.append(p)
                    self.paras.append(p)
            elif n in ("w:sectPr", "w:pageBreakBefore") and not end and stack:
                stack[-1]["spasi"] = True                          # αλλαγή γραμμής εδώ θα διπλασίαζε την αλλαγή σελίδας
            elif n == "w:txbxContent":
                box += -1 if end else 1
            elif n == "mc:Fallback":
                fb += -1 if end else 1
            elif n == "w:tc":
                cell += -1 if end else 1
            elif n == "w:r" and not self_:
                r = None if end else dict(s=m.end(), look="")
            elif n == "w:rPr" and not self_ and r is not None:
                if not end:
                    r["o"] = m.end()
                elif "o" in r:
                    r["look"] = re.sub(r'<w:lang\b[^>]*/>|<w:noProof/>|\sw:hint="default"', "", xml[r["o"]:m.start()])
            elif not stack:
                continue
            elif n == "w:t" and not end and not self_:
                e = xml.index("</w:t>", m.end())
                s = html.unescape(xml[m.end():e])
                stack[-1]["items"].append(dict(o=len(stack[-1]["text"]), s=s, a=m.end(), e=e, look=r["look"] if r else ""))
                stack[-1]["text"] += s
            elif r is not None and not end and n in ("w:tab", "w:br", "w:cr", "w:noBreakHyphen", "w:sym", "w:drawing", "w:pict"):
                stack[-1]["items"].append(dict(o=len(stack[-1]["text"]), s=None))
                stack[-1]["text"] += {"w:tab": "\t", "w:br": "\n", "w:cr": "\n"}.get(n, "\ufffc")


def raw_at(s, n):
    """Θέση μέσα στο γραμμένο XML που αντιστοιχεί σε n γράμματα κειμένου."""
    i = 0
    while n > 0:
        m = re.match(r"&[^;]+;", s[i:i + 12])
        i += len(m[0]) if m else 1
        n -= 1
    return i


def locate(xml, p, a, b):
    got = [i for i in p["items"] if (i["s"] is None and a <= i["o"] < b) or (i["s"] and i["o"] < b and i["o"] + len(i["s"]) > a)]
    if not got or any(i["s"] is None for i in got):
        return None, "έχει μέσα στηλοθέτη ή αλλαγή γραμμής"
    return [(i, max(0, a - i["o"]), min(len(i["s"]), b - i["o"])) for i in got], ""


def orati(look):
    """Ό,τι από τη μορφή φαίνεται στο μάτι: έντονα, πλάγια, υπογράμμιση, μέγεθος, χρώμα."""
    return sorted(re.findall(r'<w:(?:b|i|u|sz|color|caps|highlight)(?: [^>]*)?/>', look))


def katharise(parts):
    """Βγάζει ό,τι κρύβεται έξω από το κείμενο: συντάκτη, τίτλους, συνδέσμους, σημάδια ορθογραφίας, ονόματα σελιδοδεικτών."""
    out = {}
    for n, b in parts.items():
        if not n.endswith((".xml", ".rels")):
            out[n] = b
            continue
        x = b.decode("utf-8")
        if STORY.search(n):
            x = re.sub(r"</?w:hyperlink\b[^>]*>", "", x)
            x = re.sub(r"<w:proofErr\b[^>]*/>|<w:bookmark(?:Start|End)\b[^>]*/>|<w:lastRenderedPageBreak/>", "", x)
            x = re.sub(r'\s(?:descr|o:title|alt|w:rsid\w*)="[^"]*"', "", x)
        elif n.endswith(".rels"):
            x = re.sub(r'<Relationship\b[^>]*/hyperlink"[^>]*/>', "", x)
        elif n == "docProps/core.xml":
            x = re.sub(r"(<(dc:creator|cp:lastModifiedBy|dc:title|dc:subject|dc:description|cp:keywords|cp:category|cp:lastPrinted|cp:contentStatus)\b[^>]*>)[^<]*(</)", r"\1\3", x)
            x = re.sub(r"<cp:lastPrinted[^>]*></cp:lastPrinted>", "", x)
            x = re.sub(r"(<dcterms:(?:created|modified)\b[^>]*>)[^<]*(</)", r"\g<1>2026-01-01T00:00:00Z\2", x)
            x = re.sub(r"(<cp:revision>)[^<]*(</)", r"\g<1>1\2", x)
        elif n == "docProps/app.xml":
            x = re.sub(r"<(Company|Manager|Template|HyperlinkBase|TitlesOfParts|HeadingPairs)\b[^>]*>.*?</\1>", "", x, flags=re.S)
        elif n == "word/settings.xml":
            x = re.sub(r"<w:rsids>.*?</w:rsids>|<w:docVars>.*?</w:docVars>|<w:attachedTemplate\b[^>]*/>|<w:mailMerge>.*?</w:mailMerge>", "", x, flags=re.S)
        out[n] = x.encode("utf-8")
    return out


def stoxos(target, free, fields):
    """Από «πεδίο|μορφή», «free:Ετικέτα», «keno», «fylo:ρόλος:αρσ|θηλ» ή «frasi:όνομα» φτιάχνει το σημείο του .protypo."""
    if target.startswith("frasi:"):                                 # φράση από το FRASEIS του kanones.py: κείμενα και σημεία, με συνθήκη
        def kommati(x):
            pt = stoxos(x[1:-1].rstrip("?"), free, fields)
            if pt["field"].split(".")[0] in ("suspect", "complainant"):
                pt["ola"] = True
            return {**pt, "len": 0, **({"proair": True} if x.endswith("?}") else {})}
        return dict(frasi=[dict(an=an, k=[kommati(x) if x[0] == "{" else x for x in re.split(r"(\{[^}]*\})", t) if x]) for an, t in FRASEIS[target[6:]]], how="")
    if target == "keno":
        return dict(keno=True)
    if target.startswith("free:"):
        label = target[5:]
        f = next((x for x in free if x["label"] == label), None)
        if not f:
            f = dict(id="k%d" % (len(free) + 1), label=label)
            free.append(f)
        return dict(free=f["id"], how="")
    if target.startswith("fylo:"):
        _, role, words = target.split(":", 2)
        m, t = words.split("|")
        i = f"{role}.fylo_" + format(abs(hash_(words)), "x")
        if not any(f["id"] == i for f in fields):
            fields.append(dict(id=i, label=f"{m} / {t}", type="text", group=OMADES[role], required=False, reuse=True, fylo=[m, t]))
        return dict(field=i, how="")
    if target.startswith("syn:"):                                   # γραμμή της λίστας συνημμένων: syn:θέση:πρόθεμα[:last]
        _, n, prin, *last = target.split(":")
        return dict(field="case.attachments", how="", thesi=int(n), prin=prin, last=bool(last))
    f, _, how = target.partition("|")
    return dict(field=f, how=how)


def hash_(s):
    h = 5381
    for c in s:
        h = (h * 33 + ord(c)) & 0xFFFFFFFF
    return h


def mia_lista(xml, simeia):
    """Τα συνημμένα είναι ένα σημείο σε κάθε διαβιβαστικό, όσα κι αν είναι. Οι άλλες γραμμές της παλιάς λίστας φεύγουν.

    Αν δίπλα σε γραμμή της λίστας στεκόταν υπογραφή, μένει μόνη της κάτω από τη λίστα.
    """
    out = []
    for old, target, *rest in simeia:
        if not target.startswith("syn:"):
            out.append([old, target, *rest])
            continue
        n, prin = target.split(":")[1:3]
        rx = ".*?".join(re.escape(x) for x in old.split("…"))
        esoxi = next(m[1] for p in Meros(xml).paras for m in [re.match(r"( *)" + rx, p["text"])] if m)
        out.append([esoxi + old, f"syn:1:{esoxi}{prin}:last"] if n == "1" else [old, "keno"])
    return out


def vgale_paragrafous(xml, simeia):
    """Πρόταση της παλιάς υπόθεσης που πιάνει ολόκληρη παράγραφο φεύγει μαζί με την παράγραφο: αλλιώς μένει κενή γραμμή."""
    menoun, n = [], 0
    for old, target, *rest in simeia:
        rx = r"\s*" + ".*?".join(re.escape(x) for x in old.split("…")) + r"\s*"
        hits = [p for p in Meros(xml).paras if target == "keno" and not rest and not (p["cell"] or p["box"] or p["fb"] or p.get("spasi")) and re.fullmatch(rx, p["text"])]
        if len(hits) != 1:
            menoun.append([old, target, *rest])
            continue
        a, b = xml.rindex("<w:p", 0, hits[0]["s"]), xml.index("</w:p>", hits[0]["s"]) + len("</w:p>")
        xml, n = xml[:a] + xml[b:], n + 1
    return xml, menoun, n


def receipt(xml):
    """Κρατά την απόδειξη μαζί με τις υπογραφές, χωρίς αναγκαστική αλλαγή σελίδας."""
    paragraphs = list(re.finditer(r"<w:p\b.*?</w:p>", xml, re.S))
    text = lambda p: re.sub("<[^>]+>", "", p[0]).strip()
    start, = [i for i, p in enumerate(paragraphs) if text(p).startswith("ΑΠΟΔΕΙΞΗ ΧΟΡΗΓΗΣΗΣ")]
    end = next(i for i in range(start, len(paragraphs)) if "<w:sectPr" in paragraphs[i][0])
    # Οι κενές γραμμές του πρωτοτύπου καταναλώνουν χώρο μετά την επικαιροποίηση νόμου.
    first = start
    while first and not text(paragraphs[first - 1]) and not re.search(r"<w:(sectPr|br|drawing|pict)\b", paragraphs[first - 1][0]):
        first -= 1
    block = []
    for i in range(start, end + 1):
        p = paragraphs[i][0].replace('w:before="130"', 'w:before="30"')
        if i < end:
            p = re.sub(r"(<w:pPr>(?:<w:pStyle[^>]*/>)?)", r"\1<w:keepNext/><w:keepLines/>", p, count=1)
        block.append(p)
    return xml[:paragraphs[first].start()] + "".join(block) + xml[paragraphs[end].end():]


# Πόσα γράμματα χωρά κάθε κελί της δήλωσης χωρίς να αλλάξει σελίδα. Η παλιά τιμή ήταν τυχαία μικρή.
CHOROS = {"dilosi.ti": 600, "dilosi.onoma": 45, "dilosi.dieythynsi": 75, "dilosi.taytotita": 60, "dilosi.topos": 75, "dilosi.pote": 45, "dilosi.fylaxi": 90,
          "dilosi.synthikes_apoleia": 90, "dilosi.synthikes_anevresi": 90, "dilosi.topos_gennisis": 30, "dilosi.patronymo": 30, "dilosi.mitronymo": 30}


def keli_fylaxis(xml):
    """Το κελί «ΥΠΗΡΕΣΙΑ ΦΥΛΑΞΗΣ» είναι κενό στο πρωτότυπο. Παίρνει προσωρινό κείμενο, για να μπει εκεί προαιρετικό σημείο."""
    at = xml.index("ΥΠΗΡΕΣΙΑ ΦΥΛΑΞΗΣ ΑΝΕΥΡΕΘΕΝΤΟΣ")
    row = xml.index("<w:tr>", at)
    end = xml.index("</w:rPr></w:r></w:p>", row) + len("</w:rPr>")
    assert not re.search(r"<w:t[ >]", xml[row:end])
    return xml[:end] + "<w:t>ΦΥΛΑΞΗ ΕΔΩ</w:t>" + xml[end:]


def kentrare(xml, points):
    """Δήλωση απώλειας: τα κελιά κεντράρονται πραγματικά, όχι με κενά που ταίριαζαν μόνο στις παλιές τιμές.

    Μένουν όπως είναι ο πρώτος πίνακας (στοιχεία εντύπου) και η περιγραφή, που είναι συνεχές κείμενο.
    """
    keimeno = lambda p: "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))  # noqa: E731

    def paragrafos(m):
        p = m[0]
        ts = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", p))
        new = [t[2] for t in ts]
        for seq, strip in ((range(len(new)), str.lstrip), (range(len(new) - 1, -1, -1), str.rstrip)):
            for i in seq:
                new[i] = strip(new[i])
                if new[i]:
                    break
        for t, s in reversed(list(zip(ts, new))):
            p = p[:t.start(2)] + s + p[t.end(2):]
        ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)[0]
        neo = re.sub(r"<w:(?:ind|jc)\b[^>]*/>", "", ppr)
        at = neo.find("<w:rPr>")
        at = at if at >= 0 else neo.index("</w:pPr>")
        return p.replace(ppr, neo[:at] + '<w:jc w:val="center"/>' + neo[at:], 1)

    def keli(m):
        c = m[0]
        fields = [points[int(n)].get("field") for n in re.findall("\ue5d0(\\d+)\ue5d1", c)]
        if "dilosi.ti" in fields or not keimeno(c).strip():
            return c
        c = re.sub(r"<w:p\b.*?</w:p>", lambda p: paragrafos(p) if keimeno(p[0]).strip() else "", c, flags=re.S)
        return c.replace("</w:tcPr>", '<w:vAlign w:val="center"/></w:tcPr>', 1)

    tables = list(re.finditer(r"<w:tbl>.*?</w:tbl>", xml, re.S))
    assert len(tables) == 3
    for t in reversed(tables[1:]):
        assert "<w:vAlign" not in t[0]
        xml = xml[:t.start()] + re.sub(r"<w:tc>.*?</w:tc>", keli, t[0], flags=re.S) + xml[t.end():]
    return xml


def simeiose(key, spec, koina):
    z = zipfile.ZipFile(os.path.join(ERGASIA, "docx", spec["pigi"] + ".docx"))
    parts = katharise({n: z.read(n) for n in z.namelist()})
    parts["word/document.xml"] = enimerose(key, parts["word/document.xml"].decode("utf-8")).encode("utf-8")      # κείμενα νόμου όπως ισχύουν
    if key == "dilosi_anevresi":
        parts["word/document.xml"] = keli_fylaxis(parts["word/document.xml"].decode("utf-8")).encode("utf-8")
    parts["word/document.xml"], simeia, vgikan = (lambda r: (r[0].encode("utf-8"), r[1], r[2]))(vgale_paragrafous(parts["word/document.xml"].decode("utf-8"), mia_lista(parts["word/document.xml"].decode("utf-8"), spec["simeia"])))
    mera = {n: Meros(b.decode("utf-8")) for n, b in parts.items() if STORY.search(n)}
    flat = [(n, p) for n, m in mera.items() for p in m.paras]
    for _, p in flat:
        p["taken"] = []
    points, free, fields, errors, notes, edits = [], [], [], [], [f"έφυγαν {vgikan} παράγραφοι της παλιάς υπόθεσης"] if vgikan else [], {n: [] for n in mera}

    def add(n, p, a, b, target):
        if any(x < b and a < y for x, y in p["taken"]):
            return False
        twins = [(m, q) for m, q in flat if q is not p and m == n and q["box"] and p["box"] and q["text"] == p["text"]]
        num = len(points)
        for m, q in [(n, p)] + twins:
            xml = mera[m].xml
            got, why = locate(xml, q, a, b)
            if not got:
                errors.append(f"«{p['text'][a:b]}»: {why}")
                return False
            # Η νέα τιμή παίρνει τη μορφή που είχε το μεγαλύτερο μέρος της παλιάς. Τα άλλα κομμάτια της παλιάς αδειάζουν.
            size = {}
            for i, x, y in got:
                size[i["look"]] = size.get(i["look"], 0) + y - x
            best = max(size, key=size.get)
            main = next(k for k, g in enumerate(got) if g[0]["look"] == best)
            if any(orati(i["look"]) != orati(best) and i["s"][x:y].strip() for i, x, y in got) and q is p:
                notes.append("χάνεται μορφή σε: " + ", ".join("«" + i["s"][x:y][:25] + "»" for i, x, y in got if orati(i["look"]) != orati(best) and i["s"][x:y].strip()))
            for k, (i, x, y) in enumerate(got):
                s = xml[i["a"]:i["e"]]
                edits[m].append((i["a"] + raw_at(s, x), i["a"] + raw_at(s, y), A + str(num) + B if k == main else ""))
            q["taken"].append((a, b))
        pt = stoxos(target, free, fields)
        if spec.get("ola") and pt.get("field", "").split(".")[0] in ("suspect", "complainant"):
            pt["ola"] = True                                        # το διαβιβαστικό αναφέρει όλα τα πρόσωπα μαζί
        pt.update(len=max(b - a, CHOROS.get(pt.get("field"), 0)), lines=not p["box"] and "spasi" not in p, tight=p["box"] or p["cell"])
        points.append(pt)
        p["pts"].append((a, b, pt))
        return True

    for old, target, *rest in simeia:
        rx = ".*?".join(re.escape(x) for x in old.split("…"))      # «αρχή…τέλος»: ό,τι είναι ανάμεσα
        hits = [(n, p, m.start(), m.end()) for n, p in flat if not p["fb"] for m in re.finditer(rx, p["text"])
                if not any(x < m.end() and m.start() < y for x, y in p["taken"])]
        want = rest[0] if rest else None
        if want == "ola":
            chosen = hits
        elif want:
            chosen = hits[want - 1:want]
        else:
            chosen = hits if len(hits) == 1 else []
        if not chosen:
            errors.append(f"«{old[:70]}»: βρέθηκε {len(hits)} φορές")
        for n, p, a, b in chosen:
            add(n, p, a, b, target)
    for rx, targets in KOINA + koina:
        for n, p in flat:
            if p["fb"]:
                continue
            for m in re.finditer(rx, p["text"]):
                for g, t in enumerate(targets, 1):
                    add(n, p, m.start(g), m.end(g), t)
    body, styles = mera["word/document.xml"].xml, parts["word/styles.xml"].decode("utf-8")
    num = lambda rx, d: int((re.findall(rx, body) or [d])[0])  # noqa: E731
    page = num(r'<w:pgSz\b[^>]*w:w="(\d+)"', 11906) - num(r'<w:pgMar\b[^>]*w:left="(\d+)"', 1800) - num(r'<w:pgMar\b[^>]*w:right="(\d+)"', 1800)
    base = re.search(r'<w:style\b[^>]*w:default="1"[^>]*>.*?</w:style>', styles, re.S)
    size = re.findall(r'<w:sz w:val="(\d+)"', base[0] if base else "") + re.findall(r'<w:rPrDefault>.*?<w:sz w:val="(\d+)"', styles, re.S) + ["20"]
    for p in mera["word/document.xml"].paras:
        more, why = kleidose(p, body, page, int(size[0]))
        edits["word/document.xml"] += more
        notes += why
    for n, L in edits.items():
        x = mera[n].xml
        for a, b, mark in sorted(L, reverse=True):
            x = x[:a] + mark + x[b:]
        # κομμάτι που αρχίζει ή τελειώνει πια με κενό χρειάζεται xml:space, αλλιώς το Word χάνει το κενό
        x = re.sub(r"<w:t>(\s[^<]*|[^<]*\s)</w:t>", r'<w:t xml:space="preserve">\1</w:t>', x)
        if n == "word/document.xml":
            x = witness_table(key, signatures(key, columns(key, x, points), points))
            if key.startswith("dilosi_"):
                x = kentrare(x, points)
            if key == "dikaiomata":
                x = receipt(x)
            if key == "akinitopoiisi":
                def layout(m):
                    paragraph = m[0]
                    if re.sub("<[^>]+>", "", paragraph).strip().startswith("Ο/Η"):
                        return paragraph.replace('w:val="both"', 'w:val="left"').replace("………………", " ……………… ", 1)
                    return paragraph
                x = re.sub(r"<w:p\b.*?</w:p>", layout, x, flags=re.S)
        parts[n] = x.encode("utf-8")
    # τα σημεία αριθμούνται με τη σειρά που μπήκαν, όπως τα θέλει η D.docOf
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for n in z.namelist():
            out.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), parts[n], zipfile.ZIP_DEFLATED)
    proto = dict(morfi="protypo", ekdosi=1, id=key, title=spec["titlos"], category="-", created="2026-01-01T00:00:00.000Z", modified="2026-01-01T00:00:00.000Z",
                 points=points, free=free, fields=fields)
    return proto, buf.getvalue(), errors, notes


def main():
    spec = json.load(open(os.path.join(ERGASIA, "simeia.json"), encoding="utf-8"))
    out = os.path.join(ERGASIA, "protypa")
    os.makedirs(out, exist_ok=True)
    bad = 0
    koina = spec.pop("_koina")
    for key, s in spec.items():
        proto, docx, errors, notes = simeiose(key, s, koina)
        with zipfile.ZipFile(os.path.join(out, key + ".protypo"), "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("protypo.json", json.dumps(proto, ensure_ascii=False))
            z.writestr("protypo.docx", docx)
        print(("✘" if errors else "✔"), key, len(proto["points"]), "σημεία")
        for e in errors:
            print("    ", e)
        for e in notes:
            print("     σημ.", e)
        bad += bool(errors)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
