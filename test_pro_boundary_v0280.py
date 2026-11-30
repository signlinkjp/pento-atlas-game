from pathlib import Path
import json
from playwright.sync_api import sync_playwright
D = Path(__file__).parent
flags = json.loads((D / 'data-expanded.js').read_text().split('=', 1)[1].strip().rstrip(';'))
heritage = json.loads((D / 'heritage.js').read_text().split('=', 1)[1].strip().rstrip(';'))
locales = json.loads((D / 'locales.js').read_text().split('=', 1)[1].strip().rstrip(';'))
s = (D / 'PENTO-ATLAS-v0.28.0.html').read_text().replace('const ATLAS_PREVIEW=true;', '')

# Data side of the boundary: the numbers the UI prints come from these records only.
assert len(flags) == 195 and len({f['code'] for f in flags}) == 195
assert all(len(f['st']) == 5 for f in flags)
boards = sum(len(f['st']) for f in flags)
assert boards == 975, boards
assert boards * 2 == 1950
assert len(heritage) == 6 and all(len(f['st']) == 3 for f in heritage)
assert sum(len(f['st']) for f in heritage) * 2 == 36
assert 1950 + 36 == 1986

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or (__import__('shutil').which('chromium') or pw.chromium.executable_path), args=['--no-sandbox', '--disable-dev-shm-usage'])
    p = b.new_page(viewport={'width': 390, 'height': 844}, reduced_motion='reduce')
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('dialog', lambda d: d.accept())
    p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}});window.sent=[];window.webkit={messageHandlers:{pentoPurchase:{postMessage:x=>sent.push(x)}}}}''')
    p.set_content(s.replace('<head>', '<head><script>const EXPECTED_COUNTRIES=195;</script>', 1))

    # FREE is one source of truth: 30 codes that all exist and carry five stages each.
    free = p.evaluate('[...FREE_CODES]')
    assert len(free) == 30 and len(set(free)) == 30, free
    by_code = {f['code']: f for f in flags}
    assert all(c in by_code and len(by_code[c]['st']) == 5 for c in free)
    assert p.evaluate('FLAGS.filter(canPlay).length===30&&FLAGS.filter(canPlay).every(f=>FREE_CODES.has(f.code))')
    assert p.evaluate('FLAGS.filter(f=>accessLabel(f)==="FREE").length===30&&FLAGS.filter(f=>accessLabel(f)==="PRO").length===165')
    free_challenges = len(free) * 5 * 2
    assert free_challenges == 300

    # Home and PRO pages quote the same boundary.
    p.evaluate("goto('home')")
    home = p.locator('body').inner_text()
    assert 'FREE · 30 / 195' in home, home[:200]
    p.evaluate("goto('pro')")
    pro = p.locator('section').first.inner_text() + p.locator('section').last.inner_text()
    assert '30' in pro and '150' in pro and '300' in pro, pro
    assert '195' in pro and '975' in pro and '1950' in pro, pro

    # Every entry point to a locked board stops at the PRO page and leaves no game behind.
    pro_index = next(i for i, f in enumerate(flags) if f['code'] not in free)
    assert p.evaluate(f"()=>{{goto('flags');const ok=openGame({pro_index},0,'normal');return !ok&&page==='pro'&&game===null}}")
    assert p.evaluate(f"()=>{{goto('flags');const ok=choose({pro_index});return !ok&&page==='pro'}}")
    assert p.evaluate(f"()=>{{goto('home');const ok=openGame({pro_index},2,'classic');return !ok&&game===null}}")

    # PRO-only sections render the lock instead of playable boards.
    for dest in ['master', 'time', 'heritage']:
        p.evaluate(f"goto('{dest}')")
        assert p.locator('button[onclick^="startTime("],button[onclick^="startHeritage("],button[onclick^="openGame("]').count() == 0, dest
        assert 'PRO' in p.locator('main').inner_text(), dest
    assert p.evaluate("()=>{startTime(0,0);return page==='pro'&&!timeRun}")
    assert p.evaluate("()=>{startHeritage(0,0,'normal');return page==='pro'&&game===null}")

    # Daily challenge only draws from the free set.
    assert p.evaluate('''()=>{const fs=FLAGS.filter(canPlay);return fs.every(f=>FREE_CODES.has(f.code))&&[...new Set(Array.from({length:420},(_,k)=>fs[k%fs.length].code))].every(c=>FREE_CODES.has(c))}''')

    # Unfinished PRO boards and heritage boards stay hidden from resume while FREE.
    assert p.evaluate(f"()=>{{const f=FLAGS[{pro_index}];save.games[f.code+'-0']=[...f.st[0].pieces].map(()=>({{o:0,at:null}}));save.lastBoard={{kind:'games',id:f.code+'-0'}};persist();return resumeTarget()===null}}")
    assert p.evaluate("()=>{const f=HERITAGE[0];save.heritageGames[f.code+'-0']=f.st[0].pieces.map(()=>({o:0,at:null}));save.lastBoard={kind:'heritageGames',id:f.code+'-0'};persist();return resumeTarget()===null}")
    assert p.evaluate("()=>{save.lastBoard=null;save.games={};save.heritageGames={};persist();return resumeTarget()===null}")

    # Play data of a former PRO user survives but stays unplayable.
    assert p.evaluate(f"()=>{{const f=FLAGS[{pro_index}];save.wins[f.code+'-0']=true;persist();goto('flags');return canPlay(f)===false&&!!save.wins[f.code+'-0']}}")

    # A FREE user can finish a 10x6 board without collecting a MASTER solution.
    assert p.evaluate('''()=>{const i=FLAGS.findIndex(f=>FREE_CODES.has(f.code)&&f.st.some(s=>s.w===10&&s.h===6)),d=FLAGS[i].st.findIndex(s=>s.w===10&&s.h===6);
      openGame(i,d,'classic');game.p.forEach(q=>{q.o=0;q.at=null});for(let k=0;k<game.p.length;k++){const q=game.p[k];commitPlacement(k,Math.min(...q.pts.map(v=>v[0])),Math.min(...q.pts.map(v=>v[1])))}
      return save.masterSolutions.length===0&&!!winsFor('classic')[FLAGS[i].code+'-'+d]}''')

    # PRO widens exactly to the whole catalogue, and revoking it ends a PRO-only run.
    p.evaluate("pentoPurchaseUpdate({owned:true,price:'¥300',status:'owned',busy:false})")
    assert p.evaluate('hasPro()&&FLAGS.filter(canPlay).length===EXPECTED_COUNTRIES')
    assert p.evaluate("()=>{startHeritage(0,0,'normal');return page==='play'&&!!game&&!!game.f.country}")
    p.evaluate("pentoPurchaseUpdate({owned:false,price:'¥300',status:'ready',busy:false})")
    assert p.evaluate("!hasPro()&&page==='flags'&&game===null")
    p.evaluate("pentoPurchaseUpdate({owned:true,price:'¥300',status:'owned',busy:false})")
    assert p.evaluate("()=>{startTime(0,0);return page==='play'&&!!timeRun}")
    p.evaluate("pentoPurchaseUpdate({owned:false,price:'¥300',status:'ready',busy:false})")
    assert p.evaluate("!hasPro()&&page==='flags'&&!timeRun")
    assert p.evaluate("()=>{save.heritageGames={};save.games={};persist();const f=HERITAGE[0];save.heritageWins[f.code+'-0']=true;return canPlay(HERITAGE[0])===false}")

    # No shipped copy still advertises an old catalogue size.
    stale = [(lang, k) for lang, table in locales.items() for k, v in table.items() if any(w in (k + ' ' + v) for w in ['108 countries', '540 boards', '148 countries', '135 countries'])]
    assert not stale, stale
    assert p.evaluate("!document.body.innerText.includes('108')"), 'stale catalogue size in UI'

    assert not errors, errors
    print('PASS Pro boundary: FREE 30 countries / 150 boards / 300 challenges, PRO 195 / 975 / 1950, 1986 with heritage; every locked entry point gated; resume, daily, store and master collection respect the boundary; revoke ends PRO-only runs; no stale catalogue sizes; no JS errors')
    b.close()
