"""Κλειδώνει τις στήλες που τα πρωτότυπα στοιχίζουν με σκέτα κενά.

Στο πρωτότυπο το «ΔΙΟΙΚΗΤΗΣ» ή η δεύτερη υπογραφή στέκεται δεξιά επειδή κάποιος πάτησε πολλά κενά. Μόλις αριστερά μπει
όνομα με άλλο μήκος, η στήλη φεύγει. Εδώ τα κενά γίνονται στηλοθέτης στο σημείο όπου άρχιζε η στήλη στο πρωτότυπο.

Τα πλάτη μετριούνται με γραμματοσειρές ίδιων αποστάσεων (ERGASIA/grammata): Comic Relief για Comic Sans MS, Carlito για Calibri.
"""
import os
import re
import struct

from archeio import ERGASIA

ARXEIA = {"Comic Sans MS": "ComicRelief", "Calibri": "Carlito"}
KENTRO = re.compile(r"(service\.commander|officer\.(on|rank))")      # όνομα και βαθμός κάτω από υπογραφή: κρατούν το κέντρο τους
_cache = {}


def plati(font, bold):
    """Πλάτος κάθε γράμματος, σε κλάσμα του μεγέθους."""
    key = (ARXEIA[font], bold)
    if key not in _cache:
        b = open(os.path.join(ERGASIA, "grammata", f"{key[0]}-{'Bold' if bold else 'Regular'}.ttf"), "rb").read()
        u = lambda f, o: struct.unpack_from(">" + f, b, o)  # noqa: E731
        T = {b[12 + 16 * i:16 + 16 * i].decode(): u("I", 20 + 16 * i)[0] for i in range(u("H", 4)[0])}
        em, nh, c, out = u("H", T["head"] + 18)[0], u("H", T["hhea"] + 34)[0], T["cmap"], {}
        for i in range(u("H", c + 2)[0]):
            o = c + u("HHI", c + 4 + 8 * i)[2]
            if u("H", o)[0] != 4:
                continue
            n = u("H", o + 6)[0] // 2
            end, st, de, ro = (u(f"{n}H", o + 14 + k) for k in (0, 2 + 2 * n, 2 + 4 * n, 2 + 6 * n))
            for k in range(n):
                for ch in range(st[k], min(end[k], 0xFFFE) + 1):
                    g = (ch + de[k]) & 0xFFFF if not ro[k] else u("H", o + 16 + 6 * n + 2 * k + ro[k] + 2 * (ch - st[k]))[0]
                    out[chr(ch)] = u("H", T["hmtx"] + 4 * min(g, nh - 1))[0] / em
        out["\xa0"] = out[" "]
        _cache[key] = out
    return _cache[key]


def _num(x, n):
    m = re.search(rf'\bw:{n}="(-?\d+)"', x or "")
    return int(m[1]) if m else 0


