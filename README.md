# PENTO ATLAS v0.18.0 — 全195か国・内部TestFlight候補

世界195か国（国連加盟193か国＋オブザーバー2か国を基準）、国旗975盤面、国旗知育780カード、世界遺産6題材18盤面・6カード。通常／ヒントなし計1,986チャレンジ、別途TIME ATTACK 975盤面、MASTER解答収集。FREE30か国・150盤面、PROは195か国と世界遺産等。300円の非消耗型購入予定。9 UI言語、知育本文は日本語／英語のみ。

- `PENTO-ATLAS-v0.18.0.html`：ブラウザプレビュー（開発用PRO切替）。
- `ios/PentoAtlas.xcodeproj`：iOS SDKビルド用（Version 1.0.0 / Build 1の候補、Bundle ID jp.signlink.PentoAtlas、署名チーム未設定）。Apple側の実際の番号・識別子・商品登録未確認。購入解放はネイティブStoreKit経由、Web試用切替は入っていない。
- `python preflight_testflight.py`：195か国の完全性、148か国の旧データ保持、資産ハッシュ、iOS同期を検査する。`--browser` でブラウザ回帰。Macで `--unsigned-ios` を加えると署名なしSDKコンパイルを実行する。実行にはXcode/適切なSDKが必要。
- `render_worldflags.py`：今回の47国の画像再生成用。TeX Live worldflags 2023-11-12、PyMuPDF、Pillowを使用。すでに素材は同梱しているためビルドにTeXや外部ダウンロードは不要。`bulk_import.py --require-all` は全60素材（旧13＋新47）の組込みを再現する。195国未満なら出力を更新せず停止。
- 国旗素材は画像・参照配置の技術検査済み。全世界の最新公式図柄・縦横比・知育情報・利用規則の個別校閲は未完了。アフガニスタンは旧共和国の三色旗を明示。サウジアラビアの文字を含む旗の扱い等、正式配信前に文化的配慮を確認する。
- 新規47国はworldflagsの描画結果を長辺900pxのロスレスPNGでSVGに同梱。生成元、SHA256、出典は `FLAG-ASSET-MANIFEST.json` と `SOURCES.md`。外部通信を必要としない。写真風素材ではない。
- 言語の追加、写真背景の全面実装、公開ポリシー・サポートURL、Apple SDKコンパイル、実機、実決済、商標確認は未完了。正式販売可能と判定しない。

初回TestFlightの手順は `TESTFLIGHT-HANDOFF.md`。他アプリ、GitHub、Apple設定に変更なし。署名・送信・配信を行っていない。
