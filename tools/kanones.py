"""Τι χρειάζεται κάθε δικογραφία και ποια πεδία ζητούν τα έντυπα. Καμία προσωπική πληροφορία εδώ: μπαίνει στη δημόσια σελίδα."""

# Απαντήσεις που αλλάζουν τη λίστα. Το «!» σημαίνει όχι. Η σύλληψη σημαίνει πάντα και γνωστός δράστης.
EROTISEIS = {
    "syllipsi": "Έγινε σύλληψη;", "gnostos": "Είναι γνωστός ο δράστης;", "katasxesi": "Έγινε κατάσχεση;", "apodosi": "Έγινε απόδοση;",
    "travmatismos": "Υπάρχει τραυματισμός;", "erevna": "Έγινε σωματική έρευνα;", "anilikos": "Υπάρχει ανήλικο θύμα ή μάρτυρας;", "atyxima": "Έγινε τροχαίο ατύχημα;", "arnisi": "Αρνήθηκε το αλκοτέστ;", "tilefono": "Χρειάζονται στοιχεία από εταιρεία τηλεφωνίας;",
}
# Τι σημαίνει το «ναι». Τι προσθέτει στη δικογραφία το δείχνει ζωντανά η λίστα δίπλα στις ερωτήσεις.
EPEXIGISI = {
    "syllipsi": "Ο δράστης πιάστηκε.", "gnostos": "Ξέρουμε ποιος είναι, αλλά δεν πιάστηκε.", "katasxesi": "Κρατήσαμε αντικείμενα, π.χ. κλοπιμαία, εργαλεία, όπλο.",
    "apodosi": "Τα κατασχεθέντα δόθηκαν πίσω στον ιδιοκτήτη.", "travmatismos": "Χτύπησε ο παθών, έστω και ελαφρά.", "tilefono": "Θέλουμε να μάθουμε σε ποιον ανήκει ένας αριθμός.",
    "erevna": "Ψάξαμε πάνω στον δράστη, ακόμα κι αν δεν βρέθηκε τίποτα.", "anilikos": "Δεν προσθέτει έγγραφο, μόνο υπενθύμιση για την κατάθεση.",
    "atyxima": "Δεν προσθέτει έγγραφο, μόνο υπενθύμιση για αυτοψία και αίμα.", "arnisi": "Δεν προσθέτει έγγραφο, μόνο υπενθύμιση για την έκθεση άρνησης.",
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
    "endo_choris_orko": ("Μία (1) Έκθεση Εξέτασης Μάρτυρα χωρίς Όρκο.", "Εκθέσεις Εξέτασης Μάρτυρα χωρίς Όρκο."), "nark_gnostopoiisi": ("Μία (1) Έκθεση Γνωστοποίησης Ναρκωτικών Ουσιών.", "Εκθέσεις Γνωστοποίησης Ναρκωτικών Ουσιών."),
    "somatiki_erevna": ("Μία (1) Έκθεση Σωματικής Έρευνας.", "Εκθέσεις Σωματικής Έρευνας."), "akinitopoiisi": ("Μία (1) Έκθεση Ακινητοποίησης Οχήματος.", "Εκθέσεις Ακινητοποίησης Οχήματος."),
    **{k: ENORKI for k in ("enorki", "astynomikos", "reyma_astynomikos", "apati_astynomikos", "listeia_enorki", "listeia_astynomikos")},
}
# ---- Κοινά έντυπα, διαφορετικές φράσεις ----
# Το διαβιβαστικό (ένα με γνωστό, ένα με άγνωστο δράστη) και το Β.Α.Σ. (ένα) είναι ίδια για όλα τα αδικήματα. Ό,τι αλλάζει είναι μόνο εδώ.
# Κάθε φράση: γραμμές (πότε μπαίνει, κείμενο). {πεδίο|μορφή} παίρνει την τιμή της υπόθεσης. {πεδίο?} είναι προαιρετικό: όσο είναι κενό, η γραμμή του λείπει από το Word.
# Πότε: οι απαντήσεις (syllipsi, gnostos, ...), οι σημαίες του αδικήματος πιο κάτω, και polloi = πάνω από ένας κατηγορούμενος. «!» σημαίνει όχι.
FRASEIS = {
    "arxi": [(["sxet"], "ΣΧΕΤ: {case.sxet?}\n      "), ([], "Υποβάλλεται")],
    "sylifthi": [
        (["syllipsi", "!polloi"], ", {fylo:suspect:ο οποίος|η οποία} συνελήφθη την {arrest.date|d-m-yyyy} και περί ώρα {arrest.time|HH:MM}’ {arrest.place_in}"),
        (["syllipsi", "polloi"], ", οι οποίοι συνελήφθησαν την {arrest.date|d-m-yyyy} και περί ώρα {arrest.time|HH:MM}’ {arrest.place_in}")],
    "praxi": [([], "»"), (["!syllipsi"], ", πράξη που έλαβε χώρα {case.pote} {place.incident_in}"), (["!syllipsi", "pathon"], ", σε βάρος {complainant.gen}"), ([], ".")],
    "ti": [([], "{case.ti_diavivastiko}"), (["syllipsi"], "\n     {case.entoli?}")],
    "egine": [
        ([], "{case.egine}"), (["energeies"], "\n       {case.energeies?}"),
        (["prospatheies"], "\n       Σχετικά αναφέρεται ότι οι μέχρι σήμερα προσπάθειες της Υπηρεσίας μας, για {case.prospatheia}, δεν οδήγησαν σε θετικά αποτελέσματα."
                           "\n       Οι προσπάθειες μας θα συνεχισθούν και σε θετική περίπτωση θα επανέλθουμε με νεότερη αναφορά μας.")],
    "koinopoiisi": [(["koinopoiisi"], "\n\nΚΟΙΝΟΠΟΙΕΙΤΑΙ:\n{case.koinopoiisi?}")],
    "vas_ti": [
        (["syllipsi"], "Σήμερα ({arrest.date|d-m-yyyy}) και περί ώρα {arrest.time|HH:MM}’ {arrest.place_in}, "),
        (["syllipsi", "!polloi"], "συνελήφθη"), (["syllipsi", "polloi"], "συνελήφθησαν"),
        (["syllipsi"], " από αστυνομικούς {arrest.unit} {suspect.o_on}"),
        (["syllipsi", "pathon", "egklisi"], ", κατόπιν έγκλησης {complainant.gen}"), (["syllipsi", "pathon", "!egklisi"], ", κατόπιν καταγγελίας {complainant.gen}"),
        (["syllipsi"], ", διότι {case.ti_apologia}."),
        (["!syllipsi", "gnostos", "!pathon"], "Αναφέρεται ότι από την Υπηρεσία μας σχηματίσθηκε δικογραφία σε βάρος {suspect.gen}, διότι {case.pote} {place.incident_in} {case.ti_apologia}."),
        (["!syllipsi", "pathon"], "Προσήλθε σήμερα ({time.report_date|d-m-yyyy}) στην Υπηρεσία μας {complainant.o_on} και "),
        (["!syllipsi", "pathon", "egklisi"], "υπέβαλε έγκληση "), (["!syllipsi", "pathon", "!egklisi"], "κατήγγειλε "), (["!syllipsi", "pathon", "!egklisi", "orkos"], "ενόρκως "),
        (["!syllipsi", "gnostos", "pathon", "egklisi"], "σε βάρος {suspect.gen}, διότι {case.pote} {place.incident_in} {case.ti_apologia}."),
        (["!syllipsi", "gnostos", "pathon", "!egklisi"], "ότι {case.pote} {place.incident_in} {suspect.o_on} {case.ti_apologia}."),
        (["!gnostos", "pathon", "egklisi"], "κατ’ αγνώστου δράστη, διότι {case.pote} {place.incident_in} {case.egine}"),
        (["!gnostos", "pathon", "!egklisi"], "ότι {case.pote} {place.incident_in} {case.egine}"),
        (["!gnostos", "!pathon"], "Αναφέρεται ότι {case.pote} {place.incident_in} {case.egine} Σχηματίσθηκε δικογραφία κατ’ αγνώστου δράστη."),
        (["!syllipsi"], "\n{case.energeies?}")],
    "vas_poreia": [
        (["syllipsi", "!polloi"], "Δράστης μετά της σε βάρος {fylo:suspect:του|της} σχηματισθείσας δικογραφίας θα αποσταλεί αρμοδίως. "),
        (["syllipsi", "polloi"], "Δράστες μετά της σε βάρος τους σχηματισθείσας δικογραφίας θα αποσταλούν αρμοδίως. "),
        (["!syllipsi"], "Σχηματισθείσα δικογραφία θα υποβληθεί αρμοδίως στον κ. Εισαγγελέα Πρωτοδικών {service.court_gen}. ")],
}
# Σημαίες και λέξεις κάθε αδικήματος. Όποιο δεν είναι εδώ έχει τα ΚΟΙΝΑ. Το pathon και το orkos (κατάθεση με όρκο) βγαίνουν από τα έγγραφά του, το egklisi από το αν διώκεται μόνο με έγκληση (EGKLISI).
KOINES_SIMAIES = ["prospatheies"]
DIAFORES = {
    "Απάτη": dict(simaies=["sxet", "koinopoiisi"]),                # οι απάτες του αρχείου δεν γράφουν ποτέ τις «προσπάθειες»
    "Ληστεία": dict(simaies=["prospatheies", "energeies"], kata="αγνώστων δραστών", prospatheia="την ανακάλυψη των δραστών και την ανεύρεση - απόδοση των αφαιρεθέντων"),
}
SIMAIES = {"prospatheies", "energeies", "sxet", "koinopoiisi", "pathon", "egklisi", "orkos", "polloi"}
# Χαρτιά εκτός εφαρμογής: η γραμμή που γράφει στο διαβιβαστικό το «Το έχω» της υπενθύμισης. Διατυπώσεις από τα διαβιβαστικά του αρχείου.
AUTOPSIA = ["Μία (1) Έκθεση Αυτοψίας Τροχαίου Ατυχήματος.", "Ένα (1) Πρόχειρο Σχεδιάγραμμα Τόπου Τροχαίου Ατυχήματος."]
YP_SYN = {
    "Ιατρικό πιστοποιητικό": ["Ένα (1) Ιατρικό Πιστοποιητικό."], "Ιατρική βεβαίωση αστυνομικού": ["Ένα (1) Ιατρικό Πιστοποιητικό."],
    "Ιατροδικαστική εξέταση": ["Μία (1) Ιατροδικαστική Έκθεση."], "Παράβολο έγκλησης": ["Ένα (1) Παράβολο Δημοσίου."],
    "Απάντηση της εταιρείας τηλεφωνίας": ["Ένα (1) Έγγραφο Εταιρείας Κινητής Τηλεφωνίας."],
    "Φωτογραφίες ή έκθεση αυτοψίας της ζημιάς": ["Φωτογραφίες μετά της Έκθεσης Εγχείρισης αυτών."], "Αντίγραφο της δικαστικής απόφασης": ["Φ/φο Δικαστικής Απόφασης."],
    "Έκθεση ζύγισης": ["Μία (1) Έκθεση Ζύγισης."], "Αποστολή δείγματος στο εργαστήριο": ["Φ/φο Εγγράφου Αποστολής Δείγματος στη Χημική Υπηρεσία."],
    "Έκθεση έρευνας οχήματος ή κατοικίας": ["Μία (1) Έκθεση Έρευνας και Κατάσχεσης."], "Αποστολή όπλου στα εγκληματολογικά εργαστήρια": ["Φ/φο Εγγράφου Αποστολής Όπλου στη Δ.Ε.Ε."],
    "Αποδείξεις αλκοτέστ": ["Δύο (2) Ταινίες Καταγραφής Μέθης."], "Έκθεση άρνησης αλκοτέστ": ["Μία (1) Έκθεση Άρνησης Αλκοτέστ."],
    "Αφαίρεση άδειας οδήγησης και πινακίδων": ["Φ/φο Πράξης Βεβαίωσης Παράβασης."], "Λήψη και αποστολή αίματος": ["Μία (1) Έκθεση Εξέτασης Αίματος."],
    "Έκθεση αυτοψίας τροχαίου": AUTOPSIA, "Έκθεση αυτοψίας και πρόχειρο σχεδιάγραμμα": AUTOPSIA, "Αλκοτέστ σε όλους τους οδηγούς": ["Ταινίες Καταγραφής Τεστ Εκπνοής Οδηγών."],
    "Δήλωση παθόντα αν θέλει δίωξη του οδηγού": ["Μία (1) Δήλωση Παθόντα."], "Διορισμός πραγματογνώμονα": ["Μία (1) Έκθεση Διορισμού Πραγματογνώμονα.", "Μία (1) Έκθεση Ορκοδοσίας Πραγματογνώμονα."],
    "Έκθεση παράδοσης και κατάσχεσης του χαρτονομίσματος": ["Μία (1) Έκθεση Παράδοσης και Κατάσχεσης Χαρτονομίσματος."], "Αποστολή στα εγκληματολογικά εργαστήρια (Δ.Ε.Ε.)": ["Φ/φο Εγγράφου Αποστολής στη Δ.Ε.Ε."],
}
SYLLIPSI = [
    ("syllipsi", ["syllipsi"], "σε κάθε σύλληψη"), ("dikaiomata", ["gnostos"], "πάντα όταν υπάρχει ύποπτος"), ("apologia", ["syllipsi"], "σε κάθε σύλληψη"),
    ("deltio", ["syllipsi"], "πάντα σε σύλληψη"), ("katasxesi", ["katasxesi"], "επειδή έγινε κατάσχεση"), ("apodosi", ["apodosi"], "επειδή έγινε απόδοση"),
]
YP_DIKAIOMATA = dict(titlos="Δικαιώματα κατηγορουμένου και απόδειξη χορήγησης", otan=["!gnostos"], logos="όταν βρεθεί ύποπτος")
YP_EISAGGELEAS = dict(titlos="Ενημέρωση Εισαγγελέα για τη σύλληψη", otan=["syllipsi"], logos="το αργότερο σε 12 ώρες· προσαγωγή μέσα σε 24 ώρες από τη σύλληψη (άρθρο 279 Κ.Π.Δ.)")
YP_KOINES = [YP_DIKAIOMATA, YP_EISAGGELEAS]
IATRIKI = ("iatriki", ["travmatismos"], "επειδή υπάρχει τραυματισμός")
ADIKIMATA = [
    dict(adikima="Κλοπή", lexeis="372 αφαίρεση κλέφτης", arthro="372 Π.Κ.", onoma="Κλοπή", gen="κλοπής", ait="κλοπή", erotiseis=KOINES, ypenthymiseis=YP_KOINES, eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"), ("enorki", [], "πάντα, από τον παθόντα"),
        ("astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"), ("reyma_astynomikos", ["syllipsi"], "από τον αστυνομικό που συνέλαβε"), *SYLLIPSI, IATRIKI,
        ("enimerosi", [], "πάντα όταν υπάρχει παθών"), ("vas", [], "πάντα")]),
    dict(adikima="Ρευματοκλοπή", lexeis="372 κλοπή ρεύμα ρεύματος ηλεκτρικής ενέργειας ηλεκτρικό ΔΕΔΔΗΕ ΔΕΗ", arthro="372 Π.Κ.", onoma="Κλοπή Ηλεκτρικής Ενέργειας", gen="κλοπής ηλεκτρικής ενέργειας", ait="κλοπή ηλεκτρικής ενέργειας", erotiseis=["syllipsi", "gnostos", "katasxesi"], ypenthymiseis=YP_KOINES, eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"),
        ("reyma_astynomikos", [], "πάντα, από τον αστυνομικό που διαπίστωσε την παράνομη σύνδεση"), *[x for x in SYLLIPSI if x[0] != "apodosi"], ("vas", [], "πάντα")]),
    dict(adikima="Απάτη", lexeis="386 εξαπάτηση τηλεφωνική διαδικτυακή", arthro="386 Π.Κ.", onoma="Απάτη", gen="απάτης", ait="απάτη", erotiseis=KOINES + ["tilefono"], ypenthymiseis=YP_KOINES, eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"), ("apati_minysi", [], "πάντα, από τον παθόντα"), ("enorki", None, "προαιρετικό, αν ο παθών καταθέσει και ως μάρτυρας"),
        ("apati_astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"), ("reyma_astynomikos", ["syllipsi"], "από τον αστυνομικό που συνέλαβε"), ("apati_parochos", ["tilefono"], "για τα στοιχεία του αριθμού"), *SYLLIPSI, IATRIKI,
        ("enimerosi", [], "πάντα όταν υπάρχει παθών"), ("vas", [], "πάντα")]),
    dict(adikima="Ληστεία", lexeis="380 ληστής", arthro="380 Π.Κ.", onoma="Ληστεία", gen="ληστείας", ait="ληστεία", erotiseis=KOINES, ypenthymiseis=YP_KOINES, eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"), ("listeia_enorki", [], "πάντα, από τον παθόντα"),
        ("listeia_astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"), ("reyma_astynomikos", ["syllipsi"], "από τον αστυνομικό που συνέλαβε"), *SYLLIPSI, IATRIKI,
        ("enimerosi", [], "πάντα όταν υπάρχει παθών"), ("vas", [], "πάντα")]),
]