def kleidose(p, xml, page, sz0):
    """Οι αλλαγές για μία παράγραφο: [(αρχή, τέλος, νέο)], και σημειώσεις. Μόνο όπου σημείο που αλλάζει σπρώχνει στήλη."""
    if p["box"] or p["cell"] or p["fb"] or not p["pts"] or "\t" in p["text"] or "\n" in p["text"] or "\ufffc" in p["text"]:
        return [], []
    m = re.match(r"<w:pPr>.*?</w:pPr>", xml[p["s"]:], re.S)
    ppr = m[0] if m else ""
    ind, jc = re.search(r"<w:ind\b[^>]*>", ppr), re.search(r'<w:jc w:val="(\w+)"', ppr)
    ind = ind[0] if ind else ""
    left = _num(ind, "left") or _num(ind, "start")
    first = left + _num(ind, "firstLine") - _num(ind, "hanging")
    width = page - (_num(ind, "right") or _num(ind, "end"))
    if jc and jc[1] in ("center", "right", "end"):
        return [], []
    text, w = p["text"], []
    for i in p["items"]:
        f = re.search(r'w:ascii="([^"]+)"', i["look"])
        sz = re.search(r'<w:sz w:val="(\d+)"', i["look"])
        if not f or f[1] not in ARXEIA:
            return [], ["άγνωστη γραμματοσειρά σε στήλη: " + (f[1] if f else "-")] if re.search(r" {4,}\S", text.strip()) else []
        W = plati(f[1], bool(re.search(r"<w:b/>", i["look"])))
        w += [W.get(c, 0.55) * (int(sz[1]) if sz else sz0) * 10 for c in i["s"]]
    # θέση κάθε γράμματος, με την αναδίπλωση του Word: τα κενά στο τέλος γραμμής κρέμονται, η λέξη που δεν χωρά κατεβαίνει
    x, pos, a = first, [0] * (len(text) + 1), 0
    for t in re.findall(r"[ \xa0]+|[^ \xa0]+", text):
        n = sum(w[a:a + len(t)])
        if t.strip() and x + n > width + 5:
            x = left
        for k in range(len(t)):
            pos[a + k], x = x, x + w[a + k]
        a += len(t)
    out, stops, dirty = [], [], False
    for g in re.finditer(r"( {4,})|([^ ]+)", text):
        a, b = g.span()
        if g[2]:
            dirty = dirty or any(s < b and e > a for s, e, _ in p["pts"])
            continue
        rest = re.split(r" {4,}", text[b:])[0].rstrip()
        if not rest:
            continue
        own = next((pt for s, e, pt in p["pts"] if s == b and e >= b + len(rest)), None)
        centre = bool(own and KENTRO.match(own.get("field", "")))
        if not dirty and not (centre and a == 0):
            continue
        if pos[b] <= pos[a]:                                        # το κενό τελειώνει σε άλλη γραμμή: δεν είναι στήλη
            return [], ["στήλη σε δεύτερη γραμμή, μένει όπως είναι: «" + rest[:30] + "»"]
        at = pos[b] + (sum(w[b:b + len(rest)]) / 2 if centre else 0)
        stops.append((round(at), "center" if centre else "left"))
        put = True
        for i in p["items"]:
            s, e = max(a, i["o"]), min(b, i["o"] + len(i["s"]))
            if s < e:                                               # τα κενά έχουν ένα byte, αλλά πριν από αυτά μπορεί να υπάρχει &amp;
                raw = xml[i["a"]:i["e"]]
                q = [0]
                for t in re.findall(r"&[^;]+;|.", raw, re.S):
                    q.append(q[-1] + len(t))
                out.append((i["a"] + q[s - i["o"]], i["a"] + q[e - i["o"]], '</w:t><w:tab/><w:t xml:space="preserve">' if put else ""))
                put = False
        dirty = False
    if stops:                                                       # τα κενά στο τέλος θα μετρούσαν στο κεντράρισμα της τελευταίας στήλης
        end = len(text.rstrip(" "))
        for i in p["items"]:
            s = max(end, i["o"])
            if s < i["o"] + len(i["s"]) and "<w:u " not in i["look"]:
                out.append((i["a"] + len(xml[i["a"]:i["e"]].rstrip(" ")) if s > i["o"] or i["s"].strip(" ") else i["a"], i["e"], ""))
        new = "".join(f'<w:tab w:val="{k}" w:pos="{v}"/>' for v, k in stops)
        old = re.search(r"<w:tabs>.*?</w:tabs>", ppr, re.S)
        if old:
            at = p["s"] + old.start() + len("<w:tabs>")
            out.append((at, at + len(old[0]) - len("<w:tabs></w:tabs>"), "".join(sorted(re.findall(r"<w:tab [^>]*/>", old[0]) + re.findall(r"<w:tab [^>]*/>", new), key=lambda t: _num(t, "pos")))))
        elif ppr:
            before = re.match(r"<w:pPr>(?:<w:(?:pStyle|keepNext|keepLines|pageBreakBefore|widowControl|suppressLineNumbers|shd)\b[^>]*/>|<w:(framePr)\b[^>]*/>|<w:(numPr|pBdr)>.*?</w:\2>)*", ppr, re.S)
            out.append((p["s"] + before.end(),) * 2 + ("<w:tabs>" + new + "</w:tabs>",))
        else:
            out.append((p["s"], p["s"], "<w:pPr><w:tabs>" + new + "</w:tabs></w:pPr>"))
    return out, [f"{len(stops)} στήλη στα " + ", ".join(f"{v / 567:.1f} εκ." for v, _ in stops)] if stops else []


# Κέντρα τίτλων υπογραφής σε twips από την αρχή της στήλης ή του κελιού.
# Τα ονόματα και οι βαθμοί μοιράζονται τους ίδιους στηλοθέτες.
CENTRES = {
    "deltio": (4970,),
    "iatriki": (1400, 6050),
    "diavivastiko_syllipsi": (6490,),
    "diavivastiko_agnostos": (6645,),
    "apati_parochos": (6215,),
    "enimerosi": (2340,),
}


