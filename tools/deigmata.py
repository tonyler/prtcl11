"""Βγάζει κάθε πρότυπο κενό και συμπληρωμένο με φανταστικά στοιχεία, σε .docx και .pdf, για έλεγχο από άνθρωπο.

Γράφει ERGASIA/deigmata/{kena,symplirwmena}. Ελέγχει ότι έξω από τα σημεία δεν άλλαξε τίποτα και ότι οι σελίδες είναι όσες στο πρωτότυπο.

    python3 -I tools/deigmata.py
"""
import io
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archeio import ERGASIA  # noqa: E402
from elegxos_prosopikon import diavase  # noqa: E402
from sygkrisi import office, pdf_pages  # noqa: E402

MARK = re.compile("\ue5d0(\\d+)\ue5d1")
WHO = "ΔΟΚΙΜ{} Δοκίμι{} του Δείγματου και της Δειγματίας, γεν. 1-1-1980 στην Πόλη, κατ. Πόλης – Οδού 1, Α.Δ.Τ. ΧΧ 000000"
TIMES = {
    "on": WHO.format("ΙΟΣ", "ος"), "o_on": "ο " + WHO.format("ΙΟΣ", "ος"), "gen": "του " + WHO.format("ΙΟΥ", "ου"), "ait": "τον " + WHO.format("ΙΟ", "ο"), "pros": "ΔΟΚΙΜΙΟ Δοκίμιο του Δείγματου",
    "surname": "ΔΟΚΙΜΙΟΣ", "first_name": "Δοκίμιος", "afm": "000000000", "phone": "0000000000", "email": "deigma@example.gr", "id_number": "ΧΧ 000000", "address": "Πόλης – Οδού 1",
}
ALLES = {"service.name": "Α.Τ. Πόλης", "service.full": "Αστυνομικό Τμήμα Πόλης", "service.directorate": "Δ/ΝΣΗ ΑΣΤΥΝ. ΝΟΜΟΥ", "service.directorate_short": "Δ.Α. ΝΟΜΟΥ", "service.department": "ΑΣΤΥΝ. ΤΜΗΜΑ ΠΟΛΗΣ", "service.address": "ΟΔΟΣ 1",
         "service.court_gen": "Πόλης", "service.court_city": "Πόλη", "service.commander": "ΔΕΙΓΜΑΣ Δοκίμιος", "service.commander_rank": "Αστυνόμος Β’", "officer.gen": "του Ανθυπαστυνόμου ΓΡΑΦΙΔΗ Δοκίμιου", "officer.emou": "εμού του Ανθυπαστυνόμου ΓΡΑΦΙΔΗ Δοκίμιου",
         "officer.ait": "Ανθυπαστυνόμο ΓΡΑΦΙΔΗ Δοκίμιο", "officer.on": "ΓΡΑΦΙΔΗΣ Δοκίμιος", "officer.short": "Ανθ. ΓΡΑΦΙΔΗΣ Δοκ.", "officer.rank": "Ανθυπαστυνόμος", "officer2.gen": "Αρχιφύλακα ΔΕΥΤΕΡΟΥ Δοκίμιου",
         "place.report_in": "Στην Πόλη", "place.report_city": "Πόλη", "place.incident_in": "στην Πόλη – Οδός 2", "arrest.place_in": "στην Πόλη – Οδός 2", "arrest.by": "τον Αρχιφύλακα ΤΡΙΤΟ Δοκίμιο της Ο.Π.Κ.Ε. Νομού", "arrest.unit": "της Ο.Π.Κ.Ε. Νομού",
         "case.dioti": "αφαίρεσε δείγμα", "case.egine": "άγνωστος δράστης αφαίρεσε δείγμα.", "case.ti_diavivastiko": "ο ανωτέρω δράστης αφαίρεσε δείγμα.", "case.ti_vas": "διότι αφαίρεσε δείγμα.", "case.ti_syllipsi": "αφαίρεσε δείγμα.", "case.ti_apologia": "αφαίρεσε δείγμα", "arrest.who": "ο Αρχιφύλακας ΤΡΙΤΟΣ Δοκίμιος", "suspect.loipa": "άγαμος, Α.Φ.Μ. 000000000, κιν. 0000000000",
         "numbers.protocol": "0000/0/0", "offence.article": "372 Π.Κ.", "offence.name": "Κλοπή", "offence.gen": "κλοπής", "offence.acc": "κλοπή", "case.against_gen": "αγνώστου δράστη", "case.against_gen_bare": "αγνώστων δραστών",
         "case.result": "από άγνωστα άτομα, σε βάρος σας, μέχρι σήμερα δεν προέκυψαν θετικά στοιχεία"}
DATE = {"d": "5", "MMMM": "Νοεμβρίου", "yyyy": "2026", "WWWW": "Πέμπτη", "d-m-yyyy": "5-11-2026", "dd-mm-yyyy": "05-11-2026", "d MMMM yyyy": "5 Νοεμβρίου 2026"}


