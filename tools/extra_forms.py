"""Build the two reviewed additional forms from LibreOffice DOCX copies of Δ-21 and Δ-2β."""
import base64
import difflib
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape, unescape

# A question mark denotes a value specific to this act. Repeated keys share one input.
DATE = "time.doc_date"
START = "time.doc_start_time"
END = "time.doc_end_time"
HEAD = ["place.report_in", DATE+"|d", DATE+"|MMMM", DATE+"|yyyy"]
DAY = [DATE+"|WWWW", START+"|HH:MM"]
INSPECTION = {
    7: HEAD, 8: DAY + ["officer.rank+officer.on"], 9: ["service.name"],
    10: ["officer2.gen"], 11: ["", "", "?Κατοικία Β΄ ανακριτικού υπαλλήλου"],
    12: ["offence.acc"], 13: [""], 14: ["?Περιστάσεις τέλεσης"],
    16: ["?Διαπιστώσεις αυτοψίας", "?Ημερομηνία έναρξης αυτοψίας", "?Ώρα έναρξης αυτοψίας",
         "?Ημερομηνία λήξης αυτοψίας", "?Ώρα λήξης αυτοψίας", DATE+"|dd/mm/yyyy", START+"|HH:MM",
         "?Ημερομηνία περάτωσης έκθεσης", END+"|HH:MM"],
}
WRITTEN = {
    8: HEAD, 9: DAY + ["officer.gen"], 10: ["", "service.full", "officer2.gen"], 11: [""],
    12: ["complainant.surname+complainant.first_name"],
    13: ["", "complainant.father_name", "complainant.mother_name", "complainant.birth_date|dd/mm/yyyy"],
    14: ["complainant.birth_place", "complainant.id_number", "?Ημερομηνία έκδοσης ταυτότητας μηνυτή"],
    15: ["?Εκδούσα αρχή ταυτότητας μηνυτή", "complainant.address"],
    16: ["", "complainant.occupation"],
    17: ["?Ημερομηνία έγγραφης μήνυσης", "suspect.surname+suspect.first_name"],
    18: ["", "suspect.father_name", "suspect.mother_name", "suspect.birth_date|dd/mm/yyyy",
         "suspect.birth_place", "suspect.id_number", "?Ημερομηνία έκδοσης ταυτότητας μηνυομένου",
         "?Εκδούσα αρχή ταυτότητας μηνυομένου", "suspect.address", "suspect.occupation",
         "offence.article", "case.dioti"],
    19: ["time.incident_date_from|dd/mm/yyyy", "place.incident_address"],
}


