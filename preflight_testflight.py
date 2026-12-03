#!/usr/bin/env python3
"""Validate the complete internal-test source. Optional unsigned SDK build on macOS; never uploads."""
from pathlib import Path
import argparse,json,subprocess,sys,shutil,hashlib
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',action='store_true',help='Run full Chromium regression suite (requires Playwright)');p.add_argument('--unsigned-ios',action='store_true',help='Run unsigned Xcode SDK build, macOS only');a=p.parse_args()
r=json.loads((D/'IMPORT-REPORT.json').read_text());assert r['playable']==195 and r['pending']==[], 'Do not build incomplete source'
subprocess.run([sys.executable,'test_content_gate.py'],cwd=D,check=True)
if a.browser:
 for test in ['test_navigation_v0270.py','test_hint_v0260.py','test_v0250.py','test_resume_storage_v0250.py','test_release_v0240.py','test_bulk_assets.py','test_v0140.py','test_flag_regression_v0140.py','test_purchase.py','test_locale_it.py','test_locale_pt.py','test_play_polish.py','test_new_flag_play.py','test_touch_v0190.py','test_touch_v0200.py','test_touch_v0210.py','test_reveal_intro_v0220.py','test_return_v0230.py','test_share_v0280.py','test_tray_scroll_v0280.py','test_pro_boundary_v0280.py','test_country_pages_v0290.py']:
  subprocess.run([sys.executable,test],cwd=D,check=True,timeout=420)
if a.unsigned_ios:
 if not shutil.which('xcodebuild'):p.error('Apple Xcode SDK is required')
 subprocess.run(['xcodebuild','-project','ios/PentoAtlas.xcodeproj','-scheme','PentoAtlas','-configuration','Release','-destination','generic/platform=iOS','-derivedDataPath',str(D/'build-unsigned'),'CODE_SIGNING_ALLOWED=NO','CODE_SIGNING_REQUIRED=NO','build'],cwd=D,check=True)
print('PASS complete source preflight. No signing, no upload, no App Store Connect changes.')
