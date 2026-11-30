from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
s=(D/'PENTO-ATLAS-v0.28.0.html').read_text().replace('const ATLAS_PREVIEW=true;','')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium')),args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept())
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}});window.sent=[];window.webkit={messageHandlers:{pentoPurchase:{postMessage:x=>sent.push(x)}}};localStorage.setItem('pento-atlas-v1',JSON.stringify({pro:true,owned:true,lang:'ja',sound:false}));}''');p.set_content(s.replace('<head>','<head><script>const EXPECTED_COUNTRIES='+str(__import__('json').loads((D/'IMPORT-REPORT.json').read_text())['playable'])+';</script>',1))
 assert p.evaluate('!hasPro()&&!setPreviewPro(true)&&FLAGS.filter(canPlay).length===30')
 p.evaluate("openPro();pentoPurchaseUpdate({owned:false,price:'¥300',status:'ready',busy:false})");p.locator('button[onclick="purchaseAction(\'buy\')"]').click();assert p.evaluate("sent.at(-1)==='buy'&&!hasPro()")
 for status in ['pending','cancelled','error','unavailable']:
  p.evaluate(f"pentoPurchaseUpdate({{owned:false,price:'¥300',status:'{status}',busy:false}})");assert p.evaluate('!hasPro()')
 p.evaluate("pentoPurchaseUpdate({owned:true,price:'¥300',status:'owned',busy:false})");assert p.evaluate('hasPro()&&FLAGS.filter(canPlay).length===EXPECTED_COUNTRIES');p.locator('button[onclick="purchaseAction(\'restore\')"]').click();assert p.evaluate("sent.at(-1)==='restore'")
 p.evaluate("goto('settings');clearProgress()");assert p.evaluate('hasPro()')
 p.evaluate("openGame(123,0,'classic');pentoPurchaseUpdate({owned:false,price:'¥300',status:'ready',busy:false})");assert p.evaluate("!hasPro()&&!game&&page==='flags'&&FLAGS.filter(canPlay).length===30")
 p.evaluate("openPro();pentoPurchaseUpdate({owned:false,price:'<img src=x onerror=alert(1)>',status:'ready',busy:true})");assert p.locator('button[onclick="purchaseAction(\'buy\')"]').is_disabled();assert p.locator('img[src=x]').count()==0
 assert not errors,errors
 print('PASS mocked native bridge: fail closed, no preview bypass, price escaping, buy/restore routing, pending/cancel/error, verified-state grant/revoke UI, deletion independence. Not actual StoreKit.');b.close()
