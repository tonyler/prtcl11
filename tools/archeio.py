"""Κοινά για τα εργαλεία: διάβασμα του αρχείου υποθέσεων και αναγνώριση είδους εγγράφου από το όνομα αρχείου.

Το αρχείο (../protocol) δεν αλλάζει ποτέ: τα εργαλεία μόνο διαβάζουν από εκεί.
"""
import datetime
import os
import re
import unicodedata

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARXEIO = os.environ.get("PROTOCOL", os.path.join(_ROOT, "protocol"))
ERGASIA = os.environ.get("ERGASIA", os.path.join(_ROOT, "ergasia"))

ADIKIMATA = {
    "Κλοπή": ["ΚΛΟΠΕΣ"],
    "Ρευματοκλοπή": ["ΚΛΟΠΗ ΡΕΥΜΑΤΟΣ"],
    "Απάτη": ["ΑΠΑΤΕΣ"],
    "Ληστεία": ["ΛΗΣΤΕΙΑ"],
}


def norm(name):
    """Όνομα αρχείου χωρίς κατάληξη, τόνους, αριθμούς και σημεία στίξης, σε κεφαλαία."""
    s = os.path.splitext(name)[0]
    s = unicodedata.normalize("NFD", s.upper())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[\d.()_,&'-]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def is_word(f):
    return f.lower().endswith((".doc", ".docx")) and not f.startswith(("~", "."))


def cases(folder):
    """Φάκελοι μέσα σε φάκελο αδικήματος που έχουν έγγραφα Word: ένας ανά υπόθεση."""
    top = os.path.join(ARXEIO, folder)
    out = []
    for dirpath, _, files in os.walk(top):
        docs = sorted(f for f in files if is_word(f))
        if dirpath != top and docs:
            out.append((dirpath, docs))
    return out


# Πρώτος κανόνας που ταιριάζει κερδίζει.
EIDI = [
    ("dikaiomata", "Δικαιώματα υπόπτου/κατηγορουμένου", r"ΔΙΚΑΙΩΜΑΤ"),
    ("syllipsi", "Έκθεση σύλληψης", r"ΣΥΛΛΗΨ"),
    ("apologia", "Έκθεση εξέτασης κατηγορουμένου", r"ΚΑΤΗΓΟΡΟΥΜΕΝ|ΑΠΟΛΟΓΙ|ΕΞΗΓΗΣΕΙΣ|ΥΠΟΠΤΟΥ"),
    ("deltio", "Δελτίο στοιχείων ταυτότητας", r"ΔΕΛΤΙΟ ΣΤΟΙΧ"),
    ("diavivastiko", "Διαβιβαστικό", r"ΔΙΑΒΙ"),
    ("enimerosi", "Ενημέρωση παθόντα", r"ΕΝΗΜΕΡΩΣΗ ΠΑΘ|ΕΝΗΜΕΡΩΣΗ ΘΥΜ"),
    ("minysi", "Έκθεση προφορικής μήνυσης/έγκλησης", r"ΠΡΟΦΟΡΙΚ|ΕΓΚΛΗΣ|ΜΗΝΥΣ"),
    ("astynomikos", "Κατάθεση αστυνομικού", r"(ΚΑΤΑΘΕΣΗ|ΜΑΡΤΥΡΑ|ΕΝΟΡΚ).*ΑΣΤΥΝΟΜΙΚ|^ΑΣΤΥΝΟΜΙΚΟΣ$"),
    ("enorki", "Ένορκη κατάθεση μάρτυρα/παθόντα", r"ΕΝΟΡΚ|ΜΑΡΤΥΡ|ΚΑΤΑΘΕΣ"),
    ("apodosi", "Έκθεση απόδοσης", r"ΑΠΟΔΟΣ"),
    ("katasxesi", "Έκθεση παράδοσης-κατάσχεσης", r"ΚΑΤΑΣΧΕ|ΚΑΤΣΧΕ"),
    ("pol", "Σήμα/εγγραφή ΒΑΣ-POL", r"\bΒΑΣ\b|\bBAS\b|\bPOL\b|ΠΟΛ$|ΕΓΓΡΑΦΗ ΠΟΛ"),
    ("simansi", "Σήμα σήμανσης", r"ΣΗΜΑΝΣ"),
    ("sima_alla", "Σήμα (λοιπά)", r"ΣΗΜΑ"),
    ("parochoi", "Έγγραφο σε πάροχο τηλεφωνίας", r"ΑΠΟΡΡΗΤ|VODAFONE|COSMOTE|WIND|NOVA"),
    ("trapeza", "Έγγραφο σε τράπεζα", r"ΤΡΑΠΕΖ|EFG|ΠΕΙΡΑΙΩΣ|ALPHA|EUROBANK"),
    ("iatriko", "Έγγραφο για ιατρικό πιστοποιητικό", r"ΠΙΣΤΟΠΟΙΗΤ|ΙΑΤΡ|ΝΟΣΗΛΕΙ"),
]


def eidos(name):
    n = norm(name)
    for key, _, rx in EIDI:
        if re.search(rx, n):
            return key
    return None


def label(key):
    return next(l for k, l, _ in EIDI if k == key)


_DATE = re.compile(r"(\d{1,2})[-.](\d{1,2})[-.](20\d\d)")


def date_of(path):
    """Ημερομηνία της υπόθεσης από το όνομα του φακέλου (π.χ. «... 29-4-2024»), αλλιώς η τελευταία αλλαγή του αρχείου."""
    for part in reversed(path.split(os.sep)):
        m = _DATE.search(part)
        if m:
            try:
                return datetime.date(int(m[3]), int(m[2]), int(m[1]))
            except ValueError:
                pass
    return datetime.date.fromtimestamp(os.path.getmtime(path))
