from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib
D=Path(__file__).parent
import json
def data(p):return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
assert data(D/'data-expanded.js')[:135]==data(D/'generation/base-v0160/data-expanded.js')
assert all(data(D/'knowledge.js')[k]==v for k,v in data(D/'generation/base-v0160/knowledge.js').items())
for n in ['index.html','data-expanded.js','knowledge.js','locales.js','heritage.js']:assert (D/n).read_bytes()==(D/'ios/PentoAtlas/Web'/n).read_bytes()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium')),args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');c.set_offline(True);p=c.new_page();errors=[];requests=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));p.on('dialog',lambda d:d.accept())
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]??null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});localStorage.setItem('pento-atlas-v1',JSON.stringify({wins:{'FR-0':true},games:{},stamps:{FR:'2026-11-01T00:00:00Z'},lang:'ja',sound:false}))}''')
 p.set_content((D/'PENTO-ATLAS-v0.28.0.html').read_text().replace('<head>','<head><script>const EXPECTED_COUNTRIES='+str(__import__('json').loads((D/'IMPORT-REPORT.json').read_text())['playable'])+';</script>',1));assert p.evaluate("save.wins['FR-0']&&!hasPro()&&FLAGS.length===EXPECTED_COUNTRIES&&HERITAGE.length===6&&FLAGS.filter(canPlay).length===30")
 p.evaluate("goto('heritage')");assert p.locator('button[onclick="openPro()"]').count()==1
 assert p.evaluate("startHeritage(0,0)===false&&!heritageCount()")
 p.evaluate("setPreviewPro(true);goto('heritage')");assert p.locator('.heritagecard').count()==6
 assert p.evaluate("!showHeritage(0)")
 solve="game.p.forEach(q=>{q.o=0;q.at=[Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1]))]});win()"
 assert p.evaluate("startHeritage(0,0,'normal')&&game.f.country==='JP'")
 p.evaluate("hint();{const i=selected,q=game.p[i];q.o=0;const target=new Set(q.pts.map(v=>v.join(',')));game.p.forEach((r,j)=>{if(j!==i&&r.at&&shape(r).some(([x,y])=>target.has(`${x+r.at[0]},${y+r.at[1]}`)))r.at=null});commitPlacement(i,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))};leavePlay(-1)")
 assert p.evaluate("startHeritage(0,0,'normal')&&game.p.some(q=>q.at!==null)&&page==='play'")
 p.screenshot(path=str(D/'heritage-play.png'))
 p.evaluate("globalThis.normalBefore=JSON.stringify([save.wins,save.noHintWins,save.games,save.stamps,save.masterSolutions,save.timeBests]);"+solve)
 assert p.evaluate("heritageCount()===1&&save.heritageWins['H-fuji-0']&&!save.heritageGames['H-fuji-0']&&JSON.stringify([save.wins,save.noHintWins,save.games,save.stamps,save.masterSolutions,save.timeBests])===normalBefore")
 assert '山岳信仰' in p.locator('dialog').inner_text();p.screenshot(path=str(D/'heritage-clear.png'));p.evaluate("document.querySelector('dialog').close();goto('heritage')")
 assert p.evaluate("showHeritage(0)");p.evaluate("document.querySelector('dialog').close()")
 assert p.evaluate("startHeritage(0,0,'classic')&&game.p.every(q=>!q.at)");assert p.locator('button[onclick="hint()"]').count()==0
 p.evaluate(solve);assert p.evaluate("save.heritageWins['H-fuji-0-classic']");p.evaluate("document.querySelector('dialog').close()")
 assert p.evaluate('''()=>{let n=0;for(const f of [...FLAGS,...HERITAGE])for(let d=0;d<f.st.length;d++)for(const mode of ['normal','classic']){let s=f.st[d];game={f,d,s,mode,p:s.pieces.map(([n,pts])=>({n,pts,o:0,at:[Math.min(...pts.map(v=>v[0])),Math.min(...pts.map(v=>v[1]))]}))};if(!completed())return false;n++}return n===EXPECTED_COUNTRIES*10+36}''')
 p.evaluate("goto('heritage')");p.screenshot(path=str(D/'heritage.png'))
 for l in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  for w in [320,390,430]:
   p.set_viewport_size({'width':w,'height':844});p.evaluate(f"setLanguage('{l}');save.size='xlarge';goto('heritage')");assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(l,w,'heritage')
 p.evaluate("setLanguage('ja');goto('settings');clearProgress()")
 assert p.evaluate("!Object.keys(save.heritageWins).length&&!Object.keys(save.heritageGames).length&&!Object.keys(save.wins).length")
 assert not errors,errors;assert not any(u.startswith(('http:','https:')) for u in requests),requests
 print('PASS all flag + 36 heritage reference solutions; PRO gate; independent progress; hint; resume; completion and knowledge unlock; classic mode; deletion; 9 UI languages x 3 widths XL; no HTTP requests/JS errors (mock storage)');b.close()
