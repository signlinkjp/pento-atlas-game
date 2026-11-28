"""Prepare remaining 60 boards, then import local national-flag SVGs; no network or publishing."""
from pathlib import Path
from fractions import Fraction
import argparse,json,math,random,re,io,hashlib,shutil,base64
from defusedxml import ElementTree as ET
from xml.etree import ElementTree as XML
from PIL import Image
import cairosvg
D=Path(__file__).resolve().parent; BASE=D/'generation/base-v0160'; G=D/'generation/engine'
def readjs(p): return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
def writejs(p,name,value):p.write_text('const '+name+'='+json.dumps(value,ensure_ascii=False,separators=(',',':'))+';\n')
old=readjs(BASE/'data-expanded.js'); oldknowledge=readjs(BASE/'knowledge.js')
exec((G/'generate.py').read_text().split('flags=')[0])
s=(G/'expand.py').read_text();exec('def sig('+s.split('def sig(')[1].split('for f in old:')[0])
s=(G/'expand_v070.py').read_text();exec(s[s.index('import random\nsrc='):s.index('for i,f in enumerate(records):')].replace("(D/'generate.py')","(G/'generate.py')"))
regions=dict(A='アジア',E='ヨーロッパ',F='アフリカ',N='北中米・カリブ海',S='南アメリカ',O='オセアニア')
rows={}; cards={}
for line in (D/'pending-countries.tsv').read_text().splitlines():
    c,ja,en,cap,ce,r,lon,lat,*k=line.split('|');assert len(k)==8 and c not in rows
    rows[c]=dict(code=c,ja=ja,en=en,cap=cap,capen=ce,region=regions[r],coord=[float(lon),float(lat)])
    cards[c]=[k[i:i+2] for i in range(0,8,2)]
assert len(old)==135 and len(rows)==60 and not set(rows)&{f['code'] for f in old}
seen={sig(b['w'],b['h'],b['pieces']) for f in old for b in f['st']};assert len(seen)==675
p=D/'pending-board-layouts.json'
if p.exists(): layouts=json.loads(p.read_text())
else:
    layouts={}
    for i,c in enumerate(rows):
        layouts[c]=[]
        # More varied initial rectangle: after 5x5 exhaustion the generator can use 5x6.
        for d,(w,h) in enumerate([(5,5),(6,5),(10,6),(8,5),(10,5)]):
            pieces=generate_unique(w,h,1700000+i*1000+d*100,seen)
            if not pieces and d==0:
                w,h=5,6;pieces=generate_unique(w,h,1700000+i*1000+d*100,seen)
            if not pieces:raise RuntimeError(f'no unique layout: {c} {d}')
            seen.add(sig(w,h,pieces));layouts[c].append(dict(w=w,h=h,pieces=pieces))
        print('LAYOUT',c,flush=True)
    p.write_text(json.dumps(layouts,separators=(',',':'))+'\n')
# Verify independently of generator search; retain all 60 prepared layouts even if their assets are absent.
seen={sig(b['w'],b['h'],b['pieces']) for f in old for b in f['st']}
assert set(layouts)==set(rows)
for c,boards in layouts.items():
    assert len(boards)==5
    for b in boards:
        w,h,parts=b['w'],b['h'],b['pieces']; flat=[tuple(q) for _,cells in parts for q in cells]
        assert len(flat)==w*h==len(set(flat)) and set(flat)=={(x,y) for x in range(w) for y in range(h)}
        assert len(parts)==len({n for n,_ in parts}) and all(len(cells)==5 and norm(cells) in orientations(P[n]) for n,cells in parts)
        k=sig(w,h,parts);assert k not in seen;seen.add(k)
