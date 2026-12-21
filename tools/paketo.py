"""Βάζει τα πρότυπα και τους κανόνες μέσα στο index.html. Σταματά αν ο έλεγχος προσωπικών στοιχείων βρει κάτι.

    python3 -I tools/paketo.py            γράφει το index.html
    python3 -I tools/paketo.py --elegxos  ελέγχει μόνο, δεν γράφει τίποτα
"""
import base64
import hashlib
import itertools
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elegxos_prosopikon as pyli  # noqa: E402
import kanones  # noqa: E402
from archeio import ERGASIA  # noqa: E402

INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "index.html")
MARK = re.compile("\ue5d0(\\d+)(-\\d*|)\ue5d1")


def isxyei(otan, a):
    return all(not a.get(k[1:]) if k[0] == "!" else bool(a.get(k)) for k in otan)


def elegxe(per, pedia, P):
    """Οι κανόνες σε κάθε συνδυασμό απαντήσεων, και ότι κάθε πρότυπο είναι σωστό .protypo."""
    ids = {f["id"] for f in pedia}
    assert len(ids) == len(pedia), "διπλό πεδίο"
    for f in pedia:
        assert all(d == "*" or d in ids for d in f.get("apo", [])), f["id"]
    for k, (t, docx) in P.items():
        own, free = {x["id"] for x in t["fields"]}, {x["id"] for x in t["free"]}
        ola = [x for p in t["points"] for x in ([y for b in p["frasi"] for y in b["k"] if isinstance(y, dict)] if p.get("frasi") else [p])]
        assert all(p.get("keno") or p.get("free") in free or p.get("field") in ids | own for p in ola), (k, [p.get("field") for p in t["points"] if p.get("field") and p["field"] not in ids | own])
        z = zipfile.ZipFile(docx)
        marks = {int(m[1]) for n in z.namelist() if n.startswith("word/") and n.endswith(".xml") for m in MARK.finditer(z.read(n).decode())}
        assert marks == set(range(len(t["points"]))), (k, "σημεία")
        syn = [p for p in t["points"] if p.get("field") == "case.attachments"]
        assert len(syn) == ("diavivastiko" in k) and all(p["thesi"] == 1 and p["last"] and p["lines"] for p in syn), (k, "τα συνημμένα είναι μία λίστα, χωρίς σταθερές γραμμές")
    assert [k for k in P if "diavivastiko" in k] == ["diavivastiko_syllipsi", "diavivastiko_agnostos"] and [k for k in P if "vas" in k.split("_")] == ["vas"], "ένα κοινό έντυπο για κάθε χρήση"
    gnosta = set(kanones.EROTISEIS) | kanones.SIMAIES
    assert all(x.lstrip("!") in gnosta for L in kanones.FRASEIS.values() for an, _ in L for x in an), "άγνωστη συνθήκη σε φράση"
    assert all(set(r["simaies"]) <= kanones.SIMAIES for r in per) and set(kanones.DIAFORES) <= {r["adikima"] for r in per}
    n = 0
    lines = {y["titlos"] for r in per for y in r["ypenthymiseis"] if y.get("syn")}
    assert lines == set(kanones.YP_SYN), ("γραμμή χωρίς υπενθύμιση", set(kanones.YP_SYN) - lines)
    assert all(x.endswith(".") and "\n" not in x for L in kanones.YP_SYN.values() for x in L), "γραμμές συνημμένων"
    for r in per:
        assert all(e["protypo"] in P for e in r["eggrafa"])
        for v in itertools.product([False, True], repeat=len(r["erotiseis"])):
            a = {q[0]: b for q, b in zip(r["erotiseis"], v)}
            a["gnostos"] = a.get("gnostos", True) or a["syllipsi"]            # χωρίς ερώτηση, ο δράστης είναι πάντα γνωστός
            a["apodosi"] = a.get("apodosi", False) and a.get("katasxesi", False)     # αποδίδεται μόνο ό,τι κατασχέθηκε
            on = [e["protypo"] for e in r["eggrafa"] if not e.get("proairetiko") and isxyei(e["otan"], a)]
            yp = [y["titlos"] for y in r["ypenthymiseis"] if isxyei(y["otan"], a)]
            where = (r["adikima"], a, on)
            assert sum("diavivastiko" in k for k in on) == 1, where                         # διαβιβαστικό πάντα, ένα
            assert "vas" in on, where                                          # Β.Α.Σ. πάντα
            assert "reyma_astynomikos" in on or not a["syllipsi"], where      # σύλληψη: και κατάθεση του αστυνομικού
            assert ("dikaiomata" in on) == a["gnostos"] and any("Δικαιώματα" in y for y in yp) != a["gnostos"], where
            assert all((k in on) == a["syllipsi"] for k in ("deltio", "syllipsi", "apologia")), where
            xoris = r["adikima"] == "Ρευματοκλοπή" or r.get("xoris_pathonta")
            assert ("enimerosi" in on) != bool(xoris or r.get("xoris_enimerosi")), where
            assert any(k in on for k in ("enorki", "listeia_enorki", "apati_minysi", "endo_choris_orko", "reyma_astynomikos")), where      # πάντα μία κατάθεση
            assert ("katasxesi" in on) == a.get("katasxesi", False) and ("apodosi" in on) == a.get("apodosi", False), where
            if "arnisi" in a:
                assert ("Αποδείξεις αλκοτέστ" in yp) != a["arnisi"], where
                assert ("Έκθεση άρνησης αλκοτέστ" in yp) == a["arnisi"], where
            if r["arthro"].startswith("98 "):
                assert "akinitopoiisi" not in on, where
            n += 1
    return n


