"""Τι χρειάζεται κάθε δικογραφία και ποια πεδία ζητούν τα έντυπα. Καμία προσωπική πληροφορία εδώ: μπαίνει στη δημόσια σελίδα."""

# Απαντήσεις που αλλάζουν τη λίστα. Το «!» σημαίνει όχι. Η σύλληψη σημαίνει πάντα και γνωστός δράστης.
EROTISEIS = {
    "syllipsi": "Έγινε σύλληψη;", "gnostos": "Είναι γνωστός ο δράστης;", "katasxesi": "Έγινε κατάσχεση;", "apodosi": "Έγινε απόδοση;",
    "travmatismos": "Υπάρχει τραυματισμός;", "tilefono": "Χρειάζονται στοιχεία από εταιρεία τηλεφωνίας;",
}
KOINES = ["syllipsi", "gnostos", "katasxesi", "apodosi", "travmatismos"]
# Πώς γράφεται κάθε έγγραφο στα συνημμένα: (ένα, πολλά)
ENORKI = ("Μία (1) Έκθεση Ένορκης Εξέτασης Μάρτυρα.", "Εκθέσεις Ένορκης Εξέτασης Μάρτυρα.")
SYN = {
    "syllipsi": ("Μία (1) Έκθεση Σύλληψης.", "Εκθέσεις Σύλληψης."), "apologia": ("Μία (1) Έκθεση Εξέτασης Κατηγορουμένου.", "Εκθέσεις Εξέτασης Κατηγορουμένου."),
    "deltio": ("Ένα (1) Δελτίο Στοιχείων Ταυτότητας Κατηγορουμένου.", "Δελτία Στοιχείων Ταυτότητας Κατηγορουμένου."),
    "dikaiomata": ("Μία (1) Απόδειξη Χορήγησης Εντύπου Δικαιωμάτων.", "Αποδείξεις Χορήγησης Εντύπου Δικαιωμάτων."),
    "katasxesi": ("Μία (1) Έκθεση Παράδοσης και Κατάσχεσης.", "Εκθέσεις Παράδοσης και Κατάσχεσης."), "apodosi": ("Μία (1) Έκθεση Απόδοσης Κατασχεθέντων.", "Εκθέσεις Απόδοσης Κατασχεθέντων."),
    "apati_minysi": ("Μία (1) Έκθεση Προφορικής Μήνυσης.", "Εκθέσεις Προφορικής Μήνυσης."),
    **{k: ENORKI for k in ("enorki", "astynomikos", "reyma_astynomikos", "apati_astynomikos", "listeia_enorki", "listeia_astynomikos")},
}
SYLLIPSI = [
    ("syllipsi", ["syllipsi"], "σε κάθε σύλληψη"), ("dikaiomata", ["gnostos"], "πάντα όταν υπάρχει ύποπτος"), ("apologia", ["syllipsi"], "σε κάθε σύλληψη"),
    ("deltio", ["syllipsi"], "πάντα σε σύλληψη"), ("katasxesi", ["katasxesi"], "επειδή έγινε κατάσχεση"), ("apodosi", ["apodosi"], "επειδή έγινε απόδοση"),
]
YP_KOINES = [
    dict(titlos="Δικαιώματα κατηγορουμένου και απόδειξη χορήγησης", otan=["!gnostos"], logos="όταν βρεθεί ύποπτος"),
    dict(titlos="Έγγραφο για ιατρικό πιστοποιητικό", otan=["travmatismos"], logos="επειδή υπάρχει τραυματισμός. Δεν υπάρχει ακόμα πρωτότυπο στην εφαρμογή, ετοίμασέ το χωριστά"),
]
ADIKIMATA = [
    dict(adikima="Κλοπή", lexeis="372 αφαίρεση κλέφτης", arthro="372", onoma="Κλοπή", gen="κλοπής", ait="κλοπή", erotiseis=KOINES, ypenthymiseis=YP_KOINES, eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"), ("enorki", [], "πάντα, από τον παθόντα"),
        ("astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"), ("reyma_astynomikos", ["syllipsi"], "από τον αστυνομικό που συνέλαβε"), *SYLLIPSI,
        ("enimerosi", [], "πάντα όταν υπάρχει παθών"), ("vas_syllipsi", ["syllipsi"], "πάντα"), ("vas_agnostos", ["!syllipsi"], "πάντα")]),
    dict(adikima="Ρευματοκλοπή", lexeis="372 κλοπή ρεύμα ρεύματος ηλεκτρικής ενέργειας ηλεκτρικό ΔΕΔΔΗΕ ΔΕΗ", arthro="372", onoma="Κλοπή Ηλεκτρικής Ενέργειας", gen="κλοπής ηλεκτρικής ενέργειας", ait="κλοπή ηλεκτρικής ενέργειας", erotiseis=KOINES, ypenthymiseis=YP_KOINES, eggrafa=[
        ("reyma_diavivastiko", ["syllipsi"], "πάντα"), ("diavivastiko_syllipsi", ["gnostos", "!syllipsi"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"),
        ("reyma_astynomikos", [], "πάντα, από τον αστυνομικό που διαπίστωσε την παράνομη σύνδεση"), *SYLLIPSI, ("reyma_vas", ["syllipsi"], "πάντα"), ("vas_agnostos", ["!syllipsi"], "πάντα")]),
    dict(adikima="Απάτη", lexeis="386 εξαπάτηση τηλεφωνική διαδικτυακή", arthro="386", onoma="Απάτη", gen="απάτης", ait="απάτη", erotiseis=KOINES + ["tilefono"], ypenthymiseis=YP_KOINES, eggrafa=[
        ("apati_diavivastiko", [], "πάντα"), ("apati_minysi", [], "πάντα, από τον παθόντα"), ("enorki", None, "προαιρετικό, αν ο παθών καταθέσει και ως μάρτυρας"),
        ("apati_astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"), ("reyma_astynomikos", ["syllipsi"], "από τον αστυνομικό που συνέλαβε"), ("apati_parochos", ["tilefono"], "για τα στοιχεία του αριθμού"), *SYLLIPSI,
        ("enimerosi", [], "πάντα όταν υπάρχει παθών"), ("vas_syllipsi", ["syllipsi"], "πάντα"), ("apati_vas", ["!syllipsi"], "πάντα")]),
    dict(adikima="Ληστεία", lexeis="380 ληστής", arthro="380", onoma="Ληστεία", gen="ληστείας", ait="ληστεία", erotiseis=KOINES, ypenthymiseis=YP_KOINES, eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("listeia_diavivastiko", ["!gnostos"], "πάντα"), ("listeia_enorki", [], "πάντα, από τον παθόντα"),
        ("listeia_astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"), ("reyma_astynomikos", ["syllipsi"], "από τον αστυνομικό που συνέλαβε"), *SYLLIPSI,
        ("enimerosi", [], "πάντα όταν υπάρχει παθών"), ("vas_syllipsi", ["syllipsi"], "πάντα"), ("vas_agnostos", ["!syllipsi"], "πάντα")]),
]


