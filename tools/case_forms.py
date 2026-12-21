"""Reviewed paragraph and table-cell mappings for five additional case documents.

Source paragraphs are numbered in document order, including empty cells.
{field} shares a case value, {?label} is document-specific, {~label} optional,
and {@slot.attribute} links a vehicle without copying its description.
"""
import base64
import io
import re
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from xml.etree import ElementTree as ET

SUMMONS = {
    8: "{place.report_in} σήμερα την {time.doc_date|d} του μήνα {time.doc_date|MMMM} του",
    9: "έτους {time.doc_date|yyyy} ημέρα {time.doc_date|WWWW} και ώρα {?Ώρα επίδοσης}, ο/η υπογεγραμμένος/η {?Ονοματεπώνυμο και ιδιότητα επιδίδοντος}",
    10: "κατόπιν παραγγελίας του/της {?Παραγγέλλουσα αρχή} πήγα στην",
    11: "οδό {witness.address}, κατοικία του/της",
    12: "{witness.surname} {witness.first_name}, για να επιδώσω την υπ’ αριθ. {?Αριθμός κλήσης}",
    13: "από {?Ημερομηνία κλήσης} κλήση του/της {?Εκδούσα αρχή},",
    14: "με την οποία καλείται να εμφανισθεί αυτοπροσώπως στο ακροατήριο του",
    15: "{?Δικαστήριο} την {?Ημερομηνία δικασίμου}",
    16: "ημέρα {?Ημέρα δικασίμου} και ώρα {?Ώρα δικασίμου} για να εξετασθεί στην κατά",
    17: "{?Στοιχεία προσώπου κατά του οποίου διεξάγεται η δίκη} ποινική δίκη.",
    18: "{?Τρόπος επίδοσης και στοιχεία πραγματικού παραλήπτη}",
    19: "{~Συμπληρωματικά στοιχεία επίδοσης}",
    22: "Ο/Η μάρτυρας που παρέλαβε την κλήση.                         Ο/Η επιδώσας/ασα την κλήση.",
}

THEFT = {
    5: "Ισχύει μέχρι {~Ημερομηνία ισχύος}",
    15: "{complainant.surname} {complainant.first_name}", 16: "{complainant.father_name}",
    17: "{complainant.address}", 18: "{?Ιδιότητα δηλούντος}",
    21: "{place.incident_in}", 22: "{time.incident_date_from|dd/mm/yyyy} {time.incident_time_from|HH:MM}",
    30: "{@0.kind}", 31: "{@0.plate}", 32: "{@0.make}", 33: "{@0.color}",
    38: "{@0.vin}", 39: "{@0.engine}", 40: "{@0.model}", 41: "{@0.doors}",
    43: "Συμπληρωματικές πληροφορίες. {~Συμπληρωματικές πληροφορίες οχήματος}",
    46: "{place.report_city}", 47: "{time.doc_date|dd}", 48: "{time.doc_date|mm}", 49: "{time.doc_date|yyyy}",
    58: "{officer.rank} {officer.on}", 62: "{service.directorate}", 63: "{service.name}",
    64: "ΤΑΧ.ΚΩΔ. {~Ταχυδρομικός κώδικας υπηρεσίας}", 65: "ΤΗΛΕΦ. {service.phone}",
    66: "ΑΡΙΘ.ΠΡΩΤ. {numbers.protocol}", 71: "{service.commander_rank} {service.commander}",
}

RECOVERY = {
    1: "{place.report_in} σήμερα την {time.doc_date|d} του μηνός {time.doc_date|MMMM}",
    2: "του έτους {time.doc_date|yyyy} ημέρα της εβδομάδος {time.doc_date|WWWW} και ώρα {time.doc_start_time|HH:MM}",
    3: "εμείς ο/η {officer.rank} {officer.on} της Υπηρεσίας {service.name},",
    4: "παρουσία και του/της {officer2.gen} της ιδίας",
    6: "Την {?Ημερομηνία ανεύρεσης} και ώρα {?Ώρα ανεύρεσης} ανευρέθη στην τοποθεσία {?Τόπος ανεύρεσης}",
    7: "το υπ’ αριθμ. {@0.plate} αυτοκίνητο {~Συνθήκες ανεύρεσης}",
    8: "με αριθμό πλαισίου {@0.vin} και αριθμό κινητήρα {@0.engine},",
    9: "χρώματος {@0.color}, μάρκας {@0.make}.",
    10: "Στοιχεία ιδιοκτήτη του ανωτέρω αυτοκινήτου",
    11: "{@0.owner}", 12: "{~Συμπληρωματικά στοιχεία ιδιοκτήτη}",
    13: "Στοιχεία κλοπής και κατόχου κατά τον χρόνο της κλοπής {time.incident_date_from|dd/mm/yyyy} {time.incident_time_from|HH:MM} — {?Κάτοχος κατά την κλοπή}",
    14: "{?Στοιχεία παραλαβόντος και περιγραφή της απόδοσης}",
    15: "{?Ενέργειες ελέγχου του αυτοκινήτου πριν από την παράδοση}",
    16: "Κατά δήλωση του κατόχου",
    17: "{?Δήλωση κατόχου για την κατάσταση του οχήματος και τυχόν αφαιρεθέντα αντικείμενα}", 18: "",
}