def main():
    folder = os.path.join(ERGASIA, "protypa")
    per = kanones.periptoseis()
    keys = list(dict.fromkeys(e["protypo"] for r in per for e in r["eggrafa"])) + [k for k, _, _ in kanones.DILOSEIS]
    P, raw = {}, {}
    for k in keys:
        path = os.path.join(folder, k + ".protypo")
        docx, js = pyli.diavase(path)
        found = [x for x in pyli.elegxe(docx, js) if x[2] != "ΠΡΟΣΟΧΗ"]
        if found:
            sys.exit(f"ΣΤΑΜΑΤΗΣΕ: προσωπικά στοιχεία στο {k}: {found[:5]}")
        z = zipfile.ZipFile(path)
        P[k], raw[k] = (json.loads(js), z.open("protypo.docx")), open(path, "rb").read()
    s = open(INDEX, encoding="utf-8").read()
    a = s.index("window.KATALOGOS = ") + len("window.KATALOGOS = ")
    cat, end = json.JSONDecoder().raw_decode(s, a)
    new = {f["id"] for f in kanones.PEDIA}
    pedia = [f for f in cat["pedia"] if f["id"] not in new] + kanones.PEDIA
    print(f"✔ κανόνες: {elegxe(per, pedia, P)} συνδυασμοί απαντήσεων, {len(keys)} πρότυπα")
    if "--elegxos" in sys.argv:
        return
    s = s[:a] + json.dumps({"pedia": pedia, "periptoseis": per}, ensure_ascii=False, indent=1).replace("</", "<\\/") + s[end:]
    xrisi = [[keys.index(e["protypo"]), e["id"], r["adikima"]] for r in per for e in r["eggrafa"]]
    import word_layout
    block = "window.ETOIMA = " + json.dumps([base64.b64encode(word_layout.template(raw[k])).decode() for k in keys]) + ";\nwindow.XRISI = " + json.dumps(xrisi, ensure_ascii=False) + ";\nwindow.DILOSEIS = " + json.dumps([[keys.index(k), i, c] for k, i, c in kanones.DILOSEIS], ensure_ascii=False) + ";"
    s, n = re.subn(r"window\.ETOIMA = \[.*?\];(?:\nwindow\.XRISI = \[.*?\]\];)?(?:\nwindow\.DILOSEIS = \[.*?\]\];)?", lambda m: block, s, count=1, flags=re.S)
    assert n == 1
    # Η σελίδα τρέχει μόνο κώδικα με εγκεκριμένο αποτύπωμα (Content-Security-Policy). Μετά από κάθε αλλαγή στο index.html πρέπει να ξανατρέχει αυτό.
    marks = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(x.encode()).digest()).decode() + "'" for x in re.findall(r"<script>(.*?)</script>", s, re.S))
    s, n = re.subn(r"(script-src )(?:'sha256-[^']+' ?)+", lambda m: m[1] + marks, s, count=1)
    assert n == 1
    open(INDEX, "w", encoding="utf-8", newline="\n").write(s)
    print(f"✔ index.html: {len(s.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
