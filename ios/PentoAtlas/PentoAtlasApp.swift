import SwiftUI
import WebKit
import UIKit
import StoreKit

@main struct PentoAtlasApp: App {
    var body: some Scene { WindowGroup { AtlasWebView().ignoresSafeArea(edges: .bottom) } }
}

@MainActor struct AtlasWebView: UIViewRepresentable {
    @MainActor final class Coordinator: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
        static let productID = "jp.signlink.PentoAtlas.pro"
        weak var webView: WKWebView?
        private var product: Product?
        private var owned = false
        private var busy = false
        private var status = "loading"
        private var updates: Task<Void, Never>?
        private var operation: Task<Void, Never>?
        private var activeObserver: NSObjectProtocol?
        private var revision = 0
        func start(_ view: WKWebView) {
            webView = view
            updates = Task { [weak self] in
                for await result in StoreKit.Transaction.updates {
                    guard !Task.isCancelled, let self else { return }
                    if case .verified(let transaction) = result, transaction.productID == Self.productID {
                        await self.refreshEntitlement()
                        await transaction.finish()
                        self.publish()
                    }
                }
            }
            activeObserver = NotificationCenter.default.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { [weak self] _ in
                Task { @MainActor [weak self] in self?.request("refresh") }
            }
        }
        func stop() {
            updates?.cancel(); updates = nil
            operation?.cancel(); operation = nil
            if let activeObserver { NotificationCenter.default.removeObserver(activeObserver) }
            activeObserver = nil; webView = nil
        }
        func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
            publish(); request("refresh")
        }
        private func publish() {
            let state: [String: Any] = ["owned": owned, "price": product?.displayPrice ?? "", "status": owned && !busy ? "owned" : status, "busy": busy]
            guard let data = try? JSONSerialization.data(withJSONObject: state), let json = String(data: data, encoding: .utf8) else { return }
            webView?.evaluateJavaScript("window.pentoPurchaseUpdate && window.pentoPurchaseUpdate(\(json))", completionHandler: nil)
        }
        private func refreshEntitlement() async {
            revision += 1
            let current = revision
            var entitled = false
            for await result in StoreKit.Transaction.currentEntitlements {
                if case .verified(let t) = result, t.productID == Self.productID,
                   t.productType == .nonConsumable, t.revocationDate == nil, !t.isUpgraded { entitled = true }
            }
            if current == revision && !Task.isCancelled { owned = entitled }
        }
        private func loadProduct() async {
            // A cold TestFlight launch can reach StoreKit before the network is ready, so retry once and
            // keep a product that was already resolved instead of dropping it on a later failure.
            for attempt in 0..<2 {
                if Task.isCancelled { return }
                do {
                    let products = try await Product.products(for: [Self.productID])
                    if let match = products.first(where: { $0.id == Self.productID && $0.type == .nonConsumable }) {
                        product = match
                        // The buy button stays disabled until Apple returns a localized price.
                        status = match.displayPrice.isEmpty ? "unavailable" : "ready"
                        return
                    }
                    status = "unavailable"
                } catch {
                    status = "unavailable"
                }
                if attempt == 0 { try? await Task.sleep(nanoseconds: 700_000_000) }
            }
        }
        private func request(_ action: String) {
            guard !busy, ["refresh", "buy", "restore"].contains(action) else { return }
            busy = true; status = "busy"; publish()
            operation = Task { [weak self] in
                guard let self else { return }
                defer { self.busy = false; self.publish(); self.operation = nil }
                await self.refreshEntitlement()
                if Task.isCancelled { return }
                self.publish()
                switch action {
                case "refresh": await self.loadProduct()
                case "restore":
                    do {
                        try await AppStore.sync()
                        await self.refreshEntitlement()
                        self.status = self.owned ? "owned" : "restored"
                    } catch { self.status = "error" }
                case "buy":
                    if self.owned { self.status = "owned"; return }
                    if self.product == nil { await self.loadProduct() }
                    guard let product = self.product else { self.status = "unavailable"; return }
                    do {
                        switch try await product.purchase() {
                        case .success(let result):
                            if case .verified(let t) = result, t.productID == Self.productID, t.productType == .nonConsumable, t.revocationDate == nil {
                                await self.refreshEntitlement()
                                if self.owned { await t.finish(); self.status = "owned" } else { self.status = "error" }
                            } else { self.status = "error" }
                        case .pending: self.status = "pending"
                        case .userCancelled: self.status = "cancelled"
                        @unknown default: self.status = "error"
                        }
                    } catch { self.status = "error" }
                default: break
                }
            }
        }
        func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
            guard message.frameInfo.isMainFrame, message.frameInfo.request.url?.isFileURL == true else { return }
            if message.name == "pentoPurchase", let action = message.body as? String { request(action); return }
            guard message.name == "pentoHaptic",
                  let kind = message.body as? String else { return }
            switch kind {
            case "win", "correct": UINotificationFeedbackGenerator().notificationOccurred(.success)
            case "error": UINotificationFeedbackGenerator().notificationOccurred(.error)
            case "place": UIImpactFeedbackGenerator(style: .medium).impactOccurred()
            case "tap", "rotate", "hint": UISelectionFeedbackGenerator().selectionChanged()
            default: break
            }
        }
        func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            guard let url = navigationAction.request.url else { decisionHandler(.cancel); return }
            decisionHandler(url.isFileURL || url.scheme == "about" ? .allow : .cancel)
        }
        // WKWebView JavaScript dialogs must be provided by its host for destructive confirmation.
    }
    final class Dialogs: NSObject, WKUIDelegate {
        func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
            guard let host = webView.window?.rootViewController else { completionHandler(false); return }
            var presenter = host
            while let presented = presenter.presentedViewController { presenter = presented }
            let alert = UIAlertController(title: "PENTO ATLAS", message: message, preferredStyle: .alert)
            alert.addAction(UIAlertAction(title: NSLocalizedString("Cancel", comment: ""), style: .cancel) { _ in completionHandler(false) })
            alert.addAction(UIAlertAction(title: NSLocalizedString("OK", comment: ""), style: .destructive) { _ in completionHandler(true) })
            presenter.present(alert, animated: true)
        }
    }
    final class HostWebView: WKWebView { let dialogs = Dialogs() }
    func makeCoordinator() -> Coordinator { Coordinator() }
    func makeUIView(context: Context) -> HostWebView {
        let configuration = WKWebViewConfiguration()
        configuration.websiteDataStore = .default()
        configuration.userContentController.add(context.coordinator, name: "pentoHaptic")
        configuration.userContentController.add(context.coordinator, name: "pentoPurchase")
        let view = HostWebView(frame: .zero, configuration: configuration)
        view.navigationDelegate = context.coordinator
        context.coordinator.start(view)
        view.uiDelegate = view.dialogs
        view.isOpaque = false
        view.backgroundColor = UIColor(red: 0.95, green: 0.94, blue: 0.91, alpha: 1)
        view.scrollView.bounces = false
        if let root = Bundle.main.resourceURL?.appendingPathComponent("Web"),
           FileManager.default.fileExists(atPath: root.appendingPathComponent("index.html").path) {
            view.loadFileURL(root.appendingPathComponent("index.html"), allowingReadAccessTo: root)
        }
        return view
    }
    func updateUIView(_ uiView: HostWebView, context: Context) {}
    static func dismantleUIView(_ uiView: HostWebView, coordinator: Coordinator) {
        coordinator.stop()
        uiView.configuration.userContentController.removeScriptMessageHandler(forName: "pentoPurchase")
        uiView.configuration.userContentController.removeScriptMessageHandler(forName: "pentoHaptic")
    }
}