def f(i, label, group, type="text", reuse=True, exei=()):
    """exei: τα πεδία από τα οποία βγαίνει μόνο του. Αν ο χρήστης το γράψει, ισχύει ό,τι έγραψε."""
    return dict(id=i, label=label, type=type, group=group, required=False, reuse=reuse, **({"apo": list(exei)} if exei else {}))


def prosopo(r, end, group):
    birth = "birth_year" if r == "witness" else "birth_date"
    d = [f"{r}.{x}" for x in ("surname", "first_name", "father_name", "mother_name", birth, "birth_place", "address", "occupation", "id_number")]
    out = [f(f"{r}.gender", f"Φύλο (Α ή Θ) {end}", group, exei=[f"{r}.first_name"])]
    if r == "witness":
        out += [f("witness.birth_year", f"Έτος γέννησης {end}", group), f("witness.rank", f"Βαθμός (αν είναι αστυνομικός) {end}", group)]
    forms = {"on": "ονομαστική, χωρίς άρθρο", "o_on": "ονομαστική", "gen": "γενική", "ait": "αιτιατική"}
    out += [f(f"{r}.{k}", f"Πλήρη στοιχεία στην {t}: {end}".replace(": " + end, " " + end), group, exei=d + [f"{r}.gender"]) for k, t in forms.items()]
    return out


