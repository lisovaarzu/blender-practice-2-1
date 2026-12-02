"""Download the sixteen already finished PBR sets beside this script; no painting required."""
from pathlib import Path
import urllib.request,json,hashlib,zipfile,tempfile,os
ROOT=Path(__file__).resolve().parent
assets=json.loads((ROOT/'Release_Assets_Manifest.json').read_text(encoding='utf-8'))
for item in assets:
 if not item['file'].startswith('PBR_'):continue
 print('Downloading',item['file'],flush=True)
 with tempfile.NamedTemporaryFile(suffix='.zip',delete=False) as t:tmp=Path(t.name)
 try:
  urllib.request.urlretrieve(item['download_url'],tmp)
  h=hashlib.sha256()
  with tmp.open('rb') as f:
   for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
  if h.hexdigest()!=item['sha256']:raise RuntimeError('SHA256 mismatch: '+item['file'])
  with zipfile.ZipFile(tmp) as z:
   for member in z.infolist():
    p=(ROOT/member.filename).resolve()
    if not p.is_relative_to(ROOT.resolve()):raise RuntimeError('Invalid ZIP path')
   z.extractall(ROOT)
 finally:tmp.unlink(missing_ok=True)
print('Finished PBR maps downloaded. Import_Finished_PBR_FBX.py reconnects them automatically.')
