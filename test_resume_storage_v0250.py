from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
s=(D/'PENTO-ATLAS-v0.28.0.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox','--disable-dev-shm-usage']);c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce');p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 # Mock storage, but recreate a fresh document with serialized state to test restart recovery.
 def newdoc(raw=None):
  q=c.new_page();q.on('pageerror',lambda e:errors.append(str(e)));q.evaluate("""raw=>{const d={};if(raw)d['pento-atlas-v1']=raw;Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}""",raw);q.set_content(s);return q
 p.close();p=newdoc();p.evaluate("save.sound=false;save.vibration=false;openGame(0,1,'normal');game.p.forEach(q=>{q.o=4;q.at=null});for(let i=0;i<5;i++){let q=game.p[i];commitPlacement(i,game.s.w-1-Math.max(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))};select(5);store();goto('home')")
 raw=p.evaluate('localStorage.getItem(K)');p.close();p=newdoc(raw);assert p.evaluate("resumeTarget().f.code==='JP'&&resumeTarget().d===1&&resumeTarget().mode==='normal'");p.locator('.resume-button').tap();assert p.evaluate('game.p.filter(q=>q.at).length===5');p.evaluate('select(5)')
 # Real emulated touch events for final piece (lift distance at max).
 dest=p.evaluate('''()=>{const g=boardGeom(),q=game.p[5],a=shape(q),w=Math.max(...a.map(v=>v[0]))+1,h=Math.max(...a.map(v=>v[1]))+1,x=game.s.w-1-Math.max(...q.pts.map(v=>v[0])),y=Math.min(...q.pts.map(v=>v[1]));return [g.x+(x+w/2)*g.sx,g.y+(y+h)*g.sy+25]}''');r=p.locator('[data-piece="5"]').bounding_box();src=[r['x']+r['width']/2,r['y']+r['height']/2]
 session=c.new_cdp_session(p)
 def touch(typ,pts):session.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':0} for x,y in pts]})
 touch('touchStart',[src]);touch('touchMove',[dest]);p.wait_for_timeout(80);assert p.locator('.drop-ok').count()==5;touch('touchEnd',[]);p.wait_for_function("$('dialog').open&&$('.result-art')?.naturalWidth>0");p.evaluate("$('dialog').close()");raw=p.evaluate('localStorage.getItem(K)');p.close();p=newdoc(raw);assert p.evaluate("storageOK&&save.wins['JP-1']&&!resumeTarget()")
 for w in [320,390,430]:
  p.set_viewport_size({'width':w,'height':844})
  for l in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
   p.evaluate(f"setLanguage('{l}');save.size='xlarge';goto('home')");assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,l,'home');p.evaluate("goto('settings')");assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,l,'settings');p.locator('.settings-back').click();assert p.evaluate("page==='home'")
 assert not errors,errors;b.close()
print('PASS serialized mock storage across fresh documents; 6-piece final simulated touch drag; clear record survives reload and completed resume removed; 9 languages x 3 widths home/settings XL')
