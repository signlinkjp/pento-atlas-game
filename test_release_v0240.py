from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
s=(D/'PENTO-ATLAS-v0.28.0.html').read_text().replace('const ATLAS_PREVIEW=true;','')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}});window.webkit={messageHandlers:{pentoPurchase:{postMessage:x=>{}}}};localStorage.setItem('pento-atlas-v1',JSON.stringify({wins:{'JP-0':true,'FR-1':true,'FR-2':false,'BAD':true},noHintWins:null,games:{'JP-0':[{o:99,at:[-2,9]}]},stamps:{JP:'2026-11-29T00:00:00Z',FR:'bad'},lang:'ja',size:'large',sound:false,pro:true}));}''')
 p.set_content(s)
 assert p.evaluate("save.wins['JP-0']&&save.wins['FR-1']&&Object.keys(save.wins).length===2&&Object.keys(save.games).length===0&&Object.keys(save.stamps).length===1&&storageRecovered&&save.size==='large'&&!hasPro()")
 p.evaluate("choose(0);chosenMode='classic';choose(0)")
 assert p.locator('button[onclick^="openGame("]').count()==5
 p.evaluate("pentoPurchaseUpdate({owned:true,price:'¥300',status:'owned',busy:false})")
 assert p.evaluate("page==='choose'&&chosenMode==='classic'&&chosenCountry===0") and p.locator('button[onclick^="openGame("]').count()==5
 p.evaluate("pentoPurchaseUpdate({owned:false,price:'¥300',status:'ready',busy:false})")
 assert p.evaluate("page==='choose'") and p.locator('button[onclick^="openGame("]').count()==5
 p.evaluate("openGame(0,0,'normal');game.p[0].o=0;game.p[0].at=[Math.min(...game.p[0].pts.map(v=>v[0])),Math.min(...game.p[0].pts.map(v=>v[1]))];store();goto('home');openGame(0,0,'normal')")
 assert p.evaluate('!!game.p[0].at')
 p.evaluate("pentoPurchaseUpdate({owned:true,price:'¥300',status:'owned',busy:false});pentoPurchaseUpdate({owned:false,price:'¥300',status:'ready',busy:false})")
 assert p.evaluate("page==='play'&&!!game.p[0].at")
 p.evaluate("pentoPurchaseUpdate({owned:true,price:'¥300',status:'owned',busy:false});choose(FLAGS.findIndex(f=>!FREE_CODES.has(f.code)));pentoPurchaseUpdate({owned:false,price:'¥300',status:'ready',busy:false})")
 assert p.evaluate("page==='flags'&&!hasPro()")
 for lang in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  p.evaluate(f"setLanguage('{lang}');goto('settings')")
  assert '¥300' in p.locator('body').inner_text()
  assert 'v0.23.0' not in p.locator('body').inner_text()
  p.evaluate("goto('privacy')")
  assert '1.0.0' in p.locator('body').inner_text()
  if lang not in ['ja','en']:assert 'This app requires no account' not in p.locator('body').inner_text()
 result=p.evaluate('''()=>{let n=0;for(const f of [...FLAGS,...HERITAGE])for(let d=0;d<f.st.length;d++)for(const mode of ['normal','classic']){let s=f.st[d];game={f,d,s,mode,p:s.pieces.map(([n,pts])=>({n,pts,o:0,at:[Math.min(...pts.map(v=>v[0])),Math.min(...pts.map(v=>v[1]))]}))};if(!completed())throw Error(f.code+'-'+d+'-'+mode);n++}return n}''');assert result==1986
 assert not errors,errors
 print('PASS 1986 reference solves; purchase grant/revocation on choose and free play; corrupted records isolated; valid resume; 9 locale settings/privacy; no JS errors.')
 b.close()
