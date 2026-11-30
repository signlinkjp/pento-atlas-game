from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox','--disable-dev-shm-usage']);c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce');c.set_offline(True);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.28.0.html').read_text());p.evaluate('save.sound=false;save.vibration=false;setPreviewPro(true);openGame(0,1,"normal")')
 def snapshot():return p.evaluate('JSON.stringify([game.p,save,moveHistory,localStorage.getItem(K)])')
 def verify_hint():
  assert p.evaluate('''()=>{const a=[...document.querySelectorAll('.hint-mark')].map(e=>[+e.parentElement.dataset.x,+e.parentElement.dataset.y].join(',')).sort();return JSON.stringify(a)===JSON.stringify(game.p[selected].pts.map(v=>v.join(',')).sort())}''')
  assert p.locator('.hint-mark').count()==5
 before=snapshot()
 for _ in range(35):p.locator('button[onclick="hint()"] ').click();assert snapshot()==before;verify_hint()
 assert p.evaluate('page==="play"&&!completed()&&!moveHistory.length')
 p.screenshot(path=str(D/'v0260-hint.png'))
 p.evaluate("transform('rotate')");verify_hint();p.evaluate("transform('flip')");verify_hint()
 p.evaluate('cyclePiece(1)');assert p.locator('.hint-mark').count()==0
 # Fill canonical targets manually after each hint: only the last real placement may clear.
 p.evaluate('game.p.forEach(q=>{q.at=null;q.o=0});render();select(0)')
 for j in range(6):
  before=snapshot();p.locator('button[onclick="hint()"] ').click();assert snapshot()==before;verify_hint();assert p.evaluate('page==="play"')
  p.evaluate('''()=>{const i=selected,q=game.p[i];commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}''')
  if j<5:assert p.locator('.hint-mark').count()==0 and p.evaluate('page==="play"')
 assert p.locator('dialog[open] .result-art').count()==1;p.evaluate("$('dialog').close()")
 # A misplaced piece occupying the hint region is not removed or rotated by hint.
 p.evaluate('openGame(1,0,"normal");game.p.forEach(q=>{q.o=0;q.at=null});{const q=game.p[0],target=new Set(game.p[1].pts.map(v=>v.join(\',\')));let found=false;for(let y=0;y<game.s.h&&!found;y++)for(let x=0;x<game.s.w&&!found;x++)if(fitAt(0,x,y)&&shape(q).some(([a,b])=>target.has(`${a+x},${b+y}`))){commitPlacement(0,x,y);found=true}if(!found)throw Error(\'missing overlap fixture\')}select(1)')
 assert p.evaluate('game.p[0].at&&game.p[1].pts.some(([x,y])=>occ().get(`${x},${y}`)?.i===0)')
 before=snapshot();p.evaluate('hint()');assert snapshot()==before;verify_hint()
 p.evaluate('openGame(0,0,"classic")');before=snapshot();p.evaluate('hint()');assert snapshot()==before and p.locator('.hint-mark').count()==0 and p.locator('button[onclick="hint()"]').count()==0
 p.evaluate('startTime(0,0)');before=snapshot();p.evaluate('hint()');assert snapshot()==before and p.locator('.hint-mark').count()==0
 p.evaluate('startHeritage(0,0,"normal")');before=snapshot();p.evaluate('hint()');assert snapshot()==before;verify_hint()
 for lang in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  p.evaluate(f"setLanguage('{lang}');goto('settings');save.size='xlarge';render()")
  text=p.locator('.playguide p').nth(2).inner_text()
  assert '自動配置' not in text and 'by placing' not in text
  if lang not in ['ja','en']:assert 'Hints are unlimited' not in text
  for w in [320,390,430]:
   p.set_viewport_size({'width':w,'height':844});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,w)
  p.evaluate('choose(0);chosenMode="normal";render()');assert 'A hint places' not in p.locator('main').inner_text()
  p.evaluate('openGame(0,0,"normal");hint()');verify_hint()
  if lang not in ['ja','en']:assert 'Hint: highlighted' not in p.locator('.status').inner_text()
 # all reference/reflection checks unchanged
 n=p.evaluate('''()=>{let n=0;for(const f of [...FLAGS,...HERITAGE])for(let d=0;d<f.st.length;d++)for(const mode of ['normal','classic'])for(const o of [0,4]){let s=f.st[d];game={f,d,s,mode,p:s.pieces.map(([n,pts])=>({n,pts,o,at:[o?s.w-1-Math.max(...pts.map(v=>v[0])):Math.min(...pts.map(v=>v[0])),Math.min(...pts.map(v=>v[1]))]}))};if(!completed())throw Error(f.code);game.p[0].at=null;if(completed())throw Error('incomplete');n++}return n}''');assert n==3972
 assert not errors,errors;b.close()
print('PASS 35 repeat hints without state/history/storage mutation; exact five-cell overlay; rotate/flip; selected change; manual six-piece auto-clear; existing placement preserved; no hint classic/time; heritage; 9 language UI; 3972 completion cases; no JS exceptions')