# ---- Αδικήματα που στήθηκαν από την έρευνα του Δεκεμβρίου 2026: νόμος, έντυπα Σειράς Δ και οι υποθέσεις του αρχείου ----
def yp(titlos, logos, *otan):
    return dict(titlos=titlos, otan=list(otan), logos=logos)


XORISTA = "Δεν υπάρχει έτοιμο έντυπο στην εφαρμογή, ετοίμασέ το χωριστά"
KSEROUME = [y for y in YP_KOINES if y is not YP_DIKAIOMATA]                  # ο δράστης είναι πάντα γνωστός
SYL_KSEROUME = [(k, [] if k == "dikaiomata" else o, l) for k, o, l in SYLLIPSI if k != "apodosi"]
ASTYN_SYL = ("reyma_astynomikos", ["syllipsi"], "από τον αστυνομικό που συνέλαβε")
EGKLISI = [yp("Η έγκληση πριν από τη σύλληψη", "διώκεται μόνο με έγκληση: ο παθών την υποβάλλει πρώτα, έστω και προφορικά (άρθρο 275 παρ. 2 Κ.Π.Δ.)", "syllipsi"),
           yp("Παράβολο έγκλησης", "έλεγξε αν οφείλεται και επισύναψε την απόδειξη")]


def me_egklisi(adikima, lexeis, arthro, onoma, gen, ait, extra=(), yp_extra=(), egklisi=True, erotiseis=("syllipsi", "gnostos", "katasxesi", "travmatismos")):
    """Αδίκημα με παθόντα: έκθεση προφορικής μήνυσης και ό,τι έχει κάθε υπόθεση με παθόντα."""
    return dict(adikima=adikima, lexeis=lexeis, arthro=arthro, onoma=onoma, gen=gen, ait=ait, erotiseis=list(erotiseis), ypenthymiseis=YP_KOINES + (EGKLISI if egklisi else []) + list(yp_extra), eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"), ("apati_minysi", [], "πάντα, από τον παθόντα"),
        ("enorki", None, "προαιρετικό, αν ο παθών ή άλλος μάρτυρας καταθέσει χωριστά"), ASTYN_SYL, ("apati_astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"),
        *[x for x in SYLLIPSI if x[0] != "apodosi"], *([IATRIKI] if "travmatismos" in erotiseis else []), *extra,
        ("enimerosi", [], "πάντα όταν υπάρχει παθών"), ("vas", [], "πάντα")])