BLOOD = {
    3: "{service.directorate}", 4: "{service.name}", 5: "{service.address}",
    6: "Τ.Κ. {~Ταχυδρομικός κώδικας}", 7: "Τηλ. {service.phone}   FAX {~Τηλεομοιοτυπία}",
    8: "ΑΡΜΟΔΙΟΣ {officer.rank} {officer.on}", 9: "ΑΡΙΘ. ΠΡΩΤ. {numbers.protocol}",
    10: "Κ.Α.Υ. {~Κωδικός υπηρεσίας}", 14: "{place.report_city}, {time.doc_date|dd/mm/yyyy}",
    16: "{?Υπηρεσία παραλήπτη}", 17: "{~Διεύθυνση παραλήπτη}", 18: "{?Εργαστήριο παραλήπτη}",
    19: "", 20: "{~Ταχυδρομική διεύθυνση παραλήπτη}", 21: "{~Στοιχεία επικοινωνίας παραλήπτη}",
    25: "Σας αποστέλλουμε {?Περιγραφή και ποσότητα των αποστελλόμενων δειγμάτων} αίματος με τα εξής στοιχεία εξεταζομένου",
    26: "{suspect.surname} {suspect.first_name} του {suspect.father_name}",
    27: "και της {suspect.mother_name}, γεν. {suspect.birth_date|dd/mm/yyyy}, τόπος γέννησης {suspect.birth_place},",
    28: "κάτοικος {suspect.address},", 29: "μετά του από {?Ημερομηνία πρωτοκόλλου αιμοληψίας} πρωτοκόλλου αιμοληψίας.",
    30: "{?Αίτημα εξέτασης και σχετικές αναφορές}", 31: "Παρακαλούμε για την αποστολή της σχετικής έκθεσής σας.",
    32: "1. Τοποθεσία συμβάντος {place.incident_in}",
    33: "2. Ημερομηνία και ώρα συμβάντος {time.incident_date_from|dd/mm/yyyy} {time.incident_time_from|HH:MM}",
    34: "3. Ανάστημα και βάρος ατόμου {~Ανάστημα και βάρος}",
    35: "4. Χρόνος τελευταίας λήψης οινοπνεύματος {~Χρόνος τελευταίας λήψης οινοπνεύματος}",
    37: "{~Αποδέκτης κοινοποίησης}", 40: "{~Κείμενο κοινοποίησης και τυχόν προθεσμίες}",
    41: "", 42: "", 43: "", 45: "{service.commander}", 46: "{service.commander_rank}",
    50: "", 51: "{~Βεβαίωση επίδοσης και παραλήπτης}", 54: "{~Ημερομηνία και ώρα επίδοσης}",
}


