from pathlib import Path
from playwright.sync_api import sync_playwright
import json
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce');c.set_offline(True);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.29.0.html').read_text());p.evaluate("save.sound=false;save.vibration=false;setPreviewPro(true);setLanguage('ja');openGame(FLAGS.findIndex(f=>f.code==='FR'),3,'classic');game.p.forEach(q=>{q.o=0;q.at=null});render()")
 # selection stays in DOM; piece geometry is not rebuilt.
 assert p.evaluate('''()=>{let el=$('.board .cell');select(1);return el===$('.board .cell')&&$('.rack [data-piece="1"]').classList.contains('chosen')}''')
 # Simulate sub-cell finger movements: ghost position tracks pixels, never jumps to snap coordinates.
 def center(el):
  r=el.bounding_box();return (r['x']+r['width']/2,r['y']+r['height']/2)
 dest=p.evaluate('''()=>{const g=boardGeom(),q=game.p[0],c=shape(q),w=Math.max(...c.map(v=>v[0]))+1,h=Math.max(...c.map(v=>v[1]))+1,x=Math.min(...q.pts.map(v=>v[0])),y=Math.min(...q.pts.map(v=>v[1]));return [g.x+(x+w/2)*g.sx,g.y+(y+h/2)*g.sy]}''')
 src=center(p.locator('[data-piece="0"]'));p.mouse.move(*src);p.mouse.down();p.mouse.move(*dest,steps=8);p.wait_for_timeout(40)
 assert p.locator('.drop-ok').count()==5
 x0=p.locator('.dragghost').bounding_box()['x'];p.mouse.move(dest[0]+3,dest[1]);p.wait_for_timeout(40);x1=p.locator('.dragghost').bounding_box()['x'];assert abs(x1-x0-3)<.2,(x0,x1)
 assert p.locator('.drop-ok').count()==5
 p.mouse.up();assert p.evaluate('!!game.p[0].at')
 # Verify all individual piece perimeter edges are present, and internal edges absent.
 p.evaluate('''()=>{for(let i=1;i<3;i++){let q=game.p[i];commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}}''')
 assert p.evaluate('''()=>{const m=occ();for(const el of document.querySelectorAll('.board .filled')){let x=+el.dataset.x,y=+el.dataset.y,i=+el.dataset.boardPiece;for(const [dx,dy,k] of [[0,-1,'t'],[1,0,'r'],[0,1,'b'],[-1,0,'l']])if(!!el.style.getPropertyValue('--e'+k)!==(m.get(`${x+dx},${y+dy}`)?.i!==i))return false;}return true}''')
 p.screenshot(path=str(D/'v0210-classic-placed.png'),full_page=True)
 p.evaluate("openGame(FLAGS.findIndex(f=>f.code==='JP'),3,'normal');for(let i=0;i<3;i++){hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}}")
 assert p.locator('.board .filled .texture').count()==15
 p.screenshot(path=str(D/'v0210-normal-placed.png'),full_page=True)
 # Decode every bundled result bitmap and assert exact dimensions.
 r=p.evaluate('''async()=>{let n=0;for(const f of [...FLAGS,...HERITAGE]){const [w,h,src]=CLEAR_ART[f.code],im=new Image();im.src=src;await im.decode();if(im.naturalWidth!==w||im.naturalHeight!==h)throw Error(f.code);n++}return n}''');assert r==201
 # Actual clear dialog and eager PNG rendering for representative flags and both modes.
 for code in ['JP','FR','BT','MX','NP','BR','VA','ZA']:
  for mode in ['normal','classic']:
   p.evaluate('''([code,mode])=>{openGame(FLAGS.findIndex(f=>f.code===code),0,mode);game.p.forEach(q=>{q.o=0;q.at=[Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))]});win()}''',[code,mode]);p.wait_for_function("document.querySelector('dialog[open] .result-art')?.naturalWidth>0")
   assert p.evaluate('''()=>{const el=$('.result-art');return el.complete&&el.src.startsWith('data:image/png')&&el.loading==='eager'&&el.getBoundingClientRect().height>0}''')
   if code=='MX' and mode=='normal':p.screenshot(path=str(D/'v0210-clear.png'),full_page=True)
   p.evaluate("$('dialog').close()")
 assert not errors,errors;b.close()
print('PASS in-place selection; pixel-following drag (3 px delta) vs snap preview; per-piece perimeter edges; artwork preserved; 201 result PNG decodes; 16 representative clear dialogs offline')