def xoris_pathonta(adikima, lexeis, arthro, onoma, gen, ait, erotiseis, extra=(), yp_extra=()):
    """Αδίκημα που το διαπιστώνει ο αστυνομικός, χωρίς παθόντα και με γνωστό δράστη."""
    return dict(adikima=adikima, lexeis=lexeis, arthro=arthro, onoma=onoma, gen=gen, ait=ait, erotiseis=erotiseis, xoris_pathonta=True, eggrafa=[
        ("diavivastiko_syllipsi", [], "πάντα"), ("reyma_astynomikos", [], "πάντα, από τον αστυνομικό που το διαπίστωσε ή συνέλαβε"), *[x for x in SYL_KSEROUME if x[0] != "katasxesi" or "katasxesi" in erotiseis], *extra,
        ("vas", [], "πάντα")],
        ypenthymiseis=KSEROUME + list(yp_extra))


def endo(adikima, lexeis, arthro, onoma, gen, ait):
    return dict(adikima=adikima, lexeis="3500 ενδοοικογενειακή οικογένεια σύζυγος σύντροφος κακοποίηση " + lexeis, arthro=arthro, onoma=onoma, gen=gen, ait=ait, xoris_enimerosi=True,
        erotiseis=["syllipsi", "katasxesi", "travmatismos", "anilikos"], eggrafa=[
            ("diavivastiko_syllipsi", [], "πάντα"), ("endo_choris_orko", [], "πάντα: τα μέλη της οικογένειας εξετάζονται χωρίς όρκο (άρθρο 19 Ν. 3500/2006)"),
            ("enorki", None, "προαιρετικό, για μάρτυρα εκτός οικογένειας, π.χ. γείτονα"), ASTYN_SYL, *SYL_KSEROUME, IATRIKI, ("vas", [], "πάντα")],
        ypenthymiseis=KSEROUME + [
            yp("Ενημέρωση θύματος και φορέων στήριξης", "αμέσως και χωρίς να το ζητήσει το θύμα (άρθρο 21 Ν. 3500/2006, όπως ισχύει με τον Ν. 5090/2024). " + XORISTA),
            yp("Ασφαλής μεταφορά και παραμονή του θύματος", "χωρίς να βρίσκεται στον ίδιο χώρο με τον δράστη (εγκύκλιος Εισαγγελίας Αρείου Πάγου 6/2024)"),
            yp("Καμία κοινοποίηση ονομάτων ή διευθύνσεων", "απαγορεύεται η ανακοίνωση στοιχείων θύματος και δράστη (άρθρο 20 Ν. 3500/2006)"),
            yp("Όπλα του δράστη", "έλεγξε αν κατέχει όπλα ή άδεια και ενημέρωσε τον Εισαγγελέα"),
            yp("Κατάθεση ανηλίκου", "ρώτησε πρώτα τον Εισαγγελέα: για τα ανήλικα θύματα του άρθρου 227 Κ.Π.Δ. χρειάζεται παιδοψυχολόγος ή παιδοψυχίατρος και καταγραφή", "anilikos")])


