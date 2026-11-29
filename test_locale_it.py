from pathlib import Path
import json,re
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
loc=json.loads((D/'locales.js').read_text().split('=',1)[1].strip().rstrip(';'))
s=(D/'index.html').read_text(); keys=set(re.findall(r"tr\('(?:[^'\\]|\\.)*','((?:[^'\\]|\\.)*)'\)",s));assert keys<=set(loc['it']);assert set(loc['es'])==set(loc['it'])
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium')),args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.22.0.html').read_text());p.evaluate("setLanguage('it');setPreviewPro(true);save.size='xlarge'")
 for w in [320,390,430]:
  p.set_viewport_size({'width':w,'height':844})
  for page in ['home','settings','privacy','flags','passport','atlas','quiz','pro','medals','master','time','heritage']:
   p.evaluate(f"goto('{page}')");assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,page)
  p.evaluate("openGame(0,0,'normal')");assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,'play')
 p.set_viewport_size({'width':390,'height':844});p.evaluate("goto('settings')");assert 'Informativa sulla privacy' in p.locator('body').inner_text();p.screenshot(path=str(D/'italian-settings.png'));p.evaluate("goto('privacy')");assert 'Versione di sviluppo v0.22.0' in p.locator('body').inner_text();assert 'Apple StoreKit' in p.locator('body').inner_text();assert not errors,errors;b.close()
print(f'PASS {len(keys)} literal UI translation keys; full dictionary parity ({len(loc["it"])} entries); it 13 screen views x 3 widths XL; privacy; no JS errors (mock storage)')
