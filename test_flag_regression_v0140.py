from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib
D=Path(__file__).parent
import json
def data(p):return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
assert data(D/'data-expanded.js')[:135]==data(D/'generation/base-v0160/data-expanded.js')
assert all(data(D/'knowledge.js')[k]==v for k,v in data(D/'generation/base-v0160/knowledge.js').items())
for n in ['index.html','data-expanded.js','locales.js','knowledge.js']:assert (D/n).read_bytes()==(D/'ios/PentoAtlas/Web'/n).read_bytes()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium')),args=['--no-sandbox']); c=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');c.set_offline(True);p=c.new_page();errors=[];req=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:req.append(r.url));p.on('dialog',lambda d:d.accept())
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]??null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});localStorage.setItem('pento-atlas-v1',JSON.stringify({wins:{'FR-0':true},games:{},stamps:{FR:'2026-11-01T00:00:00Z'},lang:'ja',sound:false}))}''')
 p.set_content((D/'PENTO-ATLAS-v0.29.0.html').read_text().replace('<head>','<head><script>const EXPECTED_COUNTRIES='+str(__import__('json').loads((D/'IMPORT-REPORT.json').read_text())['playable'])+';</script>',1));assert p.evaluate("save.wins['FR-0']&&medalList().find(m=>m.id==='first').n===1&&!hasPro()")
 p.evaluate("goto('master')");assert p.locator('button[onclick="openGame(0,2,\'classic\')"]').count()==0
 solve="game.p.forEach(q=>{q.o=0;q.at=[Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))]});win()"
 p.evaluate("openGame(0,2,'classic');"+solve+";document.querySelector('dialog').close()")
 assert p.evaluate('save.masterSolutions.length===0')
 p.evaluate("setPreviewPro(true);goto('master')");assert p.locator('button[onclick="openGame(0,2,\'classic\')"]').count()==1
 p.evaluate("openGame(0,2,'classic');"+solve);assert p.evaluate('save.masterSolutions.length===1&&validMasterSignature(save.masterSolutions[0])');assert p.locator('dialog .newmedal').count()>=1;p.evaluate("document.querySelector('dialog').close()")
 p.evaluate("openGame(0,2,'classic');game.p.forEach(q=>{q.o=4;q.at=[9-Math.max(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))]});win();document.querySelector('dialog').close()")
 assert p.evaluate('save.masterSolutions.length===1')
 p.evaluate("openGame(1,2,'classic');"+solve+";document.querySelector('dialog').close()")
 assert p.evaluate('save.masterSolutions.length===2')
 p.evaluate("goto('master')");assert p.locator('.solutiongrid').count()==2;p.screenshot(path=str(D/'master.png'))
 p.evaluate("goto('medals')");p.screenshot(path=str(D/'medals.png'));assert p.locator('.medal.earned').count()==1
 # Directly exercise completion validation and canonical signatures across all boards without expensive UI rendering.
 assert p.evaluate('''()=>{let ss=new Set();for(const f of FLAGS)for(let d=0;d<5;d++){const s=f.st[d];for(const mode of ['normal','classic']){game={f,d,s,mode,p:s.pieces.map(([n,pts])=>({n,pts,o:0,at:[Math.min(...pts.map(v=>v[0])),Math.min(...pts.map(v=>v[1]))]}))};if(!completed())return false;if(d===2&&mode==='classic'){const sig=masterSignature(game);if(!validMasterSignature(sig)||ss.has(sig))return false;ss.add(sig)}}}globalThis.qaSignatures=[...ss];return ss.size===EXPECTED_COUNTRIES}''')
 p.evaluate("save.masterSolutions=qaSignatures.slice();goto('master')");assert p.locator('.solutiongrid').count()==24
 p.locator('button[onclick="masterPage++;render()"]').click();assert p.evaluate('masterPage===1') and p.locator('.solutiongrid').count()==24
 for _ in range((__import__('json').loads((D/'IMPORT-REPORT.json').read_text())['playable']-1)//24-1):p.locator('button[onclick="masterPage++;render()"]').click()
 assert p.locator('.solutiongrid').count()==((__import__('json').loads((D/'IMPORT-REPORT.json').read_text())['playable']-1)%24+1) and p.locator('button[onclick="masterPage++;render()"]').is_disabled()
 p.evaluate("for(const f of FLAGS)for(let d=0;d<5;d++){save.wins[f.code+'-'+d]=true;save.noHintWins[f.code+'-'+d]=true}")
 assert p.evaluate("medalList().length===13&&medalList().filter(m=>m.n>=m.t).length===(EXPECTED_COUNTRIES===195?13:12)&&!!medalList().find(m=>m.id==='world'&&m.n>=m.t)===(EXPECTED_COUNTRIES===195)")
 for l in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  for w in [320,390,430]:
   p.set_viewport_size({'width':w,'height':844});p.evaluate(f"setLanguage('{l}');save.size='xlarge'")
   for page in ['home','medals','master']:
    p.evaluate(f"goto('{page}')");assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(l,w,page)
 # New content: all countries have 4 bilingual cards; locked until corresponding clear.
 assert p.evaluate("FLAGS.length===EXPECTED_COUNTRIES&&FLAGS.filter(canPlay).length===EXPECTED_COUNTRIES&&FLAGS.every(f=>KNOWLEDGE[f.code]?.length===4)")
 p.evaluate("setPreviewPro(false);save.wins={};goto('flags')");assert p.evaluate("FLAGS.filter(canPlay).length===30&&!canPlay(FLAGS.find(f=>f.code==='ID'))&&!canPlay(FLAGS.find(f=>f.code==='PL'))&&!intermediateOpen()")
 p.evaluate("setPreviewPro(true);setLanguage('ja');save.wins={};save.noHintWins={};save.stamps={};info(FLAGS.findIndex(f=>f.code==='ID'))")
 assert p.locator('dialog .knowledgecard.locked').count()==5
 p.evaluate("document.querySelector('dialog').close();let i=FLAGS.findIndex(f=>f.code==='ID');openGame(i,0,'normal');"+solve)
 assert p.locator('dialog .knowledgecard.unlocked').count()==1
 p.evaluate("document.querySelector('dialog').close();let i=FLAGS.findIndex(f=>f.code==='ID');openGame(i,1,'classic');"+solve)
 assert p.locator('dialog .knowledgecard.unlocked').count()>=2
 p.evaluate("document.querySelector('dialog').close();let f=FLAGS.find(f=>f.code==='ID');for(let d=0;d<5;d++)save.wins[f.code+'-'+d]=true;info(FLAGS.indexOf(f))")
 assert p.locator('dialog .knowledgecard.unlocked').count()==5 and 'ボロブドゥール' in p.locator('dialog').inner_text()
 p.screenshot(path=str(D/'knowledge.png'))
 p.evaluate("setLanguage('en');info(FLAGS.findIndex(f=>f.code==='ID'))");assert 'Borobudur' in p.locator('dialog').inner_text()
 p.evaluate("document.querySelector('dialog').close();setPreviewPro(false);goto('time')");assert p.locator('button[onclick="openPro()"]').count()==1
 assert p.evaluate("startTime(0,0)===false&&!timeRun")
 p.evaluate("setPreviewPro(true);setLanguage('ja');save.games['JP-0-classic']=[{o:1,at:null}];goto('time')");p.screenshot(path=str(D/'time.png'))
 assert p.evaluate("startTime(0,0)&&game.mode==='classic'&&game.p.every(q=>!q.at)&&!!timeRun")
 assert p.locator('button[onclick="hint()"]').count()==0
 p.evaluate("store();timeRun.start=performance.now()-12000;goto('home')");assert p.evaluate("!timeRun&&!Object.keys(save.timeBests).length&&save.games['JP-0-classic'][0].o===1")
 p.evaluate("startTime(0,0);timeRun.start=performance.now()-10000;"+solve);assert p.evaluate("save.timeBests['JP-0']>=10000&&save.timeBests['JP-0']<12000&&!timeRun&&save.games['JP-0-classic'][0].o===1")
 p.screenshot(path=str(D/'time-result.png'))
 p.evaluate("document.querySelector('dialog').close();globalThis.firstBest=save.timeBests['JP-0'];startTime(0,0);timeRun.start=performance.now()-20000;"+solve);assert p.evaluate("save.timeBests['JP-0']===firstBest")
 p.evaluate("document.querySelector('dialog').close();startTime(0,0);timeRun.start=performance.now()-1000;"+solve);assert p.evaluate("save.timeBests['JP-0']<firstBest")
 p.evaluate("document.querySelector('dialog').close();goto('time')")
 for l in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  for w in [320,390,430]:
   p.set_viewport_size({'width':w,'height':844});p.evaluate(f"setLanguage('{l}');save.size='xlarge';goto('time')");assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(l,w,'time')
 p.evaluate("setLanguage('ja');info(0)")
 p.evaluate("document.querySelector('dialog').close();goto('settings');clearProgress()");assert p.evaluate('!Object.keys(save.timeBests).length&&!save.masterSolutions.length&&!medalList().some(m=>m.n>=m.t)&&!Object.keys(save.wins).length&&!Object.keys(save.noHintWins).length')
 assert not errors,errors;assert not any(u.startswith(('http:','https:')) for u in req),req
 print('PASS pagination and all flag reference-solution validations, distinct master signatures, reflection deduplication, FREE gate, old saves, medal thresholds, deletion, 9 languages x 3 widths XL, time attack gating, abandonment, best update, normal save isolation, deletion, time screen 8 locales, no HTTP requests/JS errors (mock storage)');b.close()