# Αποκλειστικά για φανταστικά δείγματα εκτύπωσης. Δεν μπαίνουν στην εφαρμογή.
DEIGMA_ORON = {
    "syllipsi": ("10:15", "10:26"), "reyma_astynomikos": ("10:32", "10:47"),
    "dikaiomata": ("10:28", None), "apologia": ("11:40", "12:02"),
    "katasxesi": ("10:52", "11:05"), "apodosi": ("11:12", "11:21"),
}


def timi(t, p):
    if p.get("frasi"):                                              # δείγμα: σύλληψη ενός, με όλα τα προαιρετικά
        isxyei = {"syllipsi", "gnostos", "pathon", "prospatheies"} if any("syllipsi" in b["an"] for b in p["frasi"]) else {"pathon", "prospatheies"}
        return "".join(x if isinstance(x, str) else timi(t, x) for b in p["frasi"] if all((k[1:] not in isxyei) if k[0] == "!" else k in isxyei for k in b["an"]) for x in b["k"])
    if p.get("keno"):
        return ""
    if p.get("free"):
        return "[" + next(f["label"] for f in t["free"] if f["id"] == p["free"]) + "]"
    own = {f["id"]: f for f in t["fields"]}
    f, how = p["field"], p.get("how", "")
    if f in own:
        return own[f]["fylo"][0]
    if p.get("thesi"):
        return p["prin"].replace("{n}", str(p["thesi"])) + "Μία (1) Έκθεση Δείγμα."
    if t["id"] == "akinitopoiisi" and f == "case.ti_syllipsi":
        return "οδηγούσε υπό την επίδραση οινοπνεύματος."
    if t["id"] == "apati_parochos" and f in ("offence.article", "offence.name"):
        return "386 Π.Κ." if f == "offence.article" else "Απάτη"
    start, end = DEIGMA_ORON.get(t["id"], ("11:07", "11:26"))
    clock = {"arrest.time": "10:00", "time.doc_start_time": start, "time.doc_end_time": end,
             "time.incident_time_from": "09:10", "time.incident_time_to": "09:25"}
    v = DATE.get(how) or (clock[f] if how == "HH:MM" else None) or ALLES.get(f) or TIMES.get(f.split(".")[1]) or "Δείγμα"
    return v.upper() if how.startswith("^") else v


def gemise(docx, values):
    z, out = zipfile.ZipFile(io.BytesIO(docx)), io.BytesIO()
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")  # noqa: E731
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
        for n in z.namelist():
            b = z.read(n)
            if n.startswith("word/") and n.endswith(".xml"):
                x = b.decode()
                y = MARK.sub(lambda m: esc(values[int(m[1])]), x)
                y = re.sub(r"<w:t>(\s[^<]*|[^<]*\s)</w:t>", r'<w:t xml:space="preserve">\1</w:t>', y)
                assert "\ue5d0" not in y
                rx = "(?s)" + "".join(re.escape(s) if i % 2 == 0 else ".*?" for i, s in enumerate(MARK.split(x)))      # ό,τι είναι έξω από τα σημεία μένει ίδιο
                assert re.fullmatch(rx, y.replace('<w:t xml:space="preserve">', "<w:t>")) or re.fullmatch(rx.replace('<w:t\\ xml:space="preserve">', "<w:t>"), y.replace('<w:t xml:space="preserve">', "<w:t>")), n
                b = y.encode()
            o.writestr(n, b)
    return out.getvalue()


def main():
    src, spec = os.path.join(ERGASIA, "protypa"), json.load(open(os.path.join(ERGASIA, "simeia.json"), encoding="utf-8"))
    dirs = {k: os.path.join(ERGASIA, "deigmata", k) for k in ("kena", "symplirwmena")}
    for d in dirs.values():
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    files, pigi = [], {}
    for n in sorted(os.listdir(src)):
        docx, js = diavase(os.path.join(src, n))
        t, k = json.loads(js), n[:-8]
        pigi[k] = spec[k]["pigi"]
        for d, vals in (("kena", ["" for _ in t["points"]]), ("symplirwmena", [timi(t, p) for p in t["points"]])):
            f = os.path.join(dirs[d], k + ".docx")
            open(f, "wb").write(gemise(docx, vals))
            files.append((d, f))
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as ex:
        jobs = [(i, d, [f for e, f in files if e == d][i % 2::2]) for i, d in enumerate(("kena", "kena", "symplirwmena", "symplirwmena"))]
        list(ex.map(lambda j: office(os.path.join(tmp, str(j[0])), "pdf", dirs[j[1]], j[2]), jobs))
    for k in sorted(pigi):
        a, b = pdf_pages(os.path.join(ERGASIA, "pdf", "meta", pigi[k] + ".pdf")), pdf_pages(os.path.join(dirs["symplirwmena"], k + ".pdf"))
        print("✔" if a == b else "✎", k, f"{a} → {b} σελίδες")


if __name__ == "__main__":
    main()
