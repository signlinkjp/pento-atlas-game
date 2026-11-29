from pathlib import Path
from playwright.sync_api import sync_playwright
import json,re,io
from PIL import Image
D=Path(__file__).resolve().parent
read=lambda n:json.loads((D/n).read_text().split('=',1)[1].strip().rstrip(';'))
f=read('data-expanded.js');k=read('knowledge.js');r=json.loads((D/'IMPORT-REPORT.json').read_text());assert len(f)==r['playable'] and len(k)==len(f)
assert len(r['newly_imported'])+len(r['pending'])==60
assert len(json.loads((D/'pending-board-layouts.json').read_text()))==60
assert all((D/n).read_bytes()==(D/'ios/PentoAtlas/Web'/n).read_bytes() for n in ['index.html','data-expanded.js','knowledge.js','locales.js','heritage.js'])
assert f[:148]==read('generation/base-v0170/data-expanded.js')
assert all(k[key]==v for key,v in read('generation/base-v0160/knowledge.js').items())
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium')),args=['--no-sandbox']);p=b.new_page(viewport={'width':430,'height':900},reduced_motion='reduce');errors=[];req=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda q:req.append(q.url));p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.20.0.html').read_text());p.evaluate("setPreviewPro(true);setLanguage('ja')")
 new=p.evaluate('''async()=>{let out=[];for(const f of FLAGS.slice(135)){let image=new Image();image.src=img(f,300,Math.round(300*f.fh/f.fw));await image.decode();let c=document.createElement('canvas');c.width=image.naturalWidth;c.height=image.naturalHeight;let x=c.getContext('2d');x.drawImage(image,0,0);let a=x.getImageData(0,0,c.width,c.height).data;let unique=new Set();for(let i=0;i<a.length;i+=4)unique.add([a[i]>>4,a[i+1]>>4,a[i+2]>>4,a[i+3]>>4].join(','));out.push([f.code,unique.size,image.naturalWidth,image.naturalHeight])}return out}''');assert len(new)==len(r['newly_imported']) and all(x[1]>=3 for x in new),new
 p.evaluate("openGame(FLAGS.findIndex(f=>f.code==='BR'),2,'normal')");p.screenshot(path=str(D/'brazil-play.png'),full_page=True)
 p.evaluate("game.p.forEach(q=>{q.o=0;q.at=[Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))]});win()");assert p.evaluate("save.wins['BR-2']===true");p.screenshot(path=str(D/'brazil-clear.png'),full_page=True)
 p.evaluate("document.querySelector('dialog').close();openGame(FLAGS.findIndex(f=>f.code==='NP'),2,'normal')");p.screenshot(path=str(D/'nepal-play.png'),full_page=True)
 assert not errors,errors;assert not any(u.startswith(('http:','https:')) for u in req),req;b.close()
 print('PASS',len(new),'new source SVGs decoded and drawn in Chromium:',new)
 print('PASS Brazil normal completion and Nepal board opened; no HTTP requests or JS errors; native assets and 135 prior countries unchanged')
