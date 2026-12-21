"""Πύλη πριν το πακέτο: ψάχνει προσωπικά στοιχεία σε ΟΛΑ τα μέρη κάθε προτύπου. Ό,τι βρεθεί σταματά το πακέτο.

Τα ονόματα τα παίρνει από το ίδιο το αρχείο: φακέλους, αρχεία και τις παλιές τιμές του ERGASIA/simeia.json.
Δεν αντικαθιστά την ανάγνωση κάθε προτύπου από άνθρωπο.

    python3 -I tools/elegxos_prosopikon.py [αρχείο.docx ή .protypo ...]
"""
import functools
import glob
import html
import io
import json
import os
import re
import sys
import unicodedata
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archeio import ARXEIO, ERGASIA  # noqa: E402

MARK = re.compile("\ue5d0[^\ue5d1]*\ue5d1")
KEF = "Α-ΩΆΈΉΊΌΎΏΪΫ"
MOTIVA = [
    ("ΑΦΜ ή άλλος εννιαψήφιος", r"(?<!\d)\d{9}(?!\d)"), ("ταυτότητα", r"(?<![\w])[Α-ΩA-Z]{1,2}[ -]?\d{6,8}(?!\d)"), ("αριθμός μητρώου αστυνομικού", r"\d{5,6}/ΕΛ"),
    ("τηλέφωνο", r"(?<!\d)(?:\+?30)?[26]\d{2,4}[ -–]{0,3}\d{4,7}(?!\d)"), ("IBAN", r"GR\d{2}[ \d]{20,}"), ("IMEI ή κάρτα", r"(?<!\d)\d{14,19}(?!\d)"),
    ("πινακίδα", r"(?<![\w])[ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ]{3}[ -]?\d{4}(?!\d)"), ("email", r"[\w.+-]+@[\w-]+\.\w+"), ("ιστοσελίδα", r"https?://(?!schemas\.|purl\.|www\.w3\.)\S+"),
    ("ημερομηνία", r"(?<![\d/])\d{1,2}[-–/.]\d{1,2}[-–/.](?:19|20)?\d{2}(?![\d/])"), ("ημερομηνία", r"\d{1,2} (?:Ιαν|Φεβ|Μαρτ|Απρ|Μα[ΐϊ]|Ιουν|Ιουλ|Αυγ|Σεπτ|Οκτ|Νοεμ|Δεκ)\w+ (?:19|20)\d{2}"),
    ("ώρα", r"(?<!\d)\d\d:\d\d(?!\d)"), ("αριθμός πρωτοκόλλου", r"10\d\d/\d+/\d+"), ("επώνυμο και όνομα", rf"(?<![\w])[{KEF}]{{4,}} [{KEF}][α-ωά-ώϊΐϋΰ]{{2,}}"),
    ("πατρώνυμο", rf"(?:του|της) [{KEF}][α-ωά-ώϊΐϋΰ]+ και της [{KEF}]"),
]
# Σταθερό κείμενο των εντύπων που μοιάζει με τα παραπάνω. Μόνο νόμοι, γνωμοδοτήσεις και τίτλοι, ποτέ πρόσωπα.
OK = ["27.6.2019", "29-6-2009", "29-9-2009", "10-5-2011"]


def norm(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).upper()


# Λέξεις που υπάρχουν σε ονόματα φακέλων ή παλιές τιμές αλλά και στο σταθερό κείμενο των εντύπων
KOINES = set(norm("""ΑΣΤΥΝΟΜΙΚΟΣ ΑΣΤΥΝΟΜΙΚΟΥ ΑΣΤΥΝΟΜΙΑ ΑΣΤΥΝΟΜΙΚΗ ΤΜΗΜΑ ΥΠΗΡΕΣΙΑ ΥΠΗΡΕΣΙΑΣ ΕΚΘΕΣΗ ΕΚΘΕΣΕΙΣ ΔΙΚΟΓΡΑΦΙΑ ΔΙΚΟΓΡΑΦΙΑΣ ΕΛΛΗΝΙΚΗ ΔΙΟΙΚΗΤΗΣ
ΑΡΧΙΦΥΛΑΚΑΣ ΑΝΘΥΠΑΣΤΥΝΟΜΟΣ ΚΑΤΗΓΟΡΟΥΜΕΝΟΣ ΚΑΤΗΓΟΡΟΥΜΕΝΟΥ ΠΡΟΣ ΘΕΜΑ ΣΤΟΙΧΕΙΩΝ
ΔΙΚΟΝΟΜΙΑΣ ΠΟΙΝΙΚΗΣ ΤΑΥΤΟΤΗΤΑΣ ΑΔΕΙΑΣ ΟΧΗΜΑΤΟΣ ΦΥΛΑΞΗΣ""").split())