def traffic():
    m = {
        8: "{place.report_in} σήμερα την {time.doc_date|d} του μηνός {time.doc_date|MMMM} του έτους {time.doc_date|yyyy} ημέρα",
        9: "{time.doc_date|WWWW} και ώρα {time.doc_start_time|HH:MM} ο/η υπογεγραμμένος/η (*) {officer.rank} {officer.on}",
        10: "της Υπηρεσίας {service.name} με {?Συμπράττων ανακριτικός υπάλληλος ή μάρτυρας} που",
        11: "προσλήφθηκε ως {?Ιδιότητα συμπράττοντος}, μεταβήκαμε {place.incident_in},",
        12: "όπου σύμφωνα με αγγελία προς την Υπηρεσία μας,",
        14: "1. Χρόνος ατυχήματος  Ημερομηνία {time.incident_date_from|dd/mm/yyyy} ημέρα {time.incident_date_from|WWWW} ώρα {time.incident_time_from|HH:MM}",
        15: "2. Τόπος ατυχήματος {place.incident_in}", 16: "3. Είδος ατυχήματος {?Είδος ατυχήματος}",
        17: "4. Οχήματα που έχουν εμπλακεί στο ατύχημα {~Πρόσθετα χαρακτηριστικά οχημάτων}",
        186: "Η έκθεση αυτή άρχισε να συντάσσεται την {time.doc_start_time|HH:MM} ώρα, κατά την οποία μεταβήκαμε στον τόπο",
        187: "του ατυχήματος και ολοκληρώθηκε μετά την αυτοψία στο γραφείο την {time.doc_end_time|HH:MM} ώρα.",
        188: "{?Προσαρτώμενα σχεδιαγράμματα, κλίμακα και αριθμός φωτογραφιών ή ρητή αναφορά ότι δεν υπάρχουν}",
    }
    for i, letter in enumerate("αβγδ"):
        m[18+2*i] = letter+") Υπ’ αριθ. {@%d.plate} μάρκα - μοντέλο {@%d.make} χρώμα {@%d.color}" % (i,i,i)
        m[19+2*i] = "ιδιοκτησίας {@%d.owner} ασφαλ. εταιρεία {@%d.insurance}" % (i,i)
        m[27+3*i] = letter+") {@%d.driver}" % i
        m[28+3*i] = "{~Στοιχεία ταυτότητας και άδειας οδηγού "+letter+"}"
        m[29+3*i] = ""
        for j,label in enumerate(["ΚΤΕΟ","Ζώνες","ABS","Περιοριστής"]):
            m[148+5*j+i] = "{~"+label+" "+letter+"}"
    for start, count, label in [(40,5,"Παθών και θέση"),(51,3,"Μάρτυρας και θέση")]:
        for i in range(count):
            letter="αβγδε"[i]
            m[start+2*i]=letter+") {~"+label+" "+letter+"}"
            m[start+2*i+1]=""
    for j in [60,75]:
        m[j]="οδός {~Οδός Α}                         οδός {~Οδός Β}"
    for i,label in enumerate(["Τύπος οδού","Πλάτος οδοστρώματος","Πλάτος πεζοδρομίου ή ερείσματος","Λωρίδες κυκλοφορίας","Χαρακτηριστικά οδού","","","Είδος οδοστρώματος","Κατάσταση οδού","Φωτισμός","","Άλλα χαρακτηριστικά"]):
        m[61+i]=(label+"   {~"+label+" Α}          {~"+label+" Β}") if label else ""
    for i,label in enumerate(["Κυκλοφορία οχημάτων","Κυκλοφορία πεζών","Ορατότητα","Καιρικές συνθήκες"]):
        m[76+i]=label+"   {~"+label+" Α}          {~"+label+" Β}"
    for start,end,label in [(82,84,"α) Οριζόντια"),(85,87,"β) Κάθετη"),(88,90,"γ) Σηματοδότες"),(91,93,"δ) Διάβαση πεζών"),
                            (95,97,"11. Όριο ταχύτητας"),(100,103,"α) Ίχνη τροχοπέδησης"),(104,106,"β) Ίχνη πλάγιας ολίσθησης"),
                            (107,108,"γ) Αίμα"),(109,111,"δ) Θραύσματα"),(112,113,"ε) Νερά και λάδια"),(114,114,"στ) Χρώματα"),
                            (115,116,"ζ) Χαραγές στο οδόστρωμα"),(119,121,"η) Τελική θέση οχημάτων"),(122,124,"θ) Άλλα ευρήματα"),
                            (126,130,"Επιφάνειες και βλάβες"),(132,135,"Αρχική κατεύθυνση"),(137,140,"Κατάσταση οχημάτων"),
                            (169,173,"Έλεγχοι και αποτελέσματα"),(175,184,"Λοιπές παρατηρήσεις")]:
        m[start]=(label+"   " if start<125 else "")+"{~"+label+"}"
        for n in range(start+1,end+1):
            m[n]=""
    return m


FORMS = [
    ("service", "Δ-16", "Αποδεικτικό επίδοσης κλήσης", "Ένα (1) Αποδεικτικό Επίδοσης Κλήσης.", "Αποδεικτικά Επίδοσης Κλήσης.", SUMMONS, "witness", 0),
    ("traffic", "ΤΡ-14α", "Έκθεση αυτοψίας τροχαίου ατυχήματος", "Μία (1) Έκθεση Αυτοψίας Τροχαίου Ατυχήματος.", "Εκθέσεις Αυτοψίας Τροχαίου Ατυχήματος.", traffic(), "", 4),
    ("theft", "Α-31", "Δήλωση κλοπής τροχοφόρου", "Μία (1) Δήλωση Κλοπής Τροχοφόρου.", "Δηλώσεις Κλοπής Τροχοφόρου.", THEFT, "complainant", 1),
    ("recovery", "", "Έκθεση ανεύρεσης και απόδοσης αυτοκινήτου", "Μία (1) Έκθεση Ανεύρεσης και Απόδοσης Αυτοκινήτου.", "Εκθέσεις Ανεύρεσης και Απόδοσης Αυτοκινήτου.", RECOVERY, "", 1),
    ("blood", "", "Αποστολή δειγμάτων αίματος", "Ένα (1) Έγγραφο Αποστολής Δειγμάτων Αίματος.", "Έγγραφα Αποστολής Δειγμάτων Αίματος.", BLOOD, "suspect", 0),
]