# Σταθερά της υπηρεσίας: μπαίνουν μόνα τους σε κάθε νέα υπόθεση. Για άλλη υπηρεσία αλλάζουν μόνο εδώ.
PANTA = {
    "service.name": "Α.Τ. Σικυωνίων", "service.department": "ΑΣΤΥΝ. ΤΜΗΜΑ ΣΙΚΥΩΝΙΩΝ", "service.directorate": "Δ/ΝΣΗ ΑΣΤΥΝ. ΚΟΡΙΝΘΙΑΣ",
    "service.court_gen": "Κορίνθου", "service.court_city": "Κόρινθο", "place.report_city": "Κιάτο",
}

Y, S, X, T = "υπηρεσία", "συντάκτης", "χρόνος", "τόπος"
PEDIA = [
    f("service.name", "Ονομασία υπηρεσίας", Y), f("service.department", "Τμήμα / Γραφείο", Y), f("place.report_city", "Τόπος σύνταξης (πόλη / περιοχή)", T),
    f("service.full", "Πλήρης ονομασία υπηρεσίας", Y, exei=["service.name"]), f("service.directorate", "Διεύθυνση στην επικεφαλίδα (π.χ. Δ/ΝΣΗ ΑΣΤΥΝ. ΝΟΜΟΥ)", Y),
    f("service.directorate_short", "Διεύθυνση, σύντομα (π.χ. Δ.Α. ΝΟΜΟΥ)", Y, exei=["service.directorate"]), f("service.phone", "Τηλέφωνο υπηρεσίας", Y), f("service.email", "Email υπηρεσίας", Y),
    f("service.court_gen", "Πόλη Πρωτοδικείου στη γενική (π.χ. Αθηνών)", Y), f("service.court_city", "Πόλη Εισαγγελίας στην αιτιατική (π.χ. Αθήνα)", Y),
    f("service.commander", "Διοικητής (ΕΠΩΝΥΜΟ Όνομα)", Y), f("service.commander_rank", "Βαθμός Διοικητή", Y),
    f("officer.gender", "Φύλο συντάκτη (Α ή Θ)", S, exei=["officer.first_name"]), f("officer2.gender", "Φύλο Β' ανακριτικού υπαλλήλου (Α ή Θ)", S, exei=["officer2.first_name"]),
    f("officer.on", "Συντάκτης στην υπογραφή", S, exei=["officer.surname", "officer.first_name"]), f("officer.short", "Συντάκτης στο «ΑΡΜΟΔΙΟΣ»", S, exei=["officer.rank", "officer.surname", "officer.first_name"]),
    f("officer.gen", "Συντάκτης στη γενική", S, exei=["officer.rank", "officer.surname", "officer.first_name", "officer.gender"]), f("officer.emou", "Συντάκτης μετά το «ενώπιον»", S, exei=["officer.gen"]),
    f("officer.ait", "Συντάκτης στην αιτιατική", S, exei=["officer.rank", "officer.surname", "officer.first_name"]),
    f("officer2.gen", "Β' ανακριτικός υπάλληλος στη γενική", S, exei=["officer2.rank", "officer2.surname", "officer2.first_name", "officer2.gender"]),
    f("time.doc_date", "Ημερομηνία του εγγράφου", X, "date", False, ["time.report_date"]), f("complaint.date", "Ημερομηνία καταγγελίας", X, "date", exei=["time.report_date"]),
    f("place.report_in", "Τόπος σύνταξης στην αρχή της έκθεσης", T, exei=["place.report_city"]), f("place.incident_in", "Τόπος συμβάντος μέσα στο κείμενο", T, exei=["place.incident_area", "place.incident_address"]),
    f("arrest.date", "Ημερομηνία σύλληψης", "σύλληψη", "date"), f("arrest.time", "Ώρα σύλληψης", "σύλληψη", "time"), f("arrest.place_in", "Τόπος σύλληψης μέσα στο κείμενο", "σύλληψη", exei=["place.incident_in"]),
    f("arrest.by", "Ποιος συνέλαβε, μέσα στο κείμενο", "σύλληψη", exei=["witness.rank", "witness.surname", "witness.first_name", "arrest.unit"]),
    f("arrest.who", "Ο αστυνομικός που συνέλαβε, στην ονομαστική", "σύλληψη", exei=["witness.rank", "witness.surname", "witness.first_name"]),
    f("arrest.unit", "Υπηρεσία που συνέλαβε, στη γενική (π.χ. της Ο.Π.Κ.Ε.)", "σύλληψη", exei=["*"]),
    f("offence.article", "Άρθρο Π.Κ.", "αδίκημα", exei=["*"]), f("offence.name", "Αδίκημα", "αδίκημα", exei=["*"]), f("offence.gen", "Αδίκημα στη γενική", "αδίκημα", exei=["*"]), f("offence.acc", "Αδίκημα στην αιτιατική", "αδίκημα", exei=["*"]),
    f("case.against_gen", "Σε βάρος ποιου είναι η δικογραφία, στη γενική", "δικογραφία", exei=["*"]), f("case.against_gen_bare", "Κατά ποιων είναι η δικογραφία, στη γενική", "δικογραφία", exei=["*"]),
    f("case.result", "Αποτέλεσμα ερευνών για τον παθόντα (συνεχίζει το «που καταγγείλατε την …, …»)", "δικογραφία", "textarea", exei=["*"]),
    f("case.attachments", "Συνημμένα, ένα σε κάθε γραμμή, χωρίς αρίθμηση", "δικογραφία", "textarea", exei=["*"]),
    *prosopo("complainant", "μηνυτή / παθόντα", "μηνυτής / παθών"), f("complainant.email", "Email μηνυτή / παθόντα", "μηνυτής / παθών"),
    f("complainant.pros", "Παραλήπτης στην ενημέρωση μηνυτή / παθόντα", "μηνυτής / παθών", exei=["complainant.surname", "complainant.first_name", "complainant.father_name"]),
    *prosopo("suspect", "κατηγορουμένου / δράστη", "κατηγορούμενος / δράστης"), f("suspect.doy", "Δ.Ο.Υ. στη γενική (π.χ. Αθηνών) κατηγορουμένου / δράστη", "κατηγορούμενος / δράστης"),
    f("suspect.doy_full", "Δ.Ο.Υ. μέσα στο κείμενο κατηγορουμένου / δράστη", "κατηγορούμενος / δράστης", exei=["suspect.doy"]),
    *prosopo("witness", "μάρτυρα", "μάρτυρας"),
    # Ο μάρτυρας των εντύπων είναι πάντα αστυνομικός: σε σύλληψη, ο ίδιος που συνέλαβε
    f("witness.occupation", "Επάγγελμα μάρτυρα", "μάρτυρας", exei=["*"]),
    f("suspect.marital", "Οικογενειακή κατάσταση (π.χ. άγαμος) κατηγορουμένου / δράστη", "κατηγορούμενος / δράστης"), f("suspect.email", "Email κατηγορουμένου / δράστη", "κατηγορούμενος / δράστης"),
    f("suspect.loipa", "Οικογενειακή κατάσταση, Α.Φ.Μ., email και κινητό κατηγορουμένου / δράστη", "κατηγορούμενος / δράστης", exei=["suspect.marital", "suspect.afm", "suspect.email", "suspect.phone"]),
    # Η ιστορία γράφεται μία φορά και κάθε έντυπο την πιάνει από τη δική του αρχή
    f("case.dioti", "Τι έκανε ο δράστης (ξεκίνα από το ρήμα, π.χ. αφαίρεσε από την οικία … ή κατελήφθη να …)", "δικογραφία", "textarea"),
    f("case.egine", "Τι έγινε (π.χ. άγνωστος δράστης εισήλθε στην οικία … και αφαίρεσε …)", "δικογραφία", "textarea"),
    f("case.ti_diavivastiko", "Τι έγινε, στο διαβιβαστικό", "δικογραφία", exei=["case.dioti"]), f("case.ti_vas", "Τι έγινε, στο σήμα ΒΑΣ", "δικογραφία", exei=["case.dioti"]),
    f("case.ti_syllipsi", "Λόγος σύλληψης", "δικογραφία", exei=["case.dioti"]), f("case.ti_apologia", "Πράξη που αποδίδεται", "δικογραφία", exei=["case.dioti"]),
]

for _x in PEDIA:
    if _x["id"] in PANTA:
        _x.update(apo=["*"], panta=PANTA[_x["id"]])


def periptoseis():
    out = []
    for a in ADIKIMATA:
        docs = [dict(id=a["adikima"] + "/" + k, protypo=k, otan=o or [], logos=l, **({"proairetiko": True} if o is None else {}), **({"syn": SYN[k]} if k in SYN else {})) for k, o, l in a["eggrafa"]]
        out.append({**a, "eggrafa": docs, "erotiseis": [[e, EROTISEIS[e]] for e in a["erotiseis"]]})
    return out
