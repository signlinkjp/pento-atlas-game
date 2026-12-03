from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil,os
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.29.0.html').read_text());p.evaluate("save.sound=false;save.vibration=false;setPreviewPro(true);setLanguage('ja');openGame(FLAGS.findIndex(f=>f.code==='FR'),0,'normal');game.p.forEach(q=>{q.o=0;q.at=null});render()")
 assert p.locator('.actionrow button').count()==5
 assert p.locator('.actionrow button[onclick="undoMove()"]').is_disabled()
 assert p.evaluate('save.lift===2&&save.snap===2&&TOUCH_LIFT===2&&TOUCH_SNAP===2')
 p.locator('.playtools summary').click();assert not p.locator('.playtools select').count()
 assert p.evaluate("nearestDrop(0,-.7,0)?.[0]===0")
 session=p.context.new_cdp_session(p)
 def touch(typ,pts):session.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':a,'y':b,'id':i} for i,(a,b) in enumerate(pts)]})
 def xy(loc):
  r=loc.bounding_box();return [r['x']+r['width']/2,r['y']+r['height']/2]
 p.evaluate("$('.playtools').open=false")
 src=xy(p.locator('[data-piece="0"]'));dst=[src[0],src[1]-12]
 touch('touchStart',[src]);touch('touchMove',[dst]);assert p.locator('.dragghost').count()==1
 assert p.evaluate("Math.abs(dragging.latest.clientY-$('.dragghost').getBoundingClientRect().top-dragging.h*dragging.geom.sy-25)<1")
 touch('touchCancel',[]);assert p.evaluate('game.p[0].at===null&&dragging===null')
 # Clear one piece, visible Undo restores it in the standard mode.
 p.evaluate("hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}");assert p.locator('.actionrow button[onclick="undoMove()"]').is_enabled();p.locator('.actionrow button[onclick="undoMove()"]').click();assert p.evaluate('game.p.every(q=>q.at===null)')
 # Pinch then release should never place a piece.
 p.evaluate("openGame(0,2,'classic');game.p.forEach(q=>q.at=null);render()")
 r=p.locator('.board').bounding_box();cx=r['x']+r['width']/2;cy=r['y']+r['height']/2
 touch('touchStart',[(cx-20,cy),(cx+20,cy)]);touch('touchMove',[(cx-32,cy),(cx+32,cy)]);touch('touchEnd',[]);assert p.evaluate('boardZoom>1&&game.p.every(q=>q.at===null)')
 p.evaluate('zoomBoard(1-boardZoom)');assert p.evaluate('boardZoom===1&&document.querySelector(".boardwrap").scrollLeft===0')
 for width,height in [(320,568),(375,667),(390,844),(430,932)]:
  p.set_viewport_size({'width':width,'height':height})
  for l in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
   p.evaluate(f"setLanguage('{l}');save.size='xlarge';render()")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,l)
   assert p.evaluate('''()=>[...document.querySelectorAll('.rack .piece:not(.placed)')].every(e=>{let a=e.getBoundingClientRect(),b=e.querySelector('.mini').getBoundingClientRect();return b.top>=a.top-.5&&b.bottom<=a.bottom+.5&&b.left>=a.left-.5&&b.right<=a.right+.5})'''),(width,l,'tile overflow')
 p.set_viewport_size({'width':390,'height':844});p.evaluate("setLanguage('ja');save.size='normal';openGame(0,2,'classic')");p.screenshot(path=str(D/'touch-v0200-classic.png'),full_page=True)
 p.evaluate("openGame(0,2,'normal')");p.screenshot(path=str(D/'touch-v0200-normal.png'),full_page=True)
 p.locator('.playtools summary').click();p.screenshot(path=str(D/'touch-v0200-controls.png'),full_page=True)
 assert not errors,errors;b.close()
print('PASS fixed strongest lift/snap, actual touch lift offset, cancelled touch rollback, visible Undo, pinch/no accidental placement, zoom reset, 36 locale/viewport XL checks')
