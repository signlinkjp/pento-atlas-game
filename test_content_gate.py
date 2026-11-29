from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
f=read(D/'data-expanded.js');k=read(D/'knowledge.js');h=read(D/'heritage.js');r=json.loads((D/'IMPORT-REPORT.json').read_text())
assert len(f)==r['playable']==len(k) and set(k)=={x['code'] for x in f}
assert len(f)==len({x['code'] for x in f})
assert all(len(x['st'])==5 and len(k[x['code']])==4 for x in f)
assert f[:148]==read(D/'generation/base-v0170/data-expanded.js')
assert all(k[c]==v for c,v in read(D/'generation/base-v0170/knowledge.js').items())
assert len(h)==6 and sum(len(x['st']) for x in h)==18
for n in ['index.html','data-expanded.js','knowledge.js','locales.js','heritage.js','clear-art.js']:
 assert (D/n).read_bytes()==(D/'ios/PentoAtlas/Web'/n).read_bytes(),n
assert 'const ATLAS_PREVIEW=true;' not in (D/'ios/PentoAtlas/Web/index.html').read_text()
assert 'const ATLAS_PREVIEW=true;' not in (D/'ios/PentoAtlas/Web/data-expanded.js').read_text()
for item in json.loads((D/'FLAG-ASSET-MANIFEST.json').read_text()):
 p=D/'flag-sources'/(item['code'].lower()+'.svg');assert hashlib.sha256(p.read_bytes()).hexdigest()==item['local_sha256']
print('PASS content integrity',len(f),'countries',len(f)*5,'flag boards',len(f)*4,'flag cards, 148 base countries unchanged, native bundle matches')

art=read(D/'clear-art.js');assert set(art)=={x['code'] for x in f+h};assert all(w>0 and h>0 and src.startswith('data:image/png;base64,') for w,h,src in art.values());print('PASS 201 bundled result assets')
