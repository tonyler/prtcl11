"""Προτείνει για κάθε αδίκημα και είδος εγγράφου ποιο πρωτότυπο του αρχείου να γίνει πρότυπο.

Κριτήρια: υπόθεση από το 2025 και μετά, και το πιο «τυπικό» κείμενο, δηλαδή αυτό που μοιάζει
περισσότερο με τα υπόλοιπα του ίδιου είδους. Τα κείμενα βγαίνουν με LibreOffice σε ERGASIA/keimena.
Γράφει την αναφορά στο ERGASIA/epilogi.md και τις επιλογές στο ERGASIA/epilogi.json.

    python3 -I tools/epilogi.py
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archeio import ADIKIMATA, ARXEIO, ERGASIA, cases, date_of, eidos, label  # noqa: E402

APO = 2025
KOINA = {"dikaiomata", "syllipsi", "apologia", "deltio", "enimerosi", "apodosi", "katasxesi", "iatriko", "pol"}
KEIMENA = os.path.join(ERGASIA, "keimena")


def key_of(path):
    return hashlib.sha1(path.encode()).hexdigest()[:16]


def texts(paths):
    """Κείμενο κάθε εγγράφου, με μία κλήση LibreOffice για όσα δεν έχουν βγει ακόμα."""
    os.makedirs(KEIMENA, exist_ok=True)
    todo = [p for p in paths if not os.path.exists(os.path.join(KEIMENA, key_of(p) + ".txt"))]
    with tempfile.TemporaryDirectory(dir=ERGASIA) as tmp:
        for i in range(0, len(todo), 40):
            batch = []
            for p in todo[i:i + 40]:
                dst = os.path.join(tmp, key_of(p) + os.path.splitext(p)[1].lower())
                shutil.copyfile(p, dst)
                batch.append(dst)
            subprocess.run(["soffice", "--headless", "--convert-to", "txt:Text (encoded):UTF8", "--outdir", KEIMENA, *batch],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    out = {}
    for p in paths:
        f = os.path.join(KEIMENA, key_of(p) + ".txt")
        out[p] = open(f, encoding="utf-8", errors="replace").read() if os.path.exists(f) else ""
    return out


def words(t):
    return set(re.findall(r"[^\W\d_]{3,}", t.lower()))


def main():
    pool = {}  # (αδίκημα, είδος) -> [διαδρομές]
    for adik, folders in ADIKIMATA.items():
        for folder in folders:
            for dirpath, docs in cases(folder):
                for d in docs:
                    k = eidos(d)
                    p = os.path.join(dirpath, d)
                    if k and date_of(p).year >= APO:
                        pool.setdefault((adik, k), []).append(p)
    # Τα κοινά έγγραφα μπορούν να έρθουν από όλα τα αδικήματα, με προτίμηση στο ίδιο.
    for adik in ADIKIMATA:
        for k in KOINA:
            if pool.get((adik, k)):
                continue
            # Χωρίς δικό του: πρώτα από την κλοπή, το πιο γενικό αδίκημα, αλλιώς από όλα.
            pool[(adik, k)] = list(pool.get(("Κλοπή", k), [])) or [p for (a, kk), L in list(pool.items()) if kk == k and a != adik for p in L]

    T = texts(sorted({p for L in pool.values() for p in L}))
    choice, lines = {}, ["# Προτεινόμενα πρωτότυπα\n", f"Υποθέσεις από το {APO} και μετά. Ομοιότητα: πόσο μοιάζει το κείμενο με τα άλλα του ίδιου είδους (0–1).\n"]
    for adik in ADIKIMATA:
        lines.append(f"\n## {adik}\n")
        for (a, k), L in sorted(pool.items(), key=lambda x: x[0][1]):
            if a != adik:
                continue
            W = {p: words(T[p]) for p in L if T[p].strip()}
            if not W:
                continue
            def sim(p):
                o = [q for q in W if q != p]
                return sum(len(W[p] & W[q]) / max(1, len(W[p] | W[q])) for q in o) / max(1, len(o))
            ranked = sorted(W, key=lambda p: (round(sim(p), 2), date_of(p)), reverse=True)
            best = ranked[0]
            choice.setdefault(adik, {})[k] = best
            lines.append(f"\n**{label(k)}** ({len(W)} υποψήφια)\n")
            for p in ranked[:3]:
                lines.append(f"- {'✔ ' if p == best else ''}{os.path.relpath(p, ARXEIO)} · {date_of(p)} · ομοιότητα {sim(p):.2f} · {len(T[p].split())} λέξεις")
    os.makedirs(ERGASIA, exist_ok=True)
    open(os.path.join(ERGASIA, "epilogi.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(choice, open(os.path.join(ERGASIA, "epilogi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
