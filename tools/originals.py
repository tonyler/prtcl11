"""Build the private desktop copy with unmodified Word files outside the public repository."""
import base64
import gzip
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[2]
folder = root / 'protocol' / 'ΑΣΤΥΝΟΜΙΚΗ ΠΡΟΑΝΑΚΡΙΣΗ' / 'ΕΝΤΥΠΑ ΠΡΟΑΝΑΚΡΙΣΗΣ'
files = sorted(p for p in folder.rglob('*') if p.suffix.lower() == '.doc' and not p.name.startswith('~'))
if not files:
    raise SystemExit('Δεν βρέθηκαν πρωτότυπα Word')
groups = {}
for path in files:
    groups.setdefault(path.read_bytes(), []).append(path.relative_to(folder).as_posix())
records = [[paths[0], base64.b64encode(gzip.compress(raw, mtime=0)).decode(), paths[1:]]
           for raw, paths in groups.items()]
html = (root / 'app/index.html').read_text()
marker = '<script id="originals" type="application/json">[]</script>'
assert html.count(marker) == 1
data = json.dumps(records, ensure_ascii=False).replace('<', r'\u003c')
target = root / 'Dikografies.html'
target.write_text(html.replace(marker, marker.replace('[]', data)))
with ZipFile(target.with_suffix('.zip'), 'w', ZIP_DEFLATED) as archive:
    archive.write(target, target.name)
print(len(records), target)
