from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce');c.set_offline(True);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={'pento-atlas-v1':JSON.stringify({lift:0,snap:0,lang:'ja'})};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.27.0.html').read_text())
 assert p.evaluate('save.lift===2&&save.snap===2&&TOUCH_LIFT===2&&TOUCH_SNAP===2')
 p.evaluate("save.sound=false;save.vibration=false;setPreviewPro(true);goto('settings')")
 assert p.locator('select').count()==1 and '回数無制限' in p.locator('body').inner_text()
 for lang in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  p.evaluate(f"setLanguage('{lang}');goto('settings')")
  assert p.locator('.playguide p').count()==4
  if lang!='ja' and lang!='en':assert 'Hints are unlimited' not in p.locator('.playguide').inner_text()
 p.evaluate("setLanguage('ja');openGame(FLAGS.findIndex(f=>f.code==='FR'),3,'classic');game.p.forEach(q=>{q.o=0;q.at=null});render()")
 session=c.new_cdp_session(p)
 def touch(typ,pts):session.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':0} for x,y in pts]})
 def center(loc):
  r=loc.bounding_box();return [r['x']+r['width']/2,r['y']+r['height']/2]
 def prepare():
  p.evaluate('''()=>{game.p.forEach(q=>{q.o=0;q.at=null});let q=game.p[0];commitPlacement(0,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])));select(0)}''')
 def source():return center(p.locator('[data-board-piece="0"]').first)
 for mode in ['classic','normal']:
  p.evaluate(f"openGame(FLAGS.findIndex(f=>f.code==='FR'),3,'{mode}')")
  for target in ['.selectedname','.trayhead button:last-child','.rack']:
   prepare();src=source();dest=center(p.locator(target));assert dest[1]<844,(target,dest)
   touch('touchStart',[src]);touch('touchMove',[dest]);p.wait_for_timeout(50)
   assert p.evaluate('dragging.returning&&dragging.target===null'),(mode,target)
   assert p.locator('.trayhead.return-target').count()==1
   if mode=='classic' and target=='.selectedname':p.screenshot(path=str(D/'v0230-return.png'))
   touch('touchEnd',[]);assert p.evaluate('game.p[0].at===null&&selected===0&&dragging===null'),(mode,target)
   assert p.locator('.rack [data-piece="0"]').is_visible()
   p.evaluate('undoMove()');assert p.evaluate('!!game.p[0].at')
 # Mouse return and cancellation do not inadvertently remove.
 prepare();src=source();dest=center(p.locator('.selectedname'));p.mouse.move(*src);p.mouse.down();p.mouse.move(*dest,steps=6);p.mouse.up();assert p.evaluate('game.p[0].at===null')
 prepare();src=source();touch('touchStart',[src]);touch('touchMove',[dest]);touch('touchCancel',[]);assert p.evaluate('!!game.p[0].at')
 # Strong snap is still active even when old preferences are altered in memory.
 p.evaluate('save.lift=0;save.snap=0;game.p.forEach(q=>q.at=null);render()');assert p.evaluate('nearestDrop(0,-.7,0)?.[0]===0')
 # Unlimited hints, normal: clear consecutive boards with hints and explicit test placements; no-hint remains disabled.
 for d in [0,2,3]:
  p.evaluate(f"openGame(FLAGS.findIndex(f=>f.code==='FR'),{d},'normal');game.p.forEach(q=>q.at=null);render()")
  n=p.evaluate('game.p.length')
  for _ in range(n):p.evaluate("hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}")
  assert p.locator('dialog[open] .result-art').count()==1;p.evaluate("$('dialog').close()")
 p.evaluate("openGame(0,0,'classic');game.p.forEach(q=>q.at=null);hint();render()")
 assert p.evaluate('game.p.every(q=>q.at===null)') and not p.locator('button[onclick="hint()" ]').count()
 p.evaluate("goto('settings')");p.screenshot(path=str(D/'v0230-settings.png'),full_page=True)
 assert not errors,errors;b.close()
print('PASS migrated weak settings to strongest; no selectors; 9-language hint/return guidance; 6 touch return cases; mouse return; undo; cancel; unlimited normal hints across 3 boards; classic no hints')