NARK = dict(erotiseis=["syllipsi", "katasxesi", "erevna"], extra=[("nark_gnostopoiisi", ["katasxesi"], "σε κάθε κατάσχεση ναρκωτικών"), ("somatiki_erevna", ["erevna"], "επειδή έγινε σωματική έρευνα")], yp_extra=[
    yp("Έκθεση ζύγισης", "για την ποσότητα που κατασχέθηκε. " + XORISTA, "katasxesi"), yp("Αποστολή δείγματος στο εργαστήριο", "για τη χημική ανάλυση της ουσίας. " + XORISTA, "katasxesi"),
    yp("Έκθεση έρευνας οχήματος ή κατοικίας", "μόνο αν έγινε τέτοια έρευνα. " + XORISTA)])
OPLA = dict(erotiseis=["syllipsi", "katasxesi", "erevna"], extra=[("somatiki_erevna", ["erevna"], "επειδή έγινε σωματική έρευνα")], yp_extra=[
    yp("Έλεγχος αν είναι πλημμέλημα ή κακούργημα", "ο Ν. 5256/2025 άλλαξε τον Ν. 2168/1993 από 8-12-2025. Δες το ισχύον κείμενο πριν γράψεις την κατηγορία"),
    yp("Αποστολή όπλου στα εγκληματολογικά εργαστήρια", "αν κατασχέθηκε πυροβόλο. " + XORISTA, "katasxesi"), yp("Έλεγχος άδειας όπλου", "αν ο δράστης έχει άδεια κατοχής ή οπλοφορίας")])
