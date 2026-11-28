# Native PRO purchase — release gate

Product ID: jp.signlink.PentoAtlas.pro (proposed). Non-consumable. Target JPY 300.

1. On a Mac with Xcode, open `ios/PentoAtlas.xcodeproj` and run an unsigned simulator build. Check `StoreKit`, `WKWebView` and iOS deployment target compatibility. The Linux syntax parser does not prove compilation.
2. In Xcode create a StoreKit configuration with a non-consumable matching that product ID and test on simulator/device. Confirm localized price, FREE 30 countries, buy, cancel, pending / Ask to Buy, approval, restore, refund/revocation, restart and offline launch. Check foreground refresh, progress deletion independent from ownership, no PRO via web preview in native bundle, and all existing save records.
3. Before TestFlight, verify App Store Connect app record and unused build number, paid applications agreements, tax/banking setup, product ID and actual price, IAP localization and review screenshot. Use sandbox/TestFlight purchase (no real payment); verify new install, existing purchaser restore, cancellation and refund. Do not use production purchase to test.
4. Before release: finish content, verify flags/capitals and rights, publish real privacy/support URLs, complete App Privacy questionnaire based on actual behavior, include IAP in first submission as required. Confirm signing team and actual App Store Connect price. Do not submit until approved.

Apple reference: https://developer.apple.com/documentation/storekit/transaction/currententitlements and https://developer.apple.com/documentation/storekit/appstore/sync()
