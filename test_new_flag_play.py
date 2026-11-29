from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil,os
D=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.27.0.html').read_text());p.evaluate("setPreviewPro(true);setLanguage('ja')")
 for c in ['ES','MX','BT','VA']:
  p.evaluate(f"openGame(FLAGS.findIndex(f=>f.code==='{c}'),0,'normal')")
  assert p.locator('.guide .texture').count()>0
  for _ in range(12):
   if p.evaluate('page!==\'play\''):break
   p.evaluate("hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}")
  assert p.evaluate(f"save.wins['{c}-0']===true")
  if c=='MX':p.screenshot(path=str(D/'mexico-clear.png'),full_page=True)
  p.evaluate("document.querySelector('dialog').close()")
 p.evaluate("openGame(FLAGS.findIndex(f=>f.code==='AF'),0,'normal')");assert '旧イスラム共和国' in p.locator('.flagcontext').inner_text()
 assert not errors,errors;b.close()
print('PASS 4 newly integrated complex flag stages completed with hints and explicit test placements; AF context visible; no JS errors')
