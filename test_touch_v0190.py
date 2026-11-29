from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.27.0.html').read_text());p.evaluate("save.sound=false;save.vibration=false;setPreviewPro(true);setLanguage('ja');openGame(FLAGS.findIndex(f=>f.code==='FR'),0,'normal');game.p.forEach(q=>{q.o=0;q.at=null});render()")
 assert p.evaluate('FLAGS.length===195&&HERITAGE.length===6&&game.p.length===4')
 p.screenshot(path=str(D/'touch-normal.png'),full_page=True)
 def dest(i,x,y,touch=False):
  return p.evaluate('''([i,x,y,t])=>{let g=boardGeom(),a=shape(game.p[i]),w=Math.max(...a.map(c=>c[0]))+1,h=Math.max(...a.map(c=>c[1]))+1;return [g.x+x*g.sx+w*g.sx/2,g.y+y*g.sy+(t?h*g.sy+25:h*g.sy/2)]}''',[i,x,y,touch])
 def xy(loc):
  r=loc.bounding_box();return [r['x']+r['width']/2,r['y']+r['height']/2]
 def canonical(i):return p.evaluate('i=>[Math.min(...game.p[i].pts.map(q=>q[0])),Math.min(...game.p[i].pts.map(q=>q[1]))]',i)
 a=canonical(0);src=xy(p.locator('[data-piece="0"]'));target=dest(0,*a);p.mouse.move(*src);p.mouse.down();p.mouse.move(*target,steps=12);assert p.locator('.drop-ok').count()==5;assert p.locator('.dragghost .tile').count()==5;p.mouse.up();assert p.evaluate('game.p[0].at')==a;assert p.locator('[data-piece="0"]').is_hidden()
 cell=p.locator('[data-board-piece="0"]').first;cell.click();assert p.evaluate('selected===0');p.locator('button[onclick="take()"]').click();assert p.evaluate('game.p[0].at===null');p.evaluate('undoMove()');assert p.evaluate('game.p[0].at')==a
 src=xy(p.locator('[data-board-piece="0"]').first);p.mouse.move(*src);p.mouse.down();p.mouse.move(2,4,steps=9);p.mouse.up();assert p.evaluate('game.p[0].at')==a
 session=p.context.new_cdp_session(p)
 def touch(typ,pt=None):session.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[] if pt is None else [{'x':pt[0],'y':pt[1]}]})
 a1=canonical(1);src=xy(p.locator('[data-piece="1"]'));target=dest(1,*a1,True);touch('touchStart',src)
 for k in range(1,13):touch('touchMove',[src[j]+(target[j]-src[j])*k/12 for j in range(2)])
 assert p.locator('.drop-ok').count()==5;touch('touchEnd');assert p.evaluate('game.p[1].at')==a1
 src=xy(p.locator('[data-board-piece="0"]').first);target=xy(p.locator('.rack'));p.mouse.move(*src);p.mouse.down();p.mouse.move(*target,steps=10);p.mouse.up();assert p.evaluate('game.p[0].at===null');p.evaluate('undoMove()');assert p.evaluate('game.p[0].at')==a
 p.evaluate('select(2)');p.locator('button[onclick="transform(\'rotate\')"]').click();assert p.evaluate('game.p[2].o===1');p.locator('button[onclick="transform(\'flip\')"]').click();assert p.evaluate('game.p[2].o!==1');p.evaluate('cyclePiece(1)');assert p.evaluate('selected===3')
 for _ in range(8):
  if p.evaluate("page!=='play'"):break
  p.evaluate("hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}")
 assert p.evaluate("save.wins['FR-0']===true");p.evaluate("document.querySelector('dialog').close();openGame(0,2,'classic')")
 assert p.locator('.texture').count()==0 and p.locator('button[onclick="hint()"]') .count()==0
 p.screenshot(path=str(D/'touch-classic.png'),full_page=True)
 assert p.evaluate('''()=>{let n=0;for(const f of [...FLAGS,...HERITAGE])for(let d=0;d<f.st.length;d++)for(const mode of ['normal','classic']){let s=f.st[d];game={f,d,s,mode,p:s.pieces.map(([n,pts])=>({n,pts,o:0,at:[Math.min(...pts.map(q=>q[0])),Math.min(...pts.map(q=>q[1]))]}))};if(!completed())return false;n++}return n===1986}''')
 p.evaluate("openGame(0,2,'normal')")
 for w in [320,390,430]:
  p.set_viewport_size({'width':w,'height':844})
  for l in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
   p.evaluate(f"setLanguage('{l}');save.size='xlarge';render()")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,l)
 assert not errors,errors;b.close()
print('PASS mouse drag, touch drag, preview, selection/removal, undo, invalid drop rollback, board-to-tray drag, rotate/flip, next, hint clear, classic, 1986 reference solutions, 27 layout checks')
