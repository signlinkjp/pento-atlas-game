from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path),args=['--no-sandbox','--disable-dev-shm-usage']);c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce');c.set_offline(True);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''');p.set_content((D/'PENTO-ATLAS-v0.28.0.html').read_text());p.evaluate('save.sound=false;save.vibration=false;setPreviewPro(true);goto("home")')
 assert p.locator('#lang').is_disabled() and p.locator('#settings-top').is_visible()
 for dest in ['flags','passport','atlas','quiz','medals','master','time','heritage','pro']:
  p.evaluate(f'goto("home");goto("{dest}")');assert p.locator('#lang').is_visible() and p.locator('#settings-top').is_visible();assert p.locator('.page-back-footer button').is_visible()
  p.locator('#settings-top').click();assert p.evaluate('page==="settings"');assert p.locator('#settings-top').is_hidden()
  p.evaluate('goto("privacy")');assert p.locator('#settings-top').is_visible();p.locator('#lang').click();assert p.evaluate('page==="settings"');p.locator('.page-back-footer button').click();assert p.evaluate(f'page==="{dest}"'),dest
  p.locator('#lang').click();assert p.evaluate('page==="home"'),dest
 p.evaluate('goto("atlas");choose(0)');p.locator('#lang').click();assert p.evaluate('page==="atlas"')
 p.evaluate('goto("flags");choose(0);openGame(0,1,"normal");game.p[0].o=0;commitPlacement(0,Math.min(...game.p[0].pts.map(v=>v[0])),Math.min(...game.p[0].pts.map(v=>v[1])))');before=p.evaluate('JSON.stringify([game.p,selected,moveHistory,save.games])')
 p.locator('.playhead button[onclick="goto(\'settings\')"]').click();p.locator('select').select_option('fr');p.evaluate('goto("privacy")');p.locator('.page-back-footer button').click();p.locator('#lang').click();assert p.evaluate('page==="play"');assert p.evaluate('JSON.stringify([game.p,selected,moveHistory,save.games])')==before
 p.locator('.page-back-footer button').click();assert p.evaluate('page==="choose"');p.locator('#lang').click();assert p.evaluate('page==="flags"')
 p.evaluate('goto("home");goto("time");startTime(0,0)');stamp=p.evaluate('timeRun.start');p.locator('.playhead button[onclick="goto(\'settings\')"]').click();p.evaluate('goto("privacy")');p.locator('#lang').click();p.locator('#lang').click();assert p.evaluate('page==="play"&&!!timeRun&&!!document.querySelector("#time-clock")');assert p.evaluate('timeRun.start')==stamp;p.locator('.playhead button').first.click();assert p.evaluate('page==="time"&&!timeRun')
 p.evaluate('goto("home");goto("settings");openPro()');p.locator('#settings-top').click();assert p.evaluate('page==="settings"');p.locator('#lang').click();assert p.evaluate('page==="home"')
 p.evaluate('goto("home");goto("atlas");info(0)');p.locator('.dialog-top-nav button').first.click();assert p.locator('dialog').is_hidden();p.evaluate('info(0)');p.locator('.dialog-top-nav button').last.click();assert p.evaluate('page==="settings"');p.locator('#lang').click();assert p.evaluate('page==="atlas"')
 # Representative all-screen locale/layout checks; no content scrolling needed.
 for lang in ['ja','en','fr','es','de','zh-Hans','ko','pt-BR','it']:
  p.evaluate(f'setLanguage("{lang}");save.size="xlarge";goto("home")')
  for width in [320,390,430]:
   p.set_viewport_size({'width':width,'height':844})
   for dest in ['home','flags','passport','atlas','quiz','medals','master','time','heritage','pro','settings','privacy']:
    p.evaluate(f'goto("{dest}")');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,width,dest)
   p.evaluate('choose(0);openGame(0,2,"classic")');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,width,'play');assert p.locator('.playhead button').count()==3
   assert p.evaluate('''()=>[...document.querySelectorAll('.playhead button')].every(e=>{let r=e.getBoundingClientRect();return r.width>=43&&r.height>=43&&r.right<=innerWidth+1})'''),(lang,width)
 p.set_viewport_size({'width':390,'height':844});p.evaluate('setLanguage("ja");save.size="normal";goto("home");goto("flags");choose(0);openGame(0,1,"normal")');p.screenshot(path=str(D/'v0270-play.png'));p.evaluate('goto("settings")');p.screenshot(path=str(D/'v0270-settings.png'),full_page=True)
 assert not errors,errors
 print('PASS navigation: 9 sections; settings/privacy return; choose origin; play board+undo preservation; time continuity; pro/settings nesting; modal close/settings; 9 languages × 3 widths × 13 main screens, no JS errors')
 b.close()