@functools.lru_cache(maxsize=1)
def onomata():
    """Επώνυμα από τους φακέλους του αρχείου και κάθε κεφαλαίο όνομα των παλιών τιμών."""
    out = set()
    for d, _, _ in os.walk(ARXEIO):
        for w in re.findall(rf"[{KEF}]{{5,}}", unicodedata.normalize("NFC", os.path.basename(d))):
            if re.search("(?:ΟΣ|ΗΣ|ΑΣ|ΟΥ|ΙΔΗ|ΑΚΗ|ΠΟΥΛΟ)$", norm(w)):
                out.add(norm(w))
    spec = json.load(open(os.path.join(ERGASIA, "simeia.json"), encoding="utf-8"))
    docs = [os.path.join(ERGASIA, "docx", s["pigi"] + ".docx") for k, s in spec.items() if k != "_koina"]
    for f in docs:
        for n, t in keimena(open(f, "rb").read()):
            for sur, first in re.findall(rf"(?<![\w])([{KEF}]{{4,}}) ([{KEF}][α-ωά-ώϊΐϋΰ]{{2,}})", t):
                out |= {norm(sur), norm(first)}
            for a, b in re.findall(rf"(?:του|της) ([{KEF}][α-ωά-ώϊΐϋΰ]+) και της ([{KEF}][α-ωά-ώϊΐϋΰ]+)", t):
                out |= {norm(a), norm(b)}
    return out - KOINES


def keimena(docx):
    """Κείμενο κάθε μέρους. Στα μέρη του Word ανά παράγραφο, και ό,τι κρύβεται σε ιδιότητες. Περιλαμβάνει σχόλια και σβησμένο κείμενο."""
    z = zipfile.ZipFile(io.BytesIO(docx))
    for n in z.namelist():
        if not n.endswith((".xml", ".rels")):
            continue
        x = z.read(n).decode("utf-8", "replace")
        if n.startswith("word/") and not re.search(r"(styles|fontTable|theme\d*|webSettings|numbering|settings)\.xml$", n):
            x = re.sub(r">-?\d+</(?!w:)", "></", x)      # αριθμοί σε στοιχεία σχεδίου (θέση, μέγεθος πλαισίου), όχι κείμενο
            y = re.sub(r"</w:p>|<w:tab/>|<w:br\b[^>]*/>", "\n", x)
            y = re.sub(r"<(?!/?w:(?:t|delText|instrText)\b)[^>]*>", "", y)
            yield n, html.unescape(re.sub(r"<[^>]*>", "", y))
            yield n + " (ιδιότητες)", html.unescape("\n".join(re.findall(r'(?:descr|title|alt|name|w:author|w:initials|w:tooltip|Target)="([^"]*)"', x)))
        else:
            yield n, html.unescape(re.sub(r"<[^>]*>", "\n", x))


def elegxe(docx, json_text=""):
    out, names = [], onomata()
    z = zipfile.ZipFile(io.BytesIO(docx))
    for n in z.namelist():
        if re.search(r"comments|people|thumbnail|vbaProject|activeX|embeddings", n):
            out.append((n, "απαγορευμένο μέρος", ""))
        if re.search(r"media/", n):
            out.append((n, "εικόνα: θέλει έλεγχο με το μάτι", "ΠΡΟΣΟΧΗ"))
    for n, t in list(keimena(docx)) + [("protypo.json", json_text)]:
        t = MARK.sub("⟦⟧", unicodedata.normalize("NFC", t))
        if n == "docProps/core.xml" or n == "docProps/app.xml":
            t = re.sub(r"\d{4}-\d\d-\d\dT[\d:]+Z|LibreOffice\S*|\$\S+|[\w-]*_project\S*", "", t)
            for w in re.findall(r"[^\W\d_]{3,}", t):
                if w not in ("Microsoft", "Office", "Word", "false", "true", "Normal", "dotm", "dot", "Linux"):
                    out.append((n, "ιδιότητα αρχείου", w))
            continue
        if not n.startswith("word/") and n != "protypo.json":
            continue
        for what, rx in MOTIVA:
            for m in re.finditer(rx, t):
                if m[0] not in OK and not (n == "protypo.json"):
                    out.append((n, what, m[0]))
        for w in re.findall(r"[^\W\d_]{4,}", t):
            if w[0].isupper() and norm(w) in names:      # τα ονόματα γράφονται πάντα με κεφαλαίο
                out.append((n, "όνομα από το αρχείο", w))
    return sorted(set(out))


def diavase(path):
    b = open(path, "rb").read()
    if path.endswith(".protypo"):
        z = zipfile.ZipFile(io.BytesIO(b))
        return z.read("protypo.docx"), z.read("protypo.json").decode()
    return b, ""


def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ERGASIA, "protypa", "*.protypo")))
    bad = 0
    for f in files:
        found = elegxe(*diavase(f))
        stop = [x for x in found if x[2] != "ΠΡΟΣΟΧΗ"]
        print("✘" if stop else "✔", os.path.basename(f), len(stop))
        for n, what, v in found[:40]:
            print("    ", n, "·", what, "·", v)
        bad += bool(stop)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