OXIMA = ("akinitopoiisi", [], "πάντα, για το όχημα που οδηγούσε")
TEST = yp("Αποδείξεις αλκοτέστ", "οι δύο ταινίες της συσκευής, με τις ώρες των μετρήσεων, στα συνημμένα")
ADIKIMATA += [
    endo("Ενδοοικογενειακή βία", "σωματική βλάβη ξυλοδαρμός 308", "6 Ν. 3500/2006", "Ενδοοικογενειακή Σωματική Βλάβη", "ενδοοικογενειακής σωματικής βλάβης", "ενδοοικογενειακή σωματική βλάβη"),
    endo("Ενδοοικογενειακή απειλή", "παράνομη βία καταδίωξη 333 stalking", "7 Ν. 3500/2006", "Ενδοοικογενειακή Απειλή", "ενδοοικογενειακής απειλής", "ενδοοικογενειακή απειλή"),
    xoris_pathonta("Ναρκωτικά για δική του χρήση", "4139 χρήση κατοχή κάνναβη χασίς κοκαΐνη ηρωίνη", "29 Ν. 4139/2013", "Περί Εξαρτησιογόνων Ουσιών", "κατοχής ναρκωτικών για χρήση", "κατοχή ναρκωτικών για χρήση", **NARK),
    xoris_pathonta("Διακίνηση ναρκωτικών", "4139 πώληση εμπορία καλλιέργεια κάνναβη κοκαΐνη ηρωίνη", "20 Ν. 4139/2013", "Περί Εξαρτησιογόνων Ουσιών", "διακίνησης ναρκωτικών", "διακίνηση ναρκωτικών", **NARK),
    xoris_pathonta("Οδήγηση υπό την επήρεια αλκοόλ", "5209 ΚΟΚ μέθη αλκοτέστ οινόπνευμα μεθυσμένος", "46 Ν. 5209/2025", "Κ.Ο.Κ. – Οδήγηση υπό την επήρεια οινοπνεύματος", "οδήγησης υπό την επήρεια οινοπνεύματος", "οδήγηση υπό την επήρεια οινοπνεύματος",
        ["syllipsi", "atyxima", "arnisi"], [OXIMA], [
            yp("Όριο για ποινική δίωξη", "πάνω από 0,60 mg/l στην εκπνοή ή 1,10 g/l στο αίμα. Κάτω από αυτό είναι μόνο διοικητική παράβαση (άρθρο 46 Κ.Ο.Κ.)"), TEST,
            yp("Έκθεση άρνησης αλκοτέστ", "η άρνηση λογίζεται ως πάνω από 1,10 g/l. " + XORISTA, "arnisi"),
            yp("Αφαίρεση άδειας οδήγησης και πινακίδων", "για 180 ημέρες, με πράξη βεβαίωσης παράβασης. " + XORISTA), yp("Λήψη και αποστολή αίματος", "σε ατύχημα· σε θανατηφόρο είναι υποχρεωτική. " + XORISTA, "atyxima"),
            yp("Έκθεση αυτοψίας τροχαίου", XORISTA, "atyxima")]),
    xoris_pathonta("Οδήγηση ενώ έχει αφαιρεθεί η άδεια", "5209 ΚΟΚ χωρίς δίπλωμα άδεια οδήγησης", "98 παρ. 4 Ν. 5209/2025", "Κ.Ο.Κ. – Οδήγηση ενώ έχει αφαιρεθεί η άδεια οδήγησης", "οδήγησης ενώ έχει αφαιρεθεί η άδεια", "οδήγηση ενώ έχει αφαιρεθεί η άδεια",
        ["syllipsi", "atyxima"], [OXIMA], [yp("Είναι όντως ποινικό;", "η απλή στέρηση άδειας δεν αρκεί πάντα: δες τις περιπτώσεις α, β και γ της παρ. 4 του άρθρου 98 Κ.Ο.Κ."), yp("Έκθεση αυτοψίας τροχαίου", XORISTA, "atyxima")]),
    xoris_pathonta("Οπλοκατοχή", "2168 όπλο όπλα κατοχή καραμπίνα πιστόλι μαχαίρι", "7 Ν. 2168/1993", "Περί Όπλων", "παράνομης οπλοκατοχής", "παράνομη οπλοκατοχή", **OPLA),
    xoris_pathonta("Οπλοφορία", "2168 όπλο όπλα πιστόλι μαχαίρι", "10 Ν. 2168/1993", "Περί Όπλων", "παράνομης οπλοφορίας", "παράνομη οπλοφορία", **OPLA),
    xoris_pathonta("Αντίσταση", "167 βία κατά υπαλλήλων αστυνομικού απείθεια", "167 Π.Κ.", "Βία κατά υπαλλήλων", "αντίστασης", "αντίσταση", ["syllipsi", "katasxesi", "erevna"], [("somatiki_erevna", ["erevna"], "επειδή έγινε σωματική έρευνα")], [
        yp("Ιατρική βεβαίωση αστυνομικού", "αν τραυματίστηκε αστυνομικός"), yp("Κατάθεση και δεύτερου αστυνομικού ή αυτόπτη", "όπου υπάρχει. Πρόσθεσε δεύτερη κατάθεση")]),
    me_egklisi("Σωματική βλάβη", "308 ξυλοδαρμός χτύπημα τραυματισμός καβγάς", "308 Π.Κ.", "Σωματική Βλάβη", "σωματικής βλάβης", "σωματική βλάβη", yp_extra=[yp("Ιατροδικαστική εξέταση", "ρώτησε τον Εισαγγελέα αν τη θέλει", "travmatismos")]),
    me_egklisi("Απειλή", "333 εκφοβισμός", "333 Π.Κ.", "Απειλή", "απειλής", "απειλή", erotiseis=("syllipsi", "gnostos", "katasxesi")),
    me_egklisi("Εξύβριση", "361 βρισιές προσβολή τιμής", "361 Π.Κ.", "Εξύβριση", "εξύβρισης", "εξύβριση", erotiseis=("syllipsi", "gnostos", "katasxesi")),
    me_egklisi("Συκοφαντική δυσφήμηση", "363 διαδίκτυο τιμή υπόληψη", "363 Π.Κ.", "Συκοφαντική Δυσφήμηση", "συκοφαντικής δυσφήμησης", "συκοφαντική δυσφήμηση", erotiseis=("syllipsi", "gnostos", "katasxesi")),
    me_egklisi("Φθορά ξένης ιδιοκτησίας", "378 ζημιά βανδαλισμός αυτοκίνητο", "378 Π.Κ.", "Φθορά Ξένης Ιδιοκτησίας", "φθοράς ξένης ιδιοκτησίας", "φθορά ξένης ιδιοκτησίας", erotiseis=("syllipsi", "gnostos", "katasxesi"), yp_extra=[
        yp("Φωτογραφίες ή έκθεση αυτοψίας της ζημιάς", "για την απόδειξη της φθοράς. " + XORISTA)]),
    me_egklisi("Διατάραξη οικιακής ειρήνης", "334 είσοδος σπίτι κατοικία", "334 Π.Κ.", "Διατάραξη Οικιακής Ειρήνης", "διατάραξης οικιακής ειρήνης", "διατάραξη οικιακής ειρήνης", erotiseis=("syllipsi", "gnostos", "katasxesi")),
    me_egklisi("Παραβίαση δικαστικής απόφασης", "169Α επικοινωνία τέκνου επιμέλεια ασφαλιστικά μέτρα διατροφή", "169Α Π.Κ.", "Παραβίαση Δικαστικών Αποφάσεων", "παραβίασης δικαστικής απόφασης", "παραβίαση δικαστικής απόφασης", egklisi=False, erotiseis=("syllipsi", "gnostos", "katasxesi"), yp_extra=[
        yp("Αντίγραφο της δικαστικής απόφασης", "και απόδειξη ότι επιδόθηκε στον δράστη, στα συνημμένα")]),
    me_egklisi("Τροχαίο με τραυματισμό", "314 ατύχημα σωματική βλάβη από αμέλεια όχημα", "314 Π.Κ.", "Σωματική Βλάβη από Αμέλεια", "σωματικής βλάβης από αμέλεια", "σωματική βλάβη από αμέλεια", egklisi=False, yp_extra=[
        yp("Έκθεση αυτοψίας και πρόχειρο σχεδιάγραμμα", "πάντα σε τροχαίο με τραυματισμό. " + XORISTA), yp("Αλκοτέστ σε όλους τους οδηγούς", "και λήψη αίματος όπου χρειάζεται· σε θανατηφόρο είναι υποχρεωτική. " + XORISTA),
        yp("Δήλωση παθόντα αν θέλει δίωξη του οδηγού", "η δίωξη είναι αυτεπάγγελτη, αλλά ο Εισαγγελέας απέχει αν ο παθών δηλώσει ότι δεν τη θέλει (άρθρο 314 Π.Κ.)"), yp("Διορισμός πραγματογνώμονα", "αν χρειάζεται έλεγχος των οχημάτων. " + XORISTA)]),
    dict(adikima="Πλαστό χαρτονόμισμα", lexeis="207 208 παραχάραξη πλαστά χαρτονομίσματα ευρώ κίβδηλο", arthro="207 Π.Κ.", onoma="Παραχάραξη Νομίσματος", gen="παραχάραξης νομίσματος", ait="παραχάραξη νομίσματος", xoris_enimerosi=True, erotiseis=["syllipsi", "gnostos"], eggrafa=[
        ("diavivastiko_syllipsi", ["gnostos"], "πάντα"), ("diavivastiko_agnostos", ["!gnostos"], "πάντα"), ("enorki", [], "πάντα, από αυτόν που το παρέλαβε ή το παρέδωσε"), ASTYN_SYL, ("apati_astynomikos", ["!gnostos"], "όταν ο δράστης είναι άγνωστος"),
        *[x for x in SYLLIPSI if x[0] not in ("katasxesi", "apodosi")], ("vas", [], "πάντα")],
        ypenthymiseis=YP_KOINES + [yp("Έκθεση παράδοσης και κατάσχεσης του χαρτονομίσματος", "πάντα, με αξία και αριθμό σειράς. Το έτοιμο έντυπο μιλά για αντικείμενα στην κατοχή του δράστη, γι' αυτό " + XORISTA[0].lower() + XORISTA[1:]),
            yp("Αποστολή στα εγκληματολογικά εργαστήρια (Δ.Ε.Ε.)", "πάντα, για εξέταση γνησιότητας. " + XORISTA)]),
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
    "service.health": "Το Κέντρο Υγείας Κιάτου", "service.health_city": "ΚΙΑΤΟ", "witness.gnorizei": "δεν γνωρίζει",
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
    f("offence.article", "Άρθρο και νόμος (π.χ. 372 Π.Κ.)", "αδίκημα", exei=["*"]), f("offence.name", "Αδίκημα", "αδίκημα", exei=["*"]), f("offence.gen", "Αδίκημα στη γενική", "αδίκημα", exei=["*"]), f("offence.acc", "Αδίκημα στην αιτιατική", "αδίκημα", exei=["*"]),
    f("case.against_gen", "Σε βάρος ποιου είναι η δικογραφία, στη γενική", "δικογραφία", exei=["*"]), f("case.against_gen_bare", "Κατά ποιων είναι η δικογραφία, στη γενική", "δικογραφία", exei=["*"]),
    f("case.result", "Αποτέλεσμα ερευνών για τον παθόντα (συνεχίζει το «που καταγγείλατε την …, …»)", "δικογραφία", "textarea", exei=["*"]),
    f("case.attachments", "Συνημμένα, ένα σε κάθε γραμμή, χωρίς αρίθμηση", "δικογραφία", "textarea", exei=["*"]),
    f("service.health", "Παραλήπτης ιατρικού εγγράφου (π.χ. Το Κέντρο Υγείας Κιάτου)", Y), f("service.health_city", "Πόλη παραλήπτη ιατρικού εγγράφου", Y),
    f("time.exam_date", "Ημερομηνία εξέτασης στο Κέντρο Υγείας", X, "date", exei=["time.incident_date_from"]),
    f("case.prospatheia", "Τι προσπάθησε η Υπηρεσία (π.χ. την ανακάλυψη του δράστη)", "δικογραφία", exei=["*"]),
    f("complainant.gnorizei", "Σχέση με τον κατηγορούμενο (γνωρίζει ή δεν γνωρίζει) μηνυτή / παθόντα", "μηνυτής / παθών", exei=["*"]), f("witness.gnorizei", "Σχέση με τον κατηγορούμενο (γνωρίζει ή δεν γνωρίζει) μάρτυρα", "μάρτυρας"),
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
    f("case.pote", "Πότε έγινε (π.χ. την 10:30’ ώρα της 5-3-2026 ή τέλη Μαρτίου του έτους 2026)", "δικογραφία", exei=["time.incident_time_from", "time.incident_date_from"]),
    f("case.sxet", "Σχετικά έγγραφα (ΣΧΕΤ), προαιρετικό", "δικογραφία", "textarea"), f("case.koinopoiisi", "Κοινοποίηση, προαιρετικό", "δικογραφία", "textarea"),
    f("case.entoli", "Εντολή Εισαγγελέα, προαιρετικό (π.χ. αν αφέθηκε ελεύθερος, πότε και με ποια εντολή)", "δικογραφία", "textarea"),
    f("case.energeies", "Ενέργειες της Υπηρεσίας, προαιρετικό (π.χ. αναζητήσεις, έλεγχοι, κλήση συνεργείου σήμανσης)", "δικογραφία", "textarea"),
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
        yp_a = a["ypenthymiseis"] + [yp("Ιατρικό πιστοποιητικό", "αν το έφερε ο παθών ή το έστειλε το νοσοκομείο", *o) for k, o, _ in a["eggrafa"] if k == "iatriki" and o is not None]
        if "tilefono" in a["erotiseis"]:
            yp_a.append(yp("Απάντηση της εταιρείας τηλεφωνίας", "όταν έρθει", "tilefono"))
        yp_a = [{**y, **({"syn": YP_SYN[y["titlos"]]} if y["titlos"] in YP_SYN else {})} for y in yp_a]
        panta = {k for k, o, _ in a["eggrafa"] if o == []}
        d = DIAFORES.get(a["adikima"], {})
        sim = d.get("simaies", KOINES_SIMAIES) + (["pathon"] if panta & {"enorki", "listeia_enorki", "apati_minysi", "endo_choris_orko"} else []) + (["orkos"] if panta & {"enorki", "listeia_enorki", "apati_minysi"} else []) + (["egklisi"] if EGKLISI[0] in a["ypenthymiseis"] else [])
        out.append({**a, **{k: v for k, v in d.items() if k != "simaies"}, "simaies": sim, "eggrafa": docs, "ypenthymiseis": yp_a, "erotiseis": [[e, EROTISEIS[e], EPEXIGISI[e]] for e in a["erotiseis"]]})
    return out
