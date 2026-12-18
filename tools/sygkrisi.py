"""Μετατρέπει τα επιλεγμένα πρωτότυπα σε .docx και τα συγκρίνει με τα πρωτότυπα.

Διαβάζει ERGASIA/telikes.json, γράφει ERGASIA/docx/*.docx και ERGASIA/sygkrisi.md.
Απορρίπτει έγγραφα πριν από το 2025, και όσα έχουν πρόσφατο όνομα αλλά παλιό κείμενο.
Η σύγκριση γίνεται με LibreOffice: κείμενο, σελίδες, μορφή κάθε παραγράφου. Βγάζει και PDF για έλεγχο με το μάτι
(ERGASIA/pdf/prin και meta). Δεν αντικαθιστά έλεγχο στο Word.

    python3 -I tools/sygkrisi.py
"""
import collections
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archeio import ARXEIO, ERGASIA, date_of  # noqa: E402

APO = 2025
NS = {p: "urn:oasis:names:tc:opendocument:xmlns:%s:1.0" % u for p, u in
      dict(office="office", text="text", style="style", fo="xsl-fo-compatible", meta="meta", table="table", draw="drawing").items()}
Q = lambda p, n: "{%s}%s" % (NS[p], n)  # noqa: E731
LOOK = [("fo", "font-size"), ("fo", "font-weight"), ("fo", "font-style"), ("style", "font-name"), ("style", "text-underline-style"),
        ("fo", "text-align"), ("fo", "margin-left"), ("fo", "margin-right"), ("fo", "margin-top"), ("fo", "margin-bottom"), ("fo", "text-indent"), ("fo", "line-height")]


def office(profile, fmt, out, files):
    r = subprocess.run(["soffice", "-env:UserInstallation=file://" + profile, "--headless", "--convert-to", fmt, "--outdir", out, *files],
                       capture_output=True, text=True, timeout=170)
    missing = [f for f in files if not os.path.exists(os.path.join(out, os.path.splitext(os.path.basename(f))[0] + "." + fmt.split(":")[0]))]
    if missing:
        raise SystemExit(f"Δεν μετατράπηκαν σε {fmt}: {missing}\n{r.stderr}")


def model(path):
    """Ό,τι χρειάζεται η σύγκριση από ένα .fodt."""
    root = ET.parse(path).getroot()
    styles = {(s.get(Q("style", "family")), s.get(Q("style", "name"))): s for s in root.iter(Q("style", "style"))}
    defaults = {s.get(Q("style", "family")): s for s in root.iter(Q("style", "default-style"))}

    def look(family, name, full=True):
        out, chain = {}, []
        while name and (family, name) in styles and name not in chain:
            chain.append(name)
            s = styles[(family, name)]
            for pr in s:
                for p, n in LOOK:
                    v = pr.get(Q(p, n))
                    if v is not None:
                        out.setdefault(n, v)
            name = s.get(Q("style", "parent-style-name"))
        for pr in defaults.get(family, []) if full else []:
            for p, n in LOOK:
                v = pr.get(Q(p, n))
                if v is not None:
                    out.setdefault(n, v)
        return out

    def flat(e, base):
        """[(κείμενο, μορφή γραμμάτων)]: κάθε κομμάτι με ό,τι κληρονομεί από την παράγραφο και τα span."""
        out = [(e.text or "", base)]
        for k in e:
            if k.tag == Q("text", "s"):
                out.append((" " * int(k.get(Q("text", "c"), "1")), base))
            elif k.tag == Q("text", "tab"):
                out.append(("\t", base))
            elif k.tag == Q("text", "line-break"):
                out.append(("\n", base))
            elif k.tag == Q("text", "span"):
                own = look("text", k.get(Q("text", "style-name")), False)
                out += flat(k, {**base, **own})
            elif not k.tag.startswith("{" + NS["draw"]):
                out += flat(k, base)
            out.append((k.tail or "", base))
        return out

    paras = []
    for body in [*root.iter(Q("style", "master-page")), *root.iter(Q("office", "body"))]:
        for e in body.iter():
            if e.tag in (Q("text", "p"), Q("text", "h")):
                base = look("paragraph", e.get(Q("text", "style-name")))
                runs = [r for r in flat(e, base) if r[0]]
                paras.append(("".join(t for t, _ in runs), base, runs))
    page = [{k.split("}")[1]: v for k, v in p.attrib.items() if re.search(r"page-|margin", k)} for p in root.iter(Q("style", "page-layout-properties"))]
    return dict(paras=paras, page=page, tables=len(list(root.iter(Q("table", "table")))), images=len(list(root.iter(Q("draw", "image")))))


def cm(v):
    m = re.fullmatch(r"(-?[\d.]+)(cm|mm|in|pt)", v or "")
    return float(m[1]) * {"cm": 1, "mm": .1, "in": 2.54, "pt": 2.54 / 72}[m[2]] if m else None


def same(a, b):
    x, y = cm(a or "0cm"), cm(b or "0cm")
    return a == b or (x is not None and y is not None and abs(x - y) < .03)


SAME = {None: "", "start": "", "left": "", "normal": "", "none": "", "100%": ""}
CHAR = ("font-size", "font-weight", "font-style", "font-name", "text-underline-style")


