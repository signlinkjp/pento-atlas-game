from pathlib import Path
from playwright.sync_api import sync_playwright
import os,shutil
D=Path(__file__).parent
html=(D/'PENTO-ATLAS-v0.29.0.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox'])
 c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='no-preference');c.set_offline(True)
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content(html)
 assert p.locator('#atlas-intro').count()==1 and p.locator('main').evaluate('el=>el.inert')
 p.wait_for_timeout(950);p.screenshot(path=str(D/'v0220-intro.png'))
 p.locator('#intro-skip').click();assert p.locator('#atlas-intro').count()==0 and not p.locator('main').evaluate('el=>el.inert')
 p.evaluate("save.sound=false;save.vibration=false;setPreviewPro(true);setLanguage('ja');openGame(FLAGS.findIndex(f=>f.code==='FR'),3,'classic');game.p.forEach(q=>{q.o=0;q.at=null});render()")
 assert p.locator('.board .texture,.rack .texture').count()==0 and not p.locator('button[onclick="hint()"]').count()
 # A wrong but geometrically valid placement stays monochrome.
 find='''()=>{for(let i=0;i<game.p.length;i++){let q=game.p[i],a=[Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))];for(let y=0;y<game.s.h;y++)for(let x=0;x<game.s.w;x++){if((x!==a[0]||y!==a[1])&&fitAt(i,x,y))return {i,wrong:[x,y],right:a}}}throw Error('no wrong fixture')}'''
 f=p.evaluate(find);i=f['i'];p.evaluate('([i,a])=>commitPlacement(i,...a)',[i,f['wrong']]);assert p.locator(f'.board [data-board-piece="{i}"] .mono-tile').count()==5 and p.locator('.board .flag-revealed').count()==0
 p.evaluate('([i,a])=>commitPlacement(i,...a)',[i,f['right']]);assert p.locator(f'.board [data-board-piece="{i}"].flag-revealed .texture').count()==5 and p.locator('.rack .texture,.board .guide').count()==0
 # Moving correct piece to wrong location reverts; undo restores; removal returns monochrome to rack.
 p.evaluate('([i,a])=>commitPlacement(i,...a)',[i,f['wrong']]);assert p.locator('.board .flag-revealed').count()==0
 p.evaluate('undoMove()');assert p.locator('.board .flag-revealed').count()==5
 p.evaluate('i=>{select(i);take()}',i);assert p.locator('.board .flag-revealed').count()==0 and p.locator(f'.rack [data-piece="{i}"] .mono-tile').count()==5
 # Actual mouse drag: ghost and preview never reveal, then all five cells appear on drop.
 def center(loc):
  r=loc.bounding_box();return [r['x']+r['width']/2,r['y']+r['height']/2]
 p.evaluate('i=>select(i)',i)
 dest=p.evaluate('''([i,a])=>{let g=boardGeom(),c=shape(game.p[i]),w=Math.max(...c.map(v=>v[0]))+1,h=Math.max(...c.map(v=>v[1]))+1;return [g.x+(a[0]+w/2)*g.sx,g.y+(a[1]+h/2)*g.sy]}''',[i,f['right']]);src=center(p.locator(f'.rack [data-piece="{i}"]'));p.mouse.move(*src);p.mouse.down();p.mouse.move(*dest,steps=10);p.wait_for_timeout(50);assert p.locator('.dragghost .mono-tile').count()==5 and p.locator('.dragghost .texture').count()==0 and p.locator('.board .flag-revealed').count()==0;p.mouse.up();assert p.locator('.board .flag-revealed .texture').count()==5
 # Put a second piece in a different wrong but free location and show both states together.
 fixture=p.evaluate('''i=>{for(let j=0;j<game.p.length;j++){if(j===i)continue;let q=game.p[j],a=[Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))];for(let y=0;y<game.s.h;y++)for(let x=0;x<game.s.w;x++)if((x!==a[0]||y!==a[1])&&fitAt(j,x,y))return [j,x,y]}throw Error('no second fixture')}''',i)
 p.evaluate('a=>commitPlacement(...a)',fixture);assert p.locator('.board .flag-revealed').count()==5 and p.locator('.board .filled .mono-tile').count()==5;p.screenshot(path=str(D/'v0220-mixed.png'),full_page=True)
 p.evaluate("goto('flags');openGame(FLAGS.findIndex(f=>f.code==='FR'),3,'classic')");assert p.locator('.board .flag-revealed').count()==5 and p.locator('.board .filled .mono-tile').count()==5 and p.locator('#atlas-intro').count()==0
 # All reference placements and orientation/translation mismatches across 975 boards.
 r=p.evaluate('''()=>{let pieces=0,orientations=0,wrong=0;for(const f of FLAGS)for(const s of f.st)for(const [n,pts] of s.pieces){let at=[Math.min(...pts.map(v=>v[0])),Math.min(...pts.map(v=>v[1]))],q={n,pts,o:0,at};if(!revealReference(q))throw Error(f.code+' '+n);pieces++;for(let o=0;o<8;o++){q.o=o;let reference=pts.map(v=>v.join(',')).sort().join('|'),actual=shape(q).map(([x,y])=>[x+at[0],y+at[1]].join(',')).sort().join('|');if(revealReference(q)!==(reference===actual))throw Error('orientation '+f.code);orientations++}q.o=0;q.at=[at[0]+1,at[1]];if(revealReference(q))throw Error('wrong position '+f.code);wrong++}return {pieces,orientations,wrong}}''')
 print('PASS reference piece cases',r)
 # Preserve any valid full tiling, including a non-reference mirrored master solution.
 p.evaluate("openGame(0,2,'classic');game.p.forEach(q=>{q.o=4;q.at=[game.s.w-1-Math.max(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))]});render()")
 assert p.evaluate('completed()&&game.p.some(q=>!revealReference(q))');p.evaluate('win()');assert p.locator('dialog[open] .result-art').count()==1;p.evaluate("$('dialog').close()")
 # Time attack and heritage retain their original pure monochrome rules; normal flag still uses textures.
 p.evaluate("startTime(0,0);game.p[0].o=0;commitPlacement(0,Math.min(...game.p[0].pts.map(v=>v[0])),Math.min(...game.p[0].pts.map(v=>v[1])))");assert p.locator('.board .flag-revealed').count()==0 and p.locator('.board .filled .mono-tile').count()==5
 p.evaluate("startHeritage(0,0,'classic');game.p[0].o=0;commitPlacement(0,Math.min(...game.p[0].pts.map(v=>v[0])),Math.min(...game.p[0].pts.map(v=>v[1])))");assert p.locator('.board .flag-revealed').count()==0 and p.locator('.board .filled .mono-tile').count()==5
 p.evaluate("openGame(0,0,'normal');hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}");assert p.locator('.board .filled .texture').count()==5
 # New document launch auto-dismisses; reduced-motion document omits intro.
 a=c.new_page();a.on('pageerror',lambda e:errors.append(str(e)));a.set_content(html);assert a.locator('#atlas-intro').count()==1;a.locator('#atlas-intro').wait_for(state='detached',timeout=5000);assert not a.locator('main').evaluate('el=>el.inert')
 rm=b.new_context(reduced_motion='reduce');z=rm.new_page();z.set_content(html);assert z.locator('#atlas-intro').count()==0
 assert not errors,errors;b.close()
print('PASS offline opening, skip, timeout, reduced motion, no replay; exact reference reveal, wrong mono, real mouse drag, move/undo/remove/resume, mirrored master clear, time/heritage/normal isolation')
