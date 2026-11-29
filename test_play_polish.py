from pathlib import Path
from playwright.sync_api import sync_playwright
import os,shutil
D=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.27.0.html').read_text());p.evaluate("setPreviewPro(true);setLanguage('ja');openGame(FLAGS.findIndex(f=>f.code==='JP'),2,'normal')")
 assert p.evaluate('''()=>{const ts=[...document.querySelectorAll('.texture')];return ts.length>60&&ts.every(x=>getComputedStyle(x).backgroundImage.startsWith('url('))&&document.querySelector('.gameplay').style.getPropertyValue('--pento-art').startsWith('url(')&&document.querySelector('.gameplay').innerHTML.split('data:image/svg+xml,').length<4}''')
 p.screenshot(path=str(D/'polished-normal.png'),full_page=True)
 p.evaluate('hint()');assert p.evaluate('game.p.every(q=>!q.at)') and p.locator('.hint-mark').count()==5;p.evaluate("openGame(FLAGS.findIndex(f=>f.code==='JP'),2,'classic')");assert p.locator('.texture').count()==0 and p.locator('.mono-tile').count()>0 and p.locator('button[onclick="hint()"]').count()==0
 p.screenshot(path=str(D/'polished-classic.png'),full_page=True)
 for width in [320,390,430]:
  p.set_viewport_size({'width':width,'height':844})
  for locale in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
   p.evaluate(f"setLanguage('{locale}');save.size='xlarge';render()")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(locale,width)
 assert not errors,errors;b.close()
print('PASS guided shared artwork, visual hint only, classic monochrome/no guide/no hint, 9 locales x 3 widths XL, no JS errors')