def compare(a, b):
    out = []
    x, y = [[p for p in m["paras"] if p[0].strip()] for m in (a, b)]
    tx, ty = [[" ".join(p[0].split()) for p in L] for L in (x, y)]
    if tx != ty:
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, tx, ty, False).get_opcodes():
            if tag != "equal":
                out.append(f"κείμενο: «{' ¶ '.join(tx[i1:i2])[:90]}» → «{' ¶ '.join(ty[j1:j2])[:90]}»")
    for k, t in (("pages", "σελίδες"), ("tables", "πίνακες"), ("images", "εικόνες")):
        if a[k] != b[k]:
            out.append(f"{t}: {a[k]} → {b[k]}")
    cnt = collections.Counter()
    if tx == ty:
        for (_, la, ra), (_, lb, rb) in zip(x, y):
            for _, n in LOOK:
                u, v = SAME.get(la.get(n), la.get(n)), SAME.get(lb.get(n), lb.get(n))
                if n not in CHAR and not same(u, v):
                    cnt[f"{n} {u or '-'} → {v or '-'} (παράγραφοι)"] += 1
            ca, cb = [[(c, l) for t, l in r for c in t if not c.isspace()] for r in (ra, rb)]
            for (_, l1), (_, l2) in zip(ca, cb):
                for n in CHAR:
                    u, v = SAME.get(l1.get(n), l1.get(n)), SAME.get(l2.get(n), l2.get(n))
                    if not same(u, v):
                        cnt[f"{n} {u or '-'} → {v or '-'} (γράμματα)"] += 1
    out += [f"{k}: {v}" for k, v in cnt.most_common(6)]
    if a["page"] and b["page"]:
        for n in ("page-width", "page-height", "margin-left", "margin-right", "margin-top", "margin-bottom"):
            if not same(a["page"][0].get(n), b["page"][0].get(n)):
                out.append(f"σελίδα {n}: {a['page'][0].get(n)} → {b['page'][0].get(n)}")
    return out


def pdf_pages(path):
    """Ο μετρητής μέσα στο .fodt μένει από το αρχικό αρχείο, γι' αυτό οι σελίδες μετριούνται στο PDF."""
    b = open(path, "rb").read()
    n = len(re.findall(rb"/Type\s*/Page(?![s\w])", b))
    if not n:
        raise SystemExit("Δεν βρέθηκαν σελίδες στο " + path)
    return n


def work(args):
    n, items, tmp = args
    prof = os.path.join(tmp, f"prof{n}")
    A, B = os.path.join(tmp, f"a{n}"), os.path.join(tmp, f"b{n}")
    out = os.path.join(ERGASIA, "docx")
    for d in (A, B):
        os.makedirs(d)
    src = []
    for key, path in items:
        dst = os.path.join(A, key + os.path.splitext(path)[1].lower())
        shutil.copyfile(path, dst)
        src.append(dst)
        if dst.endswith(".docx"):
            shutil.copyfile(path, os.path.join(out, key + ".docx"))
    old = [s for s in src if s.endswith(".doc")]
    if old:
        office(prof, "docx:MS Word 2007 XML", out, old)
    new = [os.path.join(out, k + ".docx") for k, _ in items]
    for fmt in ("fodt", "pdf"):
        office(prof, fmt, A, src)
        office(prof, fmt, B, new)
    res = []
    for key, _ in items:
        f = [os.path.join(d, key) for d in (A, B)]
        m = [dict(model(x + ".fodt"), pages=pdf_pages(x + ".pdf")) for x in f]
        res.append((key, compare(*m)))
        for d, s in (("prin", f[0]), ("meta", f[1])):
            os.makedirs(os.path.join(ERGASIA, "pdf", d), exist_ok=True)
            shutil.copyfile(s + ".pdf", os.path.join(ERGASIA, "pdf", d, key + ".pdf"))
    return res


def main():
    conf = json.load(open(os.path.join(ERGASIA, "telikes.json"), encoding="utf-8"))
    os.makedirs(os.path.join(ERGASIA, "docx"), exist_ok=True)
    items, lines = [], ["# Μετατροπή και σύγκριση\n"]
    for key, rel in conf["arxeia"].items():
        p = os.path.join(ARXEIO, rel)
        if date_of(p).year < APO and key not in conf["exaireseis"]:
            lines.append(f"- ✘ {key}: απορρίφθηκε, {date_of(p)}")
        else:
            items.append((key, p))
    with tempfile.TemporaryDirectory(dir=ERGASIA) as tmp, ThreadPoolExecutor(4) as ex:
        res = [r for part in ex.map(work, [(i, items[i::4], tmp) for i in range(4) if items[i::4]]) for r in part]
        txt = {}
        for key, _ in items:
            root = ET.parse(next(os.path.join(tmp, d, key + ".fodt") for d in os.listdir(tmp) if d[0] == "a" and os.path.exists(os.path.join(tmp, d, key + ".fodt")))).getroot()
            txt[key] = " ".join(root.find(Q("office", "body")).itertext())
    for key, diff in sorted(res):
        years = [int(y) for y in re.findall(r"\b20[12]\d\b", txt[key])]
        stale = " · ΠΑΛΙΟ ΚΕΙΜΕΝΟ" if years and max(years) < APO and key not in conf["exaireseis"] else ""
        lines.append(f"- {'✔' if not diff else '✎'} {key}: {'; '.join(diff) or 'ίδιο'}{stale}")
    open(os.path.join(ERGASIA, "sygkrisi.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
