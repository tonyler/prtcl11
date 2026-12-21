"""Apply Word geometry before packaging. The runtime fidelity check uses the resulting template."""
import base64
import hashlib
import html
import io
import json
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

PAR = re.compile(r'<w:p\b[^>]*>.*?</w:p>', re.S)
TOKEN = re.compile(r'<w:t\b[^>]*>([^<]*)</w:t>|<w:tab/>|<w:br/>')
MARK = re.compile('\ue5d0[0-9-]+\ue5d1')
SPLIT = re.compile(r' *\t[ \t]*| {5,}')
STAMP = '<w:wordWrap w:val="0"/><w:spacing w:before="0" w:after="0"/><w:ind'


def text(p):
    return ''.join(html.unescape(m[1]) if m[1] is not None else ('\t' if m[0]=='<w:tab/>' else '\n') for m in TOKEN.finditer(p))


def page_width(xml):
    def size(tag, name, default):
        m=re.search(r'<w:'+tag+r'\b[^>]*\bw:'+name+r'="(\d+)"',xml)
        return int(m[1]) if m else default
    return size('pgSz','w',11906)-size('pgMar','left',1134)-size('pgMar','right',1134)-size('pgMar','gutter',0)


def paragraph(p, value, align='center', left=0, right=0, keep=False):
    """Preserve the formatting of source runs, dropping only alignment whitespace."""
    value=value.strip()
    src=text(p)
    start=src.find(value)
    assert start>=0, (src[:60],value[:60])
    props=re.search(r'<w:pPr>(.*?)</w:pPr>',p,re.S)
    pr=props[1] if props else ''
    style=re.search(r'<w:pStyle [^>]*/>',pr)
    pr=style[0] if style else ''
    if keep: pr+='<w:keepNext/>'
    pr+='<w:wordWrap w:val="0"/><w:spacing w:before="0" w:after="0"/>'
    pr+=f'<w:ind w:left="{left}" w:right="{right}" w:firstLine="0"/><w:jc w:val="{align}"/>'
    runs=[]
    pos=0
    for m in re.finditer(r'<w:r\b[^>]*>.*?</w:r>',p,re.S):
        part=text(m[0])
        end=pos+len(part)
        if pos<start+len(value) and end>start:
            chunk=part[max(0,start-pos):start+len(value)-pos]
            rp=re.search(r'<w:rPr>.*?</w:rPr>',m[0],re.S)
            if chunk:
                runs.append('<w:r>'+(rp[0] if rp else '')+'<w:t xml:space="preserve">'+escape(chunk)+'</w:t></w:r>')
        pos=end
    result='<w:p><w:pPr>'+pr+'</w:pPr>'+''.join(runs)+'</w:p>'
    assert text(result)==value
    return result


def table(width, rows, weights=None, aligns=None):
    n=len(rows[0])
    weights=weights or [1]*n
    widths=[round(width*v/sum(weights)) for v in weights]
    widths[-1]+=width-sum(widths)
    borders=''.join(f'<w:{s} w:val="nil"/>' for s in ['top','left','bottom','right','insideH','insideV'])
    grid=''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out=[f'<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="{width}"/><w:jc w:val="center"/><w:tblBorders>{borders}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>']
    for i,cells in enumerate(rows):
        assert len(cells)==n
        out.append('<w:tr>')
        for j,(source,value) in enumerate(cells):
            out.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[j]}" w:type="dxa"/><w:vAlign w:val="top"/></w:tcPr>')
            out.append(paragraph(source,value,aligns[j] if aligns else 'center',keep=i<len(rows)-1))
            out.append('</w:tc>')
        out.append('</w:tr>')
    return ''.join(out)+'</w:tbl>'