def build_case_form(path, spec):
    key, code, title, one, many, rows, role, slots = spec
    points, free, local = [], [], {}
    def marker(match):
        name=match[1]
        point=dict(len=80, lines=True, tight=False)
        if name.startswith(("?", "~")):
            label=name[1:]
            if label not in local:
                local[label]="local"+str(len(free))
                free.append(dict(id=local[label],label=label))
            point.update(free=local[label],optional=name.startswith("~"))
        elif name.startswith("@"):
            pos, attr=name[1:].split(".")
            assert 0<=int(pos)<slots
            point.update(vehicle=int(pos),attr=attr)
        else:
            point["field"],_,point["how"]=name.partition("|")
        points.append(point)
        return "\ue5d0"+str(len(points)-1)+"\ue5d1"

    with ZipFile(path) as source:
        parts={n:source.read(n) for n in source.namelist()}
    xml=parts["word/document.xml"].decode()
    if key=="blood":
        # Retain the original static WMF preview, never carry over the embedded OLE package.
        parts.pop("word/embeddings/oleObject1.bin")
        for part in ["word/_rels/document.xml.rels","[Content_Types].xml"]:
            parts[part]=re.sub(rb'<(?:Relationship|Override) [^>]+oleObject1.bin[^>]*/>',b'',parts[part])
        xml=re.sub(r"<o:OLEObject [^>]*/>","",xml).replace("<w:object>","<w:pict>").replace("</w:object>","</w:pict>").replace(' o:ole=""','')
        xml=re.sub(r'<w:object [^>]+>',"<w:pict>",xml)
    assert not any(b'TargetMode="External"' in parts[n] for n in parts if n.endswith(".rels"))
    assert not re.search(r'<w:(?:instrText|delText|drawing|object|commentReference)\b',xml)
    paragraphs=list(re.finditer(r'<w:p\b[^>]*>.*?</w:p>',xml,re.S))
    assert len(paragraphs)=={"service":23,"theft":73,"traffic":215,"recovery":24,"blood":129}[key]
    output=[]
    cursor=0
    for i,para in enumerate(paragraphs):
        if i not in rows:
            continue
        p=para[0]
        if key=="recovery" and i==16: p=p.replace("<w:br/>","")  # Split into paragraphs 15 and 16.
        assert not re.search(r'<w:(?:sectPr|drawing|pict|br)\b',p), (key,i,re.findall(r"<w:br[^>]*>",p))
        text=re.sub(r"\{([^{}]+)\}",marker,rows[i])
        props=re.search(r'<w:pPr\b.*?</w:pPr>',p,re.S)
        run=re.search(r'<w:r>\s*(<w:rPr>.*?</w:rPr>)',p,re.S)
        content='<w:r>'+(run[1] if run else '')+'<w:t xml:space="preserve">'+escape(text)+'</w:t></w:r>'
        output.extend([xml[cursor:para.start()],p[:p.index(">")+1],props[0] if props else "",content,"</w:p>"])
        cursor=para.end()
    output.append(xml[cursor:])
    made="".join(output)
    ET.fromstring(made)
    for tag in ["tbl","tr","tc","p","pgMar","pgSz","sectPr"]:
        rx=r'<w:'+tag+r'\b[^>]*>'
        assert re.findall(rx,xml)==re.findall(rx,made)
    parts["word/document.xml"]=made.encode()
    parts["docProps/core.xml"]=b'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"/>'
    parts["docProps/app.xml"]=b'<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"/>'
    out=io.BytesIO()
    with ZipFile(out,"w") as archive:
        for name,data in parts.items():
            archive.writestr(ZipInfo(name),data,ZIP_DEFLATED)
    return dict(id="extra/"+key,title=title,code=code,points=points,free=free,fields=[],category="Πρόσθετα έντυπα",
                vehicles=slots,personRole=role,syn=[one,many],data=base64.b64encode(out.getvalue()).decode())
