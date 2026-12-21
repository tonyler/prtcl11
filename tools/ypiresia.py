"""Βάζει τα στοιχεία μίας υπηρεσίας παντού: στην εφαρμογή και στα κενά έντυπα.

    python3 -I tools/ypiresia.py            για το ypiresies/kiato.json
    python3 -I tools/ypiresia.py akropoli   για το ypiresies/akropoli.json

Νέα υπηρεσία: αντίγραψε το kiato.json με άλλο όνομα, άλλαξε τις τιμές δεξιά και τρέξε την εντολή.
Τιμή που δεν ξέρεις μένει "" και στο έντυπο βγαίνουν τελείες. Τα ονόματα αριστερά δεν αλλάζουν.
"""
import base64
import hashlib
import html
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
TAG = re.compile(r"\{\{([^{}|]+)(\|ΚΕΦ)?(?:\|(\d+))?\}\}( *)")
PARTS = re.compile(r"word/(document|header\d*|footer\d*)\.xml")


def kefalaia(s):
    s = unicodedata.normalize("NFD", s)
    return unicodedata.normalize("NFC", "".join(c for c in s if c not in "\u0301\u0384")).upper()


def platos(v):
    """Πλάτος κειμένου μετρημένο σε κενά, κατά προσέγγιση."""
    return round(sum(3.7 if c == "…" else 1 if c in " .,-:" else 2.7 if c.isupper() else 2 if c.isdigit() else 1.75 for c in v))


def gemise(xml, y):
    """{{Όνομα}} η τιμή, {{Όνομα|ΚΕΦ}} με κεφαλαία. Ο αριθμός είναι το πλάτος της θέσης, για να μη μετακινηθεί η διπλανή στήλη."""
    y = {**y, "Οδός και Τ.Κ.": ", ".join(x for x in (y["Οδός"], y["Τ.Κ."]) if x)}

    def value(m):
        v = y[html.unescape(m[1])] or "……………"
        v = kefalaia(v) if m[2] else v
        return html.escape(v, quote=False) + (" " * max(3, int(m[3]) - platos(v)) if m[3] else m[4])
    return TAG.sub(value, xml)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "kiato"
    y = json.loads((APP / "ypiresies" / (Path(name).stem + ".json")).read_text(encoding="utf-8"))
    vasi = json.loads((APP / "ypiresies" / "kiato.json").read_text(encoding="utf-8"))
    if set(y) != set(vasi):
        sys.exit(f"ΣΤΑΜΑΤΗΣΕ. Λείπουν: {sorted(set(vasi) - set(y))}. Άγνωστα: {sorted(set(y) - set(vasi))}")
    if not all(isinstance(v, str) for v in y.values()):
        sys.exit("ΣΤΑΜΑΤΗΣΕ. Όλες οι τιμές μπαίνουν μέσα σε εισαγωγικά.")
    etoima = {}
    for f in sorted((APP / "entypa_protypa").rglob("*.docx")):
        with zipfile.ZipFile(f) as z:
            etoima[f] = [(i, gemise(z.read(i).decode("utf-8"), y).encode("utf-8") if PARTS.fullmatch(i.filename) else z.read(i)) for i in z.infolist()]
    index = APP / "index.html"
    s = index.read_text(encoding="utf-8")
    block = "window.YPIRESIA = " + json.dumps(y, ensure_ascii=False, indent=1).replace("</", "<\\/") + ";\n"
    s, n = re.subn(r"(?:window\.YPIRESIA = \{.*?\n\};\n)?(?=window\.KATALOGOS = )", lambda m: block, s, count=1, flags=re.S)
    assert n == 1
    marks = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(x.encode()).digest()).decode() + "'" for x in re.findall(r"<script>(.*?)</script>", s, re.S))
    s, n = re.subn(r"(script-src )(?:'sha256-[^']+' ?)+", lambda m: m[1] + marks, s, count=1)
    assert n == 1
    for f, parts in etoima.items():
        out = APP / "entypa" / f.relative_to(APP / "entypa_protypa")
        out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for i, data in parts:
                z.writestr(i, data)
    index.write_text(s, encoding="utf-8", newline="\n")
    paki = APP / "Dikografies.zip"
    if paki.exists():
        with zipfile.ZipFile(paki, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(index, "Dikografies.html")
    print(f"✔ {y['Υπηρεσία']}: εφαρμογή και {len(etoima)} έντυπα")
    kena = [k for k, v in y.items() if not v]
    if kena:
        print("Χωρίς τιμή, βγαίνουν τελείες:", ", ".join(kena))


if __name__ == "__main__":
    main()
