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
    @Published private(set) var status = ""
    @Published var problem: String?
    @Published private(set) var validation = ""
    @Published private(set) var terse = ""
    @Published private(set) var linearProblem: String?
    @Published private(set) var rendered: Request?
    private(set) var svg: String?
    private(set) var exportable = false
    private var conversionComplete = false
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

    func refresh(_ input: Request, using core: PythonCore) async {
        // The image may already be visible when validation or conversion
        // is cancelled. Only reuse the whole result after the final reply.
        if rendered == input && conversionComplete && problem == nil { return }
        try? await Task.sleep(for: .milliseconds(220))
        guard !Task.isCancelled else { return }
        await update(input, using: core)
    }

    func update(_ input: Request, using core: PythonCore) async {
        rendered = nil
        svg = nil
        exportable = false
        conversionComplete = false
        status = "Vykresluji…"
        problem = nil
        validation = ""
        terse = ""
        linearProblem = nil
        do {
            let time = try await render(input, using: core)
            status = String(format: "Kreslení %.1f ms", time)
        } catch {
            guard !Task.isCancelled else { return }
            status = "Náhled není aktuální"
            problem = error.localizedDescription
        }

        // A renderer error can be less useful than the schema's field path.
        do {
            let schema = try await core.send(Request(op: "validate", text: input.text))
            try Task.checkCancellation()
            if let error = schema.errors?.first {
                validation = error
                return
            }
            validation = "Schéma v pořádku · \(schema.validator ?? "")"
        } catch {
            guard !Task.isCancelled else { return }
            if problem == nil { problem = error.localizedDescription }
            return
        }

        // Linear notation is optional. Its failure must not invalidate the drawing.
        guard problem == nil else { return }
        do {
            let linear = try await core.send(Request(op: "terse", text: input.text))
            try Task.checkCancellation()
            terse = linear.terse ?? ""
            conversionComplete = true
        } catch {
            guard !Task.isCancelled else { return }
            linearProblem = error.localizedDescription
        }
    }

    func render(_ request: Request, using core: PythonCore, measuring: Bool = false) async throws -> Double {
        let response = try await core.send(request)
        try Task.checkCancellation()
        guard let svg = response.svg else { throw PreviewError("Chybí výkres.") }
        try await show(svg)
        let hasDiagram = DiagramExport.drawingSize(svg) != nil
        if measuring && !hasDiagram { throw PreviewError("Příklad nemá platný výkres.") }
        self.svg = svg
        exportable = hasDiagram
        rendered = request
        return response.ms
    }

    func show(_ svg: String, printing: Bool = false) async throws {
        // Isolate generated SVG as an image. No scripts or external resources.
        let html = """
        <!doctype html>
        <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
        <style>
        body { margin: 0; background: \(printing ? "white" : "#f4eedd") }
        main { position: absolute; inset: \(printing ? "28px" : "0") }
        img { display: block; width: 100%; height: 100%; object-fit: contain }
        </style>
        <main><img alt="Schéma hodin" src="data:image/svg+xml;base64,\(Data(svg.utf8).base64EncodedString())"></main>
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
        // didFinish covers the HTML wrapper, including pages with a broken image.
        // Run only this fixed check in the app's isolated world, under the same deadline.
        Task {
            guard item === navigation else { return }
            let decoded = try? await webView.callAsyncJavaScript("""
                const image = document.images[0];
                await image.decode();
                return image.complete && image.naturalWidth > 0 && image.naturalHeight > 0;
                """, contentWorld: .defaultClient)
            guard item === navigation else { return }
            if decoded as? Bool == true {
                finish(.success(()))
            } else {
                finish(.failure(PreviewError("WebKit nedokázal zobrazit výkres SVG.")))
            }
        }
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