assert len(seen)==975
print('PASS 300 pending layouts, 975 total distinct exact covers',flush=True)
XML.register_namespace('', 'http://www.w3.org/2000/svg'); XML.register_namespace('xlink','http://www.w3.org/1999/xlink')
# Only static vector geometry. Refuse external references, active content and unknown styles.
allowed={'svg','g','defs','path','rect','circle','ellipse','polygon','polyline','line','use','clipPath','mask','linearGradient','radialGradient','stop','pattern','symbol','title','desc','metadata','switch','text','tspan','style','image'}
num=r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
def normalize_svg(path):
    root=ET.fromstring(path.read_bytes());assert root.tag=='{http://www.w3.org/2000/svg}svg'
    # remove metadata; all remaining nodes must be SVG geometry only
    for parent in root.iter():
        for child in list(parent):
            if child.tag.split('}')[-1] in ('metadata','title','desc'):parent.remove(child)
    for e in root.iter():
        tag=e.tag.split('}')[-1];assert e.tag.startswith('{http://www.w3.org/2000/svg}') and tag in allowed, (path,tag)
        if tag=='style':
            css=''.join(e.itertext());assert not re.search(r'@import|javascript:|expression\(',css,re.I),(path,'unsafe stylesheet')
            for target in re.findall(r'url\(\s*[\'\"]?([^\)\'\"]+)',css,flags=re.I):assert target.strip().startswith('#'),(path,target)
        for a,v in e.attrib.items():
            name=a.split('}')[-1]; assert not name.lower().startswith('on') and name not in ('base','src'),(path,name)
            if name=='href':
                if tag=='image':
                    assert v.startswith('data:image/png;base64,'),(path,'only local embedded PNG permitted')
                    raw=base64.b64decode(v.split(',',1)[1],validate=True);assert len(raw)<5_000_000
                    with Image.open(io.BytesIO(raw)) as im:
                        assert im.format=='PNG' and 0<im.width<=2048 and 0<im.height<=2048
                        im.verify()
                else:assert v.startswith('#'),(path,v)
            for target in re.findall(r'url\(\s*[\'\"]?([^\)\'\"]+)',v,flags=re.I):assert target.strip().startswith('#'),(path,target)
            assert not re.search(r'@import|javascript:|expression\(',v,re.I),(path,v)
    if 'viewBox' in root.attrib:x,y,w,h=map(float,re.findall(num,root.attrib['viewBox']))
    else:
        x=y=0;w,h=[float(re.match(num,root.attrib[k]).group()) for k in ['width','height']]
    assert 0<w<1e7 and 0<h<1e7
    # use simple dimensions with unchanged aspect; preserve source's actual viewBox
    ratio=Fraction(w/h).limit_denominator(100)
    fw,fh=(ratio.numerator,ratio.denominator) if abs(float(ratio)-w/h)<1e-9 else (round(w/h,6),1)
    root.set('viewBox',f'{x} {y} {w} {h}');root.set('width',str(fw));root.set('height',str(fh));root.set('x','0');root.set('y','0');root.set('preserveAspectRatio','xMidYMid meet')
    # SVGs are embedded in separate image data URLs by the engine, so local IDs cannot clash across flags.
    return fw,fh,XML.tostring(root,encoding='unicode')
def tiles_for(f,b):
    w,h=b['w'],b['h'];fw,fh=f['fw'],f['fh']
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*20}" height="{h*20}" viewBox="0 0 {fw} {fh}" preserveAspectRatio="xMidYMid meet"><rect width="{fw}" height="{fh}" fill="#e5e7eb"/>{f["svg"]}</svg>'
    im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGBA')
    def sign(t):return hashlib.sha256(bytes(v//32 for pix in t.resize((5,5),Image.Resampling.NEAREST).getdata() for v in pix)).hexdigest()[:16]
    tiles=[]
    for y in range(h):
        for x in range(w):
            tile=im.crop((x*20,y*20,x*20+20,y*20+20));t8=[]
            for o in range(8):
                t=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if o&4 else tile
                for _ in range(o&3):t=t.transpose(Image.Transpose.ROTATE_270)
                t8.append(sign(t))
            tiles.append(t8)
    return tiles
ap=argparse.ArgumentParser();ap.add_argument('--assets',type=Path,default=D/'flag-sources');ap.add_argument('--approved',type=Path,default=D/'approved-assets.txt');ap.add_argument('--require-all',action='store_true');args=ap.parse_args()
approved={x.strip().upper() for x in args.approved.read_text().splitlines() if x.strip() and not x.startswith('#')}; assert approved<=set(rows)
stable=readjs(D/'generation/base-v0170/data-expanded.js');stableknowledge=readjs(D/'generation/base-v0170/knowledge.js');assert stable[:135]==old
records=list(stable);knowledge=dict(stableknowledge);imported=[f['code'] for f in stable[135:]]
assert set(imported)<=approved, 'approval list must retain all existing 13 imports' 
for c,meta in rows.items():
    if c not in approved or c in imported:continue
    src=args.assets/(c.lower()+'.svg'); assert src.is_file(),src
    fw,fh,svg=normalize_svg(src);f=dict(meta,fw=fw,fh=fh,svg=svg,st=[])
    for b in layouts[c]:f['st'].append(dict(b,tiles=tiles_for(f,b)))
    records.append(f);knowledge[c]=cards[c];imported.append(c);print('IMPORT',c,flush=True)
if args.require_all and len(imported)!=60:raise RuntimeError('not all 60 assets approved; no runtime files written')
assert records[:len(stable)]==stable and all(knowledge[k]==v for k,v in stableknowledge.items())
writejs(D/'data-expanded.js','FLAGS',records);writejs(D/'knowledge.js','KNOWLEDGE',knowledge)
# Current UI/locales are kept unchanged when adding new content.
s=(D/'index.html').read_text()
assert 'v0.18.0' in s
for n in ['index.html','data-expanded.js','knowledge.js','locales.js','heritage.js']:shutil.copy2(D/n,D/'ios/PentoAtlas/Web'/n)
for n in ['data-expanded.js','locales.js','knowledge.js','heritage.js']:
    s=s.replace(f'<script src="{n}"></script>','<script>'+('const ATLAS_PREVIEW=true;\n' if n=='data-expanded.js' else '')+(D/n).read_text()+'</script>')
(D/'PENTO-ATLAS-v0.18.0.html').write_text(s)
(D/'IMPORT-REPORT.json').write_text(json.dumps({'playable':len(records),'newly_imported':imported,'pending':sorted(set(rows)-set(imported)),'prepared_pending_layouts':300,'prepared_pending_cards':240},indent=2)+'\n')
print('PASS runtime countries',len(records),'new',len(imported),'pending',60-len(imported),flush=True)
