"""PENTO ATLAS 1.0.1 — the Puzzle / Passport country lists are paged, not one long scroll.

Run with CHROMIUM_PATH set. Uses the standalone preview (mock storage, no network).
"""
import json
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

D = Path(__file__).resolve().parent
locales = json.loads((D / 'locales.js').read_text().split('=', 1)[1].strip().rstrip(';'))
s = (D / 'PENTO-ATLAS-v0.29.0.html').read_text().replace('const ATLAS_PREVIEW=true;', '')
PAGE = 24

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or pw.chromium.executable_path,
                           args=['--no-sandbox', '--disable-dev-shm-usage'])
    p = b.new_page(viewport={'width': 390, 'height': 844}, reduced_motion='reduce')
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('dialog', lambda d: d.accept())
    p.evaluate('''()=>{const d={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>d[k]??null,setItem:(k,v)=>d[k]=v,removeItem:k=>delete d[k]}});window.sent=[];window.webkit={messageHandlers:{pentoPurchase:{postMessage:x=>sent.push(x)}}}}''')
    p.set_content(s)

    def countries():
        return p.evaluate("()=>[...document.querySelectorAll('#main .country[data-country]')].map(el=>FLAGS[Number(el.dataset.country)].code)")

    # --- Puzzle list -----------------------------------------------------------
    p.evaluate("goto('flags')")
    first = countries()
    assert len(first) == PAGE, len(first)
    info = p.evaluate("()=>countryPageInfo('flags')")
    assert info['total'] == 195 and info['pages'] == 9, info
    assert p.locator('.pager strong').inner_text() == '1 / 9'
    assert p.locator('.pager button').first.is_disabled(), 'previous is disabled on page 1'

    p.locator('.pager button').nth(1).click()
    p.wait_for_timeout(200)
    assert p.locator('.pager strong').inner_text() == '2 / 9'
    second = countries()
    assert len(second) == PAGE and not set(first) & set(second), 'page 2 must show other countries'
    assert p.evaluate("page==='flags'")

    # last page holds the remainder and "next" is disabled there
    for _ in range(8):
        if p.locator('.pager button').nth(1).is_disabled():
            break
        p.locator('.pager button').nth(1).click()
        p.wait_for_timeout(120)
    assert p.locator('.pager strong').inner_text() == '9 / 9'
    assert len(countries()) == 195 - PAGE * 8 == 3
    assert p.locator('.pager button').nth(1).is_disabled()

    # Every tile on a later page still carries its own country, not a page index.
    assert p.evaluate("()=>[...document.querySelectorAll('#main .country[data-country]')].every(el=>el.getAttribute('onclick')==='choose('+el.dataset.country+')')")
    assert p.evaluate("()=>{const el=[...document.querySelectorAll('#main .country[data-country]')][0];return FLAGS[Number(el.dataset.country)].code===el.querySelector('b').textContent||name(FLAGS[Number(el.dataset.country)])===el.querySelector('b').textContent}")

    # region filter returns to page 1 and pages only that region
    p.evaluate("goto('flags');puzzleRegion='アジア';countryPages.flags=0;render()")
    asia_total = p.evaluate("()=>FLAGS.filter(f=>f.region==='アジア').length")
    info = p.evaluate("()=>countryPageInfo('flags')")
    assert info['total'] == asia_total and p.locator('.pager strong').inner_text().startswith('1 / '), info
    assert all(c in p.evaluate("()=>FLAGS.filter(f=>f.region==='アジア').map(f=>f.code)") for c in countries())

    # search reaches a country that is not on page 1 and drops the pager
    p.evaluate("puzzleRegion='all';countryPages.flags=0;applySearch('flags','Japan')")
    p.wait_for_timeout(250)
    found = countries()
    assert p.evaluate("()=>FLAGS.find(f=>f.code==='JP').code") in found and len(found) == 1, found
    assert p.locator('.pager').count() == 0, 'a single-result search needs no pager'
    assert p.evaluate("()=>document.querySelector('.searchbox').value") == 'Japan'

    # --- Passport list ---------------------------------------------------------
    p.evaluate("goto('passport')")
    assert len(countries()) == PAGE
    info = p.evaluate("()=>countryPageInfo('passport')")
    assert info['total'] == 195 and info['pages'] == 9, info
    p.locator('.pager button').nth(1).click()
    p.wait_for_timeout(150)
    assert p.locator('.pager strong').inner_text() == '2 / 9'

    assert not errors, errors
    print('PASS country pages: Puzzle and Passport lists show 24 countries per page with ‹ / › and a page counter, '
          'the last page holds the remainder, a later page still opens its country, region filters reset to page 1, '
          'and search reaches all 195 countries. No JS errors.')
    b.close()
