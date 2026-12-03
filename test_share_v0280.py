from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).parent
PAGE = D / 'PENTO-ATLAS-v0.29.0.html'
LABELS = {'ja': 'シェア', 'en': 'Share', 'fr': 'Partager', 'es': 'Compartir', 'de': 'Teilen',
          'zh-Hans': '分享', 'ko': '공유', 'pt-BR': 'Compartilhar', 'it': 'Condividi'}
VISITED = {'ja': 'か国訪問済み', 'en': 'countries visited', 'fr': 'pays visités', 'es': 'países visitados',
           'de': 'besuchte Länder', 'zh-Hans': '已访问国家', 'ko': '방문한 국가', 'pt-BR': 'países visitados',
           'it': 'paesi visitati'}

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path), args=['--no-sandbox', '--disable-dev-shm-usage'])
    c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, reduced_motion='reduce')
    c.set_offline(True)
    p = c.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}})}''')
    p.set_content(PAGE.read_text())
    p.evaluate("save.sound=false;save.vibration=false;setPreviewPro(true);goto('home')")
    p.evaluate('''()=>{window.__clearAll=()=>{const g=game,n=g.p.length;g.p.forEach(q=>{q.o=0;q.at=null});for(let k=0;k<n;k++){const q=g.p[k];commitPlacement(k,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}}}''')

    # Share APIs are mocked on the page so the platform path can be inspected without a sheet.
    p.evaluate('''()=>{
      window.__shares=[];window.__copied=[];
      Object.defineProperty(navigator,'share',{configurable:true,value:d=>{window.__shares.push(d);return Promise.resolve()}});
      Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:t=>{window.__copied.push(t);return Promise.resolve()}}});
    }''')

    # The home screen offers sharing in every UI language, next to the title artwork.
    for lang, label in LABELS.items():
        p.evaluate(f"setLanguage('{lang}');goto('home')")
        btn = p.locator('.homehero .share-button')
        assert btn.count() == 1 and btn.is_visible(), lang
        assert btn.inner_text().replace('↗', '').strip() == label, (lang, btn.inner_text())
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), lang

    # Home payload: shared title plus live progress, no untranslated fallback text.
    for lang in LABELS:
        p.evaluate(f"setLanguage('{lang}');goto('home');shareNow('home')")
        p.wait_for_timeout(60)
        payload = p.evaluate("window.__shares.at(-1)")
        assert payload['title'] == 'PENTO ATLAS'
        assert payload['text'].startswith('PENTO ATLAS\n'), payload
        assert '195' in payload['text'] and VISITED[lang] in payload['text'], (lang, payload)
        if lang not in ('ja', 'en'):
            assert 'countries visited' not in payload['text'] and 'Solve the world' not in payload['text'], (lang, payload)
        toast = p.evaluate("$('#toast')?.textContent||''")
        assert 'Copied' not in toast and 'コピー' not in toast, (lang, toast)

    # Clipboard fallback when the platform has no share sheet.
    p.evaluate("setLanguage('ja');delete navigator.share;goto('home');shareNow('home')")
    p.wait_for_timeout(80)
    assert p.evaluate("window.__copied.length===1&&window.__copied[0].startsWith('PENTO ATLAS')")
    assert 'コピーしました' in p.evaluate("$('#toast').textContent||''")

    # A cancelled share never copies anything and never reports failure.
    p.evaluate('''()=>{Object.defineProperty(navigator,'share',{configurable:true,value:d=>Promise.reject(Object.assign(new Error('cancel'),{name:'AbortError'}))});window.__copied=[];shareNow('home')}''')
    p.wait_for_timeout(80)
    assert p.evaluate("window.__copied.length===0")

    # When both routes fail the text is offered in a dialog that can still copy it.
    p.evaluate('''()=>{Object.defineProperty(navigator,'share',{configurable:true,value:d=>Promise.reject(new Error('no'))});Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.reject(new Error('no'))}});document.execCommand=()=>false;shareNow('home')}''')
    p.wait_for_timeout(80)
    failed = p.evaluate("$('#toast').textContent||''")
    assert 'コピー' in failed and 'できませんでした' in failed, failed
    assert p.evaluate("$('#share-fallback').open&&$('#share-fallback textarea').value.startsWith('PENTO ATLAS')")
    assert p.locator('#share-fallback button.primary').inner_text().strip() == 'コピー'
    p.evaluate('''()=>{document.execCommand=c=>{if(c==='copy'){window.__copied.push($('#share-fallback textarea').value);return true}return false}}''')
    p.locator('#share-fallback button.primary').click()
    p.wait_for_timeout(60)
    assert 'コピーしました' in p.evaluate("$('#toast').textContent||''")
    assert p.evaluate("window.__copied.at(-1).startsWith('PENTO ATLAS')")
    p.evaluate("$('#share-fallback').close()")

    # Restore working mocks for the result screens.
    p.evaluate('''()=>{
      window.__shares=[];window.__copied=[];
      Object.defineProperty(navigator,'share',{configurable:true,value:d=>{window.__shares.push(d);return Promise.resolve()}});
      Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:t=>{window.__copied.push(t);return Promise.resolve()}}});
    }''')

    # Stage clear: the share button sits in the result dialog and carries the result.
    for lang in LABELS:
        p.evaluate(f"setLanguage('{lang}');openGame(0,0,'normal');__clearAll()")
        assert p.evaluate("$('#celebrate').open&&!!shareContext"), lang
        btn = p.locator('#celebrate .share-button')
        assert btn.count() == 1 and btn.inner_text().replace('↗', '').strip() == LABELS[lang], (lang, btn.inner_text())
        btn.click()
        p.wait_for_timeout(60)
        assert p.evaluate("window.__shares.at(-1).title") == 'PENTO ATLAS'
        text = p.evaluate("window.__shares.at(-1).text")
        assert p.evaluate('name(FLAGS[0])') in text, (lang, text)
        assert '★☆☆☆☆' in text and '1/5' in text, (lang, text)
        assert p.evaluate("capital(FLAGS[0])") in text, (lang, text)
        assert p.evaluate("tr('クリア！','Stage clear!')") in text, (lang, text)
        assert p.evaluate("tr('首都','Capital')") in text, (lang, text)
        assert p.evaluate("levels()[0]") in text, (lang, text)
        if lang == 'ja':
            assert 'クリア！' in text and '初級' in text, text
        p.evaluate("$('#celebrate').close()")

    # No-hint clear wording and a full five-star row.
    p.evaluate("()=>{save.noHintWins={'JP-0':true,'JP-1':true,'JP-2':true,'JP-3':true,'JP-4':true};setLanguage('ja');openGame(0,1,'classic');__clearAll()}")
    p.locator('#celebrate .share-button').click()
    p.wait_for_timeout(60)
    nh = p.evaluate("window.__shares.at(-1).text")
    assert 'ヒントなしクリア' in nh and '★★★★★' in nh, nh

    # Time attack result.
    p.evaluate("()=>{setLanguage('ja');startTime(0,0);__clearAll()}")
    assert p.evaluate("$('#celebrate').open&&shareContext.kind==='time'")
    p.locator('#celebrate .share-button').click()
    p.wait_for_timeout(60)
    ttext = p.evaluate("window.__shares.at(-1).text")
    assert 'タイムアタック' in ttext and p.evaluate('name(FLAGS[0])') in ttext, ttext
    assert p.evaluate("formatTime(shareContext.ms)") in ttext, ttext

    # World heritage result.
    p.evaluate("()=>{setLanguage('ja');startHeritage(0,0,'normal');__clearAll()}")
    assert p.evaluate("$('#celebrate').open&&shareContext.kind==='heritage'")
    heritage_name = p.evaluate("name(HERITAGE[0])")
    p.locator('#celebrate .share-button').click()
    p.wait_for_timeout(60)
    htext = p.evaluate("window.__shares.at(-1).text")
    assert '世界遺産パズル' in htext and heritage_name in htext, htext

    # Sharing never disturbs progress or the current screen.
    assert p.evaluate("page==='heritage'&&!!save.heritageWins[HERITAGE[0].code+'-0']")

    for lang in LABELS:
        p.evaluate(f"setLanguage('{lang}');goto('home')")
        for width in (320, 390, 430):
            p.set_viewport_size({'width': width, 'height': 844})
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), (lang, width)
            box = p.locator('.homehero .share-button').bounding_box()
            assert box['height'] >= 44 and box['x'] >= -1 and box['x'] + box['width'] <= width + 1, (lang, width, box)

    assert not errors, errors
    print('PASS share: home and result buttons in 9 languages; navigator.share payload with PENTO ATLAS and result data; clipboard fallback; cancelled share silent; manual-copy message when both fail; stage, no-hint, time attack and heritage results; layout at 3 widths; no JS errors')
    b.close()
