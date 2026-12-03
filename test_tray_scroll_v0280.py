from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).parent
PAGE = D / 'PENTO-ATLAS-v0.29.0.html'

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path), args=['--no-sandbox', '--disable-dev-shm-usage'])
    c = b.new_context(viewport={'width': 375, 'height': 667}, is_mobile=True, has_touch=True, reduced_motion='reduce')
    c.set_offline(True)
    p = c.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''')
    p.set_content(PAGE.read_text())
    p.evaluate("save.sound=false;save.vibration=false;setPreviewPro(true);setLanguage('ja');goto('home')")
    session = c.new_cdp_session(p)

    def swipe(locator, dy, steps=8):
        box = locator.bounding_box()
        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
        session.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y, 'id': 1}]})
        for i in range(1, steps + 1):
            session.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + dy * i / steps, 'id': 1}]})
            p.wait_for_timeout(12)
        session.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        p.wait_for_timeout(140)

    # A twelve-piece board is the case where the list no longer fits the screen.
    p.evaluate("openGame(FLAGS.findIndex(f=>f.code==='JP'),2,'normal')")
    assert p.evaluate("game.p.length===12")
    toggle = p.locator('.tray-toggle')
    assert toggle.count() == 1 and toggle.is_visible()
    assert p.evaluate('trayToggle().includes(`aria-expanded=\"false\"`)')
    box = toggle.bounding_box()
    assert box['height'] >= 28 and box['width'] >= 28, box
    assert p.evaluate("$('.rack').scrollHeight===$('.rack').clientHeight"), 'collapsed tray shows every piece'
    assert p.evaluate("getComputedStyle($('.rack .piece')).touchAction==='none'"), 'collapsed pieces still drag'

    # Expanded: the list becomes its own vertical scroller and can be swiped down.
    toggle.click()
    assert p.evaluate("$('.rack').classList.contains('expanded')&&$('.tray-toggle').getAttribute('aria-expanded')==='true'")
    assert p.evaluate("getComputedStyle($('.rack')).touchAction==='pan-y'")
    assert p.evaluate("getComputedStyle($('.rack .piece')).touchAction==='pan-y'")
    assert p.locator('.trayhint').is_visible()
    assert p.evaluate("$('.trayhint').innerText.includes('縦にスクロール')")
    assert p.evaluate("$('.rack').scrollHeight>$('.rack').clientHeight"), 'expanded tray clips into a scroller'
    assert p.evaluate("$('.rack').scrollTop===0")
    swipe(p.locator('.rack'), -80)
    scroll_top = p.evaluate("$('.rack').scrollTop")
    assert scroll_top > 0, scroll_top
    assert p.evaluate("scrollY") == 0, 'the page does not jump while the list scrolls'
    swipe(p.locator('.rack'), 200)
    assert p.evaluate("$('.rack').scrollTop") < scroll_top
    # Every piece stays reachable inside the expanded list.
    last = p.locator('.rack .piece').last
    p.evaluate("$('.rack').scrollTop=$('.rack').scrollHeight")
    assert last.bounding_box()['y'] < 667

    # The area below the piece list scrolls the page itself.
    total = p.evaluate("document.documentElement.scrollHeight")
    assert total > 667, total
    swipe(p.locator('.trayhint'), -120)
    page_after_hint = p.evaluate("scrollY")
    assert page_after_hint > 0, page_after_hint
    swipe(p.locator('.status'), -120)
    assert p.evaluate("scrollY") >= page_after_hint
    p.evaluate("scrollTo(0,0)")

    # Selecting from the expanded list and tapping the board still places a piece.
    assert p.evaluate("$('.rack').scrollTop=0") == 0
    p.locator('.rack .piece').first.click()
    assert p.evaluate("selected===0")
    assert p.evaluate('''()=>{const q=game.p[0];const x=Math.min(...q.pts.map(v=>v[0])),y=Math.min(...q.pts.map(v=>v[1]));place(x,y);return !!game.p[0].at}''')
    p.evaluate("undoMove()")

    # A downward swipe on the tray no longer reports a failed drop.
    p.evaluate("toggleTray();msg='';render()")
    assert p.evaluate("!$('.rack').classList.contains('expanded')")
    swipe(p.locator('.rack'), 90)
    assert p.evaluate("msg===''"), p.evaluate("msg")
    assert p.evaluate("dragging===null")
    assert p.evaluate("game.p.every(q=>q.at===null)")

    # Collapsing restores the full list again.
    p.evaluate("toggleTray()")
    assert p.evaluate("$('.rack').classList.contains('expanded')")
    p.evaluate("toggleTray()")
    assert p.evaluate("$('.rack').scrollHeight===$('.rack').clientHeight")

    # Layout stays inside the viewport in every language and width, expanded or not.
    for lang in ['ja', 'en', 'fr', 'es', 'de', 'zh-Hans', 'ko', 'pt-BR', 'it']:
        p.evaluate(f"setLanguage('{lang}');save.size='xlarge';openGame(FLAGS.findIndex(f=>f.code==='JP'),2,'normal')")
        for width in (320, 390, 430):
            p.set_viewport_size({'width': width, 'height': 844})
            for expanded in (False, True):
                if expanded != p.evaluate("rackExpanded"):
                    p.evaluate("toggleTray()")
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), (lang, width, expanded)
                tb = p.locator('.tray-toggle').bounding_box()
                assert tb['x'] >= -1 and tb['x'] + tb['width'] <= width + 1, (lang, width, tb)
                assert tb['height'] >= 28, (lang, width, tb)
    p.set_viewport_size({'width': 375, 'height': 667})
    p.evaluate("setLanguage('ja');save.size='normal';openGame(FLAGS.findIndex(f=>f.code==='JP'),2,'normal')")
    if not p.evaluate("rackExpanded"):
        p.evaluate("toggleTray()")
    p.screenshot(path=str(D / 'v0280-tray-expanded.png'))

    assert not errors, errors
    print('PASS tray: expand/collapse toggle, expanded list scrolls vertically by touch while the page stays put, the area under the list scrolls the page, tap-select-and-place still works, silent swipe regression, layout in 9 languages x 3 widths x 2 states, no JS errors')
    b.close()
