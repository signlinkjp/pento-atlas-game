from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
s=(D/'PENTO-ATLAS-v0.28.0.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox','--disable-dev-shm-usage']);c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce');p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content(s);p.evaluate('save.sound=false;save.vibration=false;persist();')
 assert p.locator('.resume-button').is_disabled()
 # Reproduce full mirrored Japan 6-piece solution: old artwork equality would have failed.
 for mode in ['normal','classic']:
  p.evaluate(f"openGame(0,1,'{mode}');game.p.forEach(q=>{{q.o=4;q.at=null}});for(let i=0;i<5;i++){{let q=game.p[i];commitPlacement(i,game.s.w-1-Math.max(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}};select(5)")
  assert p.evaluate('game.p.some(q=>q.at&&!exact(q))')
  # actual final mouse drag from rack to geometry target
  dest=p.evaluate('''()=>{const g=boardGeom(),q=game.p[5],a=shape(q),w=Math.max(...a.map(v=>v[0]))+1,h=Math.max(...a.map(v=>v[1]))+1,x=game.s.w-1-Math.max(...q.pts.map(v=>v[0])),y=Math.min(...q.pts.map(v=>v[1]));return [g.x+(x+w/2)*g.sx,g.y+(y+h/2)*g.sy]}''')
  r=p.locator('[data-piece="5"]').bounding_box();src=[r['x']+r['width']/2,r['y']+r['height']/2];p.mouse.move(*src);p.mouse.down();p.mouse.move(*dest,steps=10);p.wait_for_timeout(60);assert p.locator('.drop-ok').count()==5;p.mouse.up();p.wait_for_function("$('dialog').open&&!!$('.result-art')");assert p.evaluate("page==='home'&&winsFor(game.mode)['JP-1']&&!save.games[key()]");p.evaluate("$('dialog').close()")
 # reject overlap and incomplete; auto clear after manual placement using hints without extra click
 p.evaluate("openGame(0,1,'normal');game.p.forEach(q=>q.at=null);game.p.forEach(q=>q.o=0);render();commitPlacement(0,Math.min(...game.p[0].pts.map(q=>q[0])),Math.min(...game.p[0].pts.map(q=>q[1])))")
 assert p.evaluate("!completed()&&!fitAt(1,-1,0)&&page==='play'")
 for _ in range(5):p.evaluate("hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}")
 assert p.evaluate("page==='home'&&$('dialog').open");p.evaluate("$('dialog').close()")
 # recover a legacy fully-filled board; no silent reset
 p.evaluate("save.games['JP-1']=FLAGS[0].st[1].pieces.map(([n,pts])=>({o:4,at:[FLAGS[0].st[1].w-1-Math.max(...pts.map(v=>v[0])),Math.min(...pts.map(v=>v[1]))]}));save.lastBoard={kind:'games',id:'JP-1'};goto('home')")
 p.locator('.resume-button').click();assert p.evaluate("$('dialog').open&&page==='home'&&!save.games['JP-1']");p.evaluate("$('dialog').close()")
 # resume most recent mode and difficulty; persist exact state
 p.evaluate("openGame(0,0,'normal');hint();openGame(1,3,'classic');game.p[0].o=0;commitPlacement(0,Math.min(...game.p[0].pts.map(q=>q[0])),Math.min(...game.p[0].pts.map(q=>q[1])));goto('home')")
 assert 'フランス' in p.locator('.resume-caption').inner_text();p.screenshot(path=str(D/'v0250-home.png'))
 raw=p.evaluate("localStorage.getItem(K)");p.locator('.resume-button').click();assert p.evaluate("game.f.code==='FR'&&game.d===3&&game.mode==='classic'&&!!game.p[0].at")
 p.evaluate("goto('home');save.lastBoard=null;persist();render()")
 assert p.evaluate("resumeTarget().f.code==='FR'")
 # settings back from play and privacy; language changes must not change destination
 p.evaluate("resumeGame();goto('settings')");assert p.locator('#lang').inner_text()=='←';p.locator('select').select_option('fr');p.locator('button[onclick=\"goto(\'privacy\')\"]').click();p.locator('#lang').click();assert p.evaluate("page==='settings'");p.locator('.settings-back').click();assert p.evaluate("page==='play'&&game.f.code==='FR'&&!!game.p[0].at")
 p.evaluate("goto('home');setLanguage('ja');goto('settings')");p.screenshot(path=str(D/'v0250-settings.png'),full_page=True);p.locator('#lang').click();assert p.evaluate("page==='home'")
 for lang in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  p.evaluate(f"setLanguage('{lang}');save.size='xlarge';render()")
  labels=p.locator('.homecard strong').all_inner_texts();assert len(labels)==8
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,labels)
  if lang=='ja':assert labels==['国旗パズル','パスポート','世界地図・国旗図鑑','世界クイズ','旅のメダル','ペントミノマスター','タイムアタック','世界遺産パズル'],labels
  if lang not in ['ja','en']:assert p.evaluate("$('.resume-button').textContent.includes(tx('Resume game'))&&tx('Resume game')!=='Resume game'")
  p.evaluate("goto('settings')");assert p.locator('.settings-back').is_visible();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('.settings-back').click()
 # PRO heritage resume; FREE locked boards not resumed; time attack not resumable
 p.evaluate("setPreviewPro(true);startHeritage(0,0,'classic');game.p[0].o=0;commitPlacement(0,Math.min(...game.p[0].pts.map(q=>q[0])),Math.min(...game.p[0].pts.map(q=>q[1])));goto('home')");assert p.evaluate("resumeTarget().kind==='heritageGames'");p.locator('.resume-button').click();assert p.evaluate("game.f.code==='H-fuji'&&!!game.p[0].at")
 p.evaluate("startTime(0,0);goto('home')");assert p.evaluate("resumeTarget().kind==='heritageGames'");p.evaluate("setPreviewPro(false);goto('home')");assert p.evaluate("resumeTarget().kind==='games'")
 # all 1986 reference and reflected configurations; incomplete invalid
 result=p.evaluate('''()=>{let n=0;for(const f of [...FLAGS,...HERITAGE])for(let d=0;d<f.st.length;d++)for(const mode of ['normal','classic'])for(const o of [0,4]){let s=f.st[d];game={f,d,s,mode,p:s.pieces.map(([n,pts])=>({n,pts,o,at:[o?s.w-1-Math.max(...pts.map(v=>v[0])):Math.min(...pts.map(v=>v[0])),Math.min(...pts.map(v=>v[1]))]}))};if(!completed())throw Error(f.code+'-'+d+'-'+mode+'-'+o);game.p[0].at=null;if(completed())throw Error('incomplete');n++}return n}''');assert result==3972
 assert not errors,errors;print('PASS Japan 6-piece mirrored final real mouse drag both modes; 5 hinted manual placements after one placed; legacy full save auto-clear; resume flags/heritage/access; settings back/language; 9 localized home and settings XL; 3972 reference/reflected completion checks plus incomplete rejection; no JS exceptions')
 b.close()