def signatures(key, xml, points):
    if key not in CENTRES:
        return xml
    stops = CENTRES[key]
    tabs = "<w:tabs>" + "".join(f'<w:tab w:val="center" w:pos="{x}"/>' for x in stops) + "</w:tabs>"
    found = []

    def align(match):
        p = match[0]
        text = re.sub("<[^>]+>", "", p)
        marks = re.findall("\ue5d0(\\d+)\ue5d1", text)
        if not marks or re.sub("\ue5d0\\d+\ue5d1", "", text).strip():
            return p
        fields = [points[int(m)].get("field", "") for m in marks]
        if not all(KENTRO.fullmatch(f) or f == "service.commander_rank" for f in fields):
            return p
        assert len(fields) == len(stops), (key, fields)
        found.append(fields)
        p = re.sub(r"<w:tabs>.*?</w:tabs>|<w:(?:ind|jc) [^>]*/>|<w:tab\s*/>", "", p)
        p = re.sub(r"(<w:pPr>(?:<w:pStyle [^>]*/>)?)", lambda m: m[0] + tabs, p, count=1)
        # Διατηρούμε τα run properties του κάθε πεδίου, αφαιρώντας μόνο τα κενά στοίχισης.
        return re.sub(r"<w:t\b[^>]*>([^<]*)</w:t>", lambda m: "<w:tab/><w:t>" + m[1].strip() + "</w:t>" if m[1].strip() else "", p)

    xml = re.sub(r"<w:p\b.*?</w:p>", align, xml, flags=re.S)
    assert len(found) == 2, (key, found)
    # Ο τίτλος, το κενό της υπογραφής, το όνομα και ο βαθμός αλλάζουν σελίδα μαζί.
    paragraphs = list(re.finditer(r"<w:p\b.*?</w:p>", xml, re.S))
    name, rank = [i for i, p in enumerate(paragraphs) if tabs in p[0]]
    first = name - (3 if key == "enimerosi" else 4)
    assert first >= 0 and rank == name + 1 and all(
        not re.sub("<[^>]+>", "", paragraphs[i][0]).strip() for i in (name - 2, name - 1)
    ), key
    block = xml[paragraphs[first].start():paragraphs[rank].start()]
    assert "<w:sectPr" not in block and "</w:tbl>" not in block, key
    block, count = re.subn(r"(<w:pPr>(?:<w:pStyle[^>]*/>)?)", r"\1<w:keepNext/>", block)
    assert count == rank - first, key
    return xml[:paragraphs[first].start()] + block + xml[paragraphs[rank].start():]


def witness_table(key, xml):
    """Μεταφέρει αυτούσιο τον πίνακα από το πλαίσιο σχεδίασης στο σώμα του Word."""
    if key not in ("apati_astynomikos", "reyma_astynomikos"):
        return xml
    before, body = xml.split("<w:body>")
    frame, rest = body.split("</mc:AlternateContent></w:r></w:p>", 1)
    table = re.search(r"<w:tbl>.*?</w:tbl>", frame, re.S)[0]
    assert table.count("<w:tr>") == 2 and table.count("<w:tc>") == 6 and "\ue5d0" not in frame
    x, y = [round(int(v) / 635) for v in re.findall(r"<wp:posOffset>(-?\d+)</wp:posOffset>", frame)[:2]]
    # Απόσταση πλαισίου από το περιεχόμενο και κενό πριν από τον τίτλο στο αρχείο.
    x += 114
    rest = '<w:p><w:pPr><w:spacing w:line="264" w:lineRule="exact"/></w:pPr></w:p>' + rest
    anchor = f'<w:tblpPr w:vertAnchor="page" w:horzAnchor="margin" w:tblpX="{x}" w:tblpY="{y}"/>'
    return before + "<w:body>" + table.replace("<w:tblPr>", "<w:tblPr>" + anchor, 1) + rest


# Μετρημένες αφετηρίες του δεύτερου τμήματος (twips από την αρχή της γραμμής).
# Δεν εξαρτώνται από την εγκατεστημένη γραμματοσειρά ή τα κενά του παλιού ονόματος.
SIGNATURE_LEFT = {
    "akinitopoiisi": 4760, "apati_astynomikos": 2364, "apati_minysi": 2354,
    "apodosi": 2235, "astynomikos": 1264, "enorki": 2300,
    "listeia_astynomikos": 2239, "listeia_enorki": 2140, "reyma_astynomikos": 2070,
    "somatiki_erevna": 2438, "syllipsi": 1570, "endo_choris_orko": 3399,
    "nark_gnostopoiisi": 2350,
}
COLUMNS = {
    "deltio": {"suspect.afm": 2162},
    "apati_parochos": {"officer.short": 5955},
    "iatriki": {"service.department": 5598, "service.address": 4736, "officer.short": 5708},
    "diavivastiko_agnostos": {"service.department": 6012, "officer.short": 4875, "service.address": 5617},
}


def columns(key, xml, points):
    def align(match):
        p = match[0]
        if "<w:tab/>" not in p:
            return p
        mark = re.search("\ue5d0(\\d+)\ue5d1", p)
        if not mark:
            return p
        f = points[int(mark[1])].get("field", "")
        pos = COLUMNS.get(key, {}).get(f)
        if ".fylo_" in f:
            pos = SIGNATURE_LEFT.get(key)
            if key == "apologia":
                pos = 3450 if "Ανακριτικός" not in p else 2650
            if key == "endo_choris_orko":
                p = re.sub(r" {15,}Ο Ανακριτικός", "       Ο Ανακριτικός", p)
            if key == "nark_gnostopoiisi":
                p = re.sub(r"(?<=>) {100,}(?=</w:t>)", "", p)
        if not pos:
            return p
        stops = f'<w:tabs><w:tab w:val="left" w:pos="{pos}"/></w:tabs>'
        return re.sub(r"<w:tabs>.*?</w:tabs>", stops, p, count=1)

    return re.sub(r"<w:p\b.*?</w:p>", align, xml, flags=re.S)