def layout(key,xml):
    if STAMP in xml: return xml
    width=page_width(xml)
    matches=list(PAR.finditer(xml))
    ps=[m[0] for m in matches]
    edits={}
    def center(i,offset=0):
        edits[i]=paragraph(ps[i],text(ps[i]),left=offset,keep='<w:keepNext' in ps[i])
    def block(indices,parts,weights=None,aligns=None):
        rows=[[(ps[i],v) for v in row] for i,row in zip(indices,parts,strict=True)]
        for a,b in zip(indices,indices[1:]):
            assert not xml[matches[a].end():matches[b].start()].strip(),(key,a,b)
        replacement=table(width,rows,weights,aligns)
        for i in indices:
            edits[i]=''
            section=re.search(r'<w:sectPr\b.*?</w:sectPr>',ps[i],re.S)
            if section: replacement+='<w:p><w:pPr>'+section[0]+'</w:pPr></w:p>'
        edits[indices[0]]=replacement
    def split(i,rx=SPLIT):
        return rx.split(text(ps[i]).strip())
    def columns(i,weights=None,aligns=None,rx=SPLIT):
        pieces=split(i,rx)
        assert len(pieces)>1,(key,i)
        block([i],[pieces],weights,aligns)

    # Existing centered paragraphs must not carry a second offset made of spaces.
    for i,p in enumerate(ps):
        if '<w:jc w:val="center"' in p and text(p).strip() and text(p)!=text(p).strip() and not re.search(r'<w:(?:br|sectPr|drawing|object|pict|tab|fldChar)\b',p):
            center(i)
    for i,p in enumerate(ps):
        if '\t' in text(p) and MARK.search(text(p)) and 'Ανακριτικός Υπάλληλος' in text(p):
            columns(i,rx=re.compile(r' *\t *| {3,}(?=Ο Ανακριτικός)'))
    if key=='syllipsi':
        # The arresting officer has a separate fourth signature.
        edits.pop(13,None)
        columns(13,[21,19,30,30])
    if key=='apologia':
        for i in [20,34]:
            edits.pop(i+1,None)
            block([i,i+1],[split(i),split(i+1)])
    if key=='katasxesi': columns(6)
    if key=='dikaiomata': columns(44)
    if key=='akinitopoiisi':
        columns(9)
        for i in [10,13,23]:center(i,width//2)
        center(18)
    if key=='deltio':
        columns(24,[35,65],['left','left'])
        for i in [28,29,30,33,34]:center(i,width//2)
    if key in ['diavivastiko_syllipsi','diavivastiko_agnostos','apati_parochos','enimerosi']:
        indices={'diavivastiko_syllipsi':[30,31,34,35],'diavivastiko_agnostos':[18,19,22,23],
                 'apati_parochos':[37,38,41,42],'enimerosi':[31,34,35]}[key]
        for i in indices: center(i,0 if key=='enimerosi' else width//2)
    if key=='diavivastiko_syllipsi':
        for i in [10,11,13,14,15]: center(i)
    if key in ['diavivastiko_agnostos','iatriki','apati_parochos']:
        start,end={'diavivastiko_agnostos':(1,6),'iatriki':(3,8),'apati_parochos':(3,7)}[key]
        indices=list(range(start,end+1))
        block(indices,[(split(i)+[''])[:2] for i in indices],[53,47],['left','center'])
    if key=='iatriki':
        block([20,21,22,23,24,25],[split(20),split(21),['',''],['',''],split(24),split(25)])
    if key=='apati_parochos':
        for i in [2,12,13,14,15]: center(i)
    if key=='enimerosi':
        for i in [9,10,12]:center(i)
        a,b=split(11)
        edits[11]=paragraph(ps[11],a,keep=True)+paragraph(ps[11],b)
    if key=='endo_choris_orko':
        columns(2,[70,30],['left','right'])
        edits[3]=paragraph(ps[3],text(ps[3]),'right')
    if key.startswith('dilosi_'):
        for i in [8,9,10,12]:center(i)
        for i in [39,49]:
            edits[i]=paragraph(ps[i],text(ps[i])).replace(' '*19,'  ').replace(' '*9,' ').replace(' '*6,' ')
        indices=list(range(60,66))
        block(indices,[(split(i)+[''])[:2] for i in indices],[54,46],['left','center'])
        block([68,69],[split(68),split(69)])
        block([70,71,72,73,74],[['',text(ps[70])],split(71),['',''],['',text(ps[73])],['',text(ps[74])]])
        if key=='dilosi_apoleia':
            for i in [75,76]: edits[i]=paragraph(ps[i],text(ps[i]),right=width//2)
    if key=='extra/traffic':
        for first,last in [(60,72),(75,79)]:
            indices=list(range(first,last+1))
            rows=[['']+split(first)]
            for i in indices[1:]:
                rows.append(split(i,re.compile(' {3,}')) if text(ps[i]).strip() else ['','',''])
            block(indices,rows,[40,30,30],['left','center','center'])
        columns(190)
        for i in range(143,167):
            if i not in (147,152,157,162):center(i)
    if key=='extra/theft':
        for i in [*range(11,23),*range(26,42),*range(46,50),54,55,57,58,69,70]:center(i)
        center(71,width//2)
    if key=='extra/blood':
        for i in [13,14,15,16,17,18,20,21,45,46]:center(i)
        columns(56)
    if key=='extra/service':columns(22)
    if key=='extra/written':columns(23)
    if key=='extra/recovery':
        width=page_width(xml[xml.rindex('<w:sectPr'):])
        block([21,22,23],[[text(ps[21]),'',''],['']+split(22),['']+split(23)])
        # Align the three titles on the same baseline.
        rows=re.findall(r'<w:tr>.*?</w:tr>',edits[21],re.S)
        first=re.search(r'<w:tc>.*?</w:tc>',rows[0],re.S)[0]
        combined=re.sub(r'<w:tc>.*?</w:tc>',lambda _:first,rows[1],count=1,flags=re.S)
        edits[21]=edits[21].replace(rows[0]+rows[1],combined)
    if key=='extra/inspection':
        for i in [19,21]:center(i)
    for i,p in enumerate(ps):
        if i not in edits and MARK.search(p) and re.search(r' {5,}$',text(p)) and not re.search(r'<w:(?:br|drawing|sectPr|object|pict)\b',p):
            edits[i]=re.sub(r' +(?=</w:t>)',lambda m:'' if not text(p[m.end():]).strip() else m[0],p)
    it=iter(range(len(ps)))
    def subst(m):
        i=next(it)
        return edits.get(i,m[0])
    made=PAR.sub(subst,xml)
    if key=='extra/recovery':
        # The signature grid replaces the two newspaper columns of the final section.
        made=re.sub('<w:cols w:num="2"[^>]*>.*?</w:cols>', '<w:cols w:num="1"/>', made, count=1, flags=re.S)
    assert MARK.findall(made)==MARK.findall(xml),key
    assert re.sub(r'\s','',text(made))==re.sub(r'\s','',text(xml)),key
    assert made.count('<w:sectPr')==xml.count('<w:sectPr')
    if key=='apati_minysi':
        made=made.replace('<w:tblW w:w="0" w:type="auto"/>','<w:tblW w:w="9648" w:type="dxa"/>',1)
        made=made.replace('<w:tblCellMar>', '<w:tblLayout w:type="fixed"/><w:tblCellMar>',1)
    made=made.replace('w:hRule="exact"','w:hRule="atLeast"')
    made=re.sub(r'<w:(?:noWrap|tcFitText)\b[^>]*/>','',made)
    if made==xml:return xml
    return made


def rewrite(data,part,change):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        old=z.read(part)
        new=change(old)
        if new==old:return data
        out=io.BytesIO()
        with zipfile.ZipFile(out,'w') as w:
            for info in z.infolist():
                w.writestr(info,new if info.filename==part else z.read(info))
        return out.getvalue()


def docx(key,data):
    return rewrite(data,'word/document.xml',lambda b:layout(key,b.decode()).encode())


def template(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        key=json.loads(z.read('protypo.json'))['id']
    return rewrite(data,'protypo.docx',lambda b:docx(key,b))


def update(s):
    def encode(b):return base64.b64encode(b).decode()
    def main(m):
        return m[1]+json.dumps([encode(template(base64.b64decode(a))) for a in json.loads(m[2])])
    def extra(m):
        rows=json.loads(m[2])
        for r in rows:r['data']=encode(docx(r['id'],base64.b64decode(r['data'])))
        return m[1]+json.dumps(rows,ensure_ascii=False)
    s=re.sub(r'(window.ETOIMA = )(\[.*?\])(?=;)',main,s,count=1)
    s=re.sub(r'(<script id="additional-forms" type="application/json">)(.*?)(?=</script>)',extra,s,count=1)
    marks=' '.join("'sha256-"+encode(hashlib.sha256(x.encode()).digest())+"'" for x in re.findall(r'<script>(.*?)</script>',s,re.S))
    return re.sub(r"(script-src )(?:'sha256-[^']+' ?)+",lambda m:m[1]+marks,s,count=1)


if __name__=='__main__':
    path=Path(__file__).resolve().parents[1]/'index.html'
    path.write_text(update(path.read_text()))
