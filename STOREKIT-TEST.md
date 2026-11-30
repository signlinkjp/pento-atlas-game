# Native PRO purchase — release gate

Product ID: `jp.signlink.PentoAtlas.pro`. Non-consumable. Target JPY 300. Bundle ID: `jp.signlink.PentoAtlas`.

## 実装（v0.28.0 時点）
- `ios/PentoAtlas/PentoAtlasApp.swift` の `Coordinator` が StoreKit 2 を直接扱う。JS からの操作は `window.webkit.messageHandlers.pentoPurchase`（`refresh` / `buy` / `restore`）のみ受け付け、`file://` のメインフレーム以外からのメッセージは無視する。結果は `window.pentoPurchaseUpdate({owned, price, status, busy})` で Web 側へ返す。
- 起動時（`didFinish`）とアプリ復帰時（`didBecomeActive`）に `refresh` を自動実行し、`Transaction.currentEntitlements` で権利を再確認する。`Transaction.updates` は待ち受け続け、検証済みの購入を `finish()` する。
- `Product.products` は失敗時に約0.7秒後へ1回だけ再試行し、既に取得済みの商品は保持する。Apple から価格が返らない間は `status = unavailable` となり、Web 側の購入ボタンは無効のまま。
- 購入：`owned` 済みなら即 `owned`、商品未取得なら購入直前に再取得。`.success` は検証済み・非消耗型・未返金のみ解放し、`.pending`（Ask to Buy）／`.userCancelled`／未検証はそれぞれ `pending` / `cancelled` / `error` として返す。
- 復元：`AppStore.sync()` → 権利再確認 → 解放済みなら `owned`、未購入なら `restored`。失敗は `error`。
- 権利の喪失（返金・取消・`isUpgraded`）を検知すると Web 側は PRO 画面を再描画し、ロックされた盤面・世界遺産・タイムアタックを開いていた場合は一覧へ戻す。

## 手順
1. Mac の Xcode で `ios/PentoAtlas.xcodeproj` を開き、Release ビルドが通ることを確認する（`python3 preflight_testflight.py --unsigned-ios` でも可）。Linux の `swiftc -parse` は構文検証のみで、SDK コンパイルの代替ではない。
2. App Store Connect でアプリ `jp.signlink.PentoAtlas` のレコード、非消耗型 `jp.signlink.PentoAtlas.pro`、価格（300円）、ローカライズ、審査用スクリーンショット、有料アプリ契約・税金・銀行情報を確認する。
3. Xcode の StoreKit Configuration（同じ商品IDの非消耗型）で、FREE 30か国／PRO 195か国、価格表示、購入、キャンセル、Ask to Buy（保留→承認）、復元、返金取消、再起動、機内モード起動での権利保持を確認する。
4. TestFlight（Sandbox）でも同じ確認を行う。新しい端末での初回購入、既存購入者の復元、キャンセル、返金後の取消を確認し、実際の支払いを伴う購入は行わない。
5. 公開前：コンテンツの校閲、プライバシー／サポートURLの公開、App Privacy 申告（購入履歴はAppleが処理、開発者は支払い情報を取得しない）、初回審査でのIAP同梱を確認する。承認までは公開しない。

Apple reference: https://developer.apple.com/documentation/storekit/transaction/currententitlements と https://developer.apple.com/documentation/storekit/appstore/sync()
