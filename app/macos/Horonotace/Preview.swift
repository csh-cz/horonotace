import SwiftUI
import WebKit

struct PreviewView: NSViewRepresentable {
    let preview: Preview
    func makeNSView(context: Context) -> WKWebView { preview.view }
    func updateNSView(_ nsView: WKWebView, context: Context) {}
}

@MainActor
final class Preview: NSObject, ObservableObject, WKNavigationDelegate {
    let view: WKWebView
    private var navigation: WKNavigation?
    private var pending: CheckedContinuation<Void, Error>?
    private var timeout: Task<Void, Never>?

    override init() {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .nonPersistent()
        config.defaultWebpagePreferences.allowsContentJavaScript = false
        view = WKWebView(frame: .zero, configuration: config)
        super.init()
        view.navigationDelegate = self
        view.allowsMagnification = true
    }

    func render(_ request: Request, using core: PythonCore, measuring: Bool = false) async throws -> Double {
        let response = try await core.send(request)
        try Task.checkCancellation()
        guard let svg = response.svg else { throw PreviewError("Chybí výkres.") }
        if measuring && svg.contains("není šablona číselníku") {
            throw PreviewError("Příklad nemá šablonu číselníku.")
        }
        try await show(svg)
        return response.ms
    }

    private func show(_ svg: String) async throws {
        // Isolate generated SVG as an image. No scripts or external resources.
        let html = """
        <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
        <style>body{margin:0;background:#f4eedd}img{width:100%;height:100%;object-fit:contain}</style>
        <img alt="Schéma hodin" src="data:image/svg+xml;base64,\(Data(svg.utf8).base64EncodedString())">
        """
        finish(.failure(CancellationError()))
        try await withCheckedThrowingContinuation { continuation in
            pending = continuation
            navigation = view.loadHTMLString(html, baseURL: nil)
            timeout = Task { [weak self] in
                try? await Task.sleep(for: .seconds(10))
                guard !Task.isCancelled else { return }
                self?.finish(.failure(PreviewError("WebKit neodpověděl.")))
            }
        }
        try Task.checkCancellation()
    }

    private func finish(_ result: Result<Void, Error>) {
        timeout?.cancel()
        navigation = nil
        pending?.resume(with: result)
        pending = nil
    }

    func webView(_ webView: WKWebView, didFinish item: WKNavigation!) {
        guard item === navigation else { return }
        finish(.success(()))
    }

    func webView(_ webView: WKWebView, didFail item: WKNavigation!, withError error: Error) {
        if item === navigation { finish(.failure(error)) }
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation item: WKNavigation!, withError error: Error) {
        if item === navigation { finish(.failure(error)) }
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        finish(.failure(PreviewError("WebKit ukončil zobrazení.")))
    }
}