def build(source, key, title, mapping):
    points, free = [], []
    def mark(spec, size):
        if not spec:
            return ""
        if "+" in spec:
            return " ".join(mark(k, size//2) for k in spec.split("+"))
        point = dict(len=size, lines=size>60, tight=False)
        if spec.startswith("?"):
            point["free"] = "extra"+str(len(free))
            free.append(dict(id=point["free"], label=spec[1:]))
        else:
            point["field"], _, point["how"] = spec.partition("|")
        points.append(point)
        return "\ue5d0"+str(len(points)-1)+"\ue5d1"

    source = zipfile.ZipFile(source)
    xml = source.read("word/document.xml").decode()
    paras = list(re.finditer(r"<w:p\b[^>]*>.*?</w:p>", xml, re.S))
    assert not any(b'TargetMode="External"' in source.read(n) for n in source.namelist() if n.endswith(".rels"))
    assert not re.search(r'<w:(?:instrText|delText|drawing|object|commentReference)\b',xml)
    changes = {}
    for i, specs in mapping.items():
        p = paras[i].group()
        runs = list(re.finditer(r"<w:t\b[^>]*>([^<]*)</w:t>", p))
        original = text = "".join(unescape(r[1]) for r in runs)
        if i==min(mapping):
            text = re.sub(r"^\s*Στ(?:ον)?[.… ]+", "…… ", text)
        text=text.replace(",και ",", και ")
        if key=="inspection":
            if i==9:
                text = re.sub(r"του  Αστυνομικού  Τμήματος", "του", text)
            if i==16:
                text = re.sub(r"[.…]+/[.…]+/[.…]+|[.…]+ *: *[.…]+", "…………", text)
        else:
            text = re.sub(r"[.…]+/[.…]+/ *(?:19)?[.…]+|[.…]+ - [.…]+", "…………", text)
            text = re.sub(r"[.…]+ +οδός [.…]+", "…………", text)
            text = re.sub(r"[.…]+ αριθ\. [.…]+, Τ\.Κ\. [.…]+", "…………", text)
            text = re.sub(r"οδό [.…]+ προ του αριθ\. [.…]+", "οδό …………", text)
            text = text.replace("ενώπιον εμού του ", "ενώπιον εμού ").replace("υπηρετούντος στ", "υπηρετούντος στο ").replace("στ…","στο …").replace("στ...","στο ...")
        gaps = list(re.finditer(r"[.…]{2,}(?: +[.…]{2,})*",text))
        assert len(gaps)==len(specs), (key,i,len(gaps),len(specs))
        parts, cursor = [],0
        for gap,spec in zip(gaps,specs):
            parts.append(text[cursor:gap.start()])
            value = mark(spec,len(gap[0]))
            if gap.start() and text[gap.start()-1].isalpha(): parts.append(" ")
            parts.append(value)
            if value and gap.end()<len(text) and text[gap.end()].isalpha(): parts.append(" ")
            cursor=gap.end()
        parts.append(text[cursor:])
        # Keep the original paragraph, page and table properties.
        # Keep each unchanged character in its source run, including bold and italic text.
        owners = [n for n,run in enumerate(runs) for _ in unescape(run[1])]
        updated = [""] * len(runs)
        filled = "".join(parts).rstrip()
        # Treat each slot as a single token so a marker cannot span runs.
        tokens = re.findall(r"\ue5d0\d+\ue5d1|.", filled, re.S)
        for tag,a,b,c,d in difflib.SequenceMatcher(None,list(original),tokens,autojunk=False).get_opcodes():
            if tag=="equal":
                for pos in range(a,b):
                    updated[owners[pos]] += original[pos]
            elif tag!="delete":
                updated[owners[min(a,len(owners)-1)]] += "".join(tokens[c:d])
        assert "".join(updated)==filled
        seq=iter(map(escape,updated))
        changes[i]=re.sub(r"<w:t\b[^>]*>[^<]*</w:t>",lambda m:'<w:t xml:space="preserve">'+next(seq)+'</w:t>',p)
    for i in sorted(changes,reverse=True):
        xml=xml[:paras[i].start()]+changes[i]+xml[paras[i].end():]
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for name in source.namelist():
            data=source.read(name)
            if name=="word/document.xml": data=xml.encode()
            if name=="docProps/core.xml":
                data=re.sub(rb'<(dc:creator|cp:lastModifiedBy|dc:title|dc:subject|dc:description)>.*?</\1>',b'',data,flags=re.S)
            z.writestr(zipfile.ZipInfo(name),data,zipfile.ZIP_DEFLATED)
    return dict(id="extra/"+key,title=title,points=points,free=free,fields=[],category="Πρόσθετα έντυπα",
                data=base64.b64encode(buf.getvalue()).decode())


if __name__=="__main__":
    forms=[build(sys.argv[1],"inspection","Έκθεση αυτοψίας",INSPECTION),
           build(sys.argv[2],"written","Έκθεση εγχείρισης έγγραφης μήνυσης",WRITTEN)]
    # Pass DOCX conversions in the order Δ-21, Δ-2β, Δ-16, ΤΡ-14α, Α-31, recovery, blood.
    from case_forms import FORMS, build_case_form
    forms.extend(build_case_form(src,spec) for src,spec in zip(sys.argv[3:],FORMS,strict=True))
    import word_layout
    for form in forms:
        form["data"]=base64.b64encode(word_layout.docx(form["id"],base64.b64decode(form["data"]))).decode()
    path=Path(__file__).resolve().parents[1]/"index.html"
    s=path.read_text()
    block='<script id="additional-forms" type="application/json">'+json.dumps(forms,ensure_ascii=False)+'</script>'
    if 'id="additional-forms"' in s:
        s=re.sub('<script id="additional-forms".*?</script>',lambda _:block,s)
    else:
        s=s.replace('</head>',block+'\n</head>')
    path.write_text(s)
