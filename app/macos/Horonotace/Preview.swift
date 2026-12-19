import Combine
import SwiftUI
import WebKit

struct PreviewView: NSViewRepresentable {
    let preview: Preview
    var selected: String?
    var interactive = false
    func makeNSView(context: Context) -> WKWebView { preview.view }
    func updateNSView(_ nsView: WKWebView, context: Context) {
        preview.highlight(selected, interactive: interactive)
    }
}

// WebKit retains its message handler. Keep it independent of the view and
// reject messages queued by the previous document or a disabled overlay.
@MainActor
final class DiagramSelection: NSObject, WKScriptMessageHandler {
    let picks = PassthroughSubject<String, Never>()
    fileprivate var token = UUID().uuidString
    fileprivate var regions = [DiagramRegion]()
    fileprivate var enabled = false
    fileprivate var selected: String?

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard enabled, message.frameInfo.isMainFrame, let info = message.body as? [String: Any],
              info["token"] as? String == token, let index = info["index"] as? Int,
              regions.indices.contains(index) else { return }
        picks.send(regions[index].id)
    }
}

@MainActor
final class Preview: NSObject, ObservableObject, WKNavigationDelegate {
    let view: WKWebView
    let selection = DiagramSelection()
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
        config.userContentController.add(selection, contentWorld: .defaultClient, name: "pick")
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
        let size = DiagramExport.drawingSize(svg)
        try await show(svg, regions: response.regions ?? [], size: size)
        let hasDiagram = size != nil
        if measuring && !hasDiagram { throw PreviewError("Příklad nemá platný výkres.") }
        self.svg = svg
        exportable = hasDiagram
        rendered = request
        return response.ms
    }

    func highlight(_ id: String?, interactive: Bool) {
        guard !selection.regions.isEmpty, id != selection.selected || interactive != selection.enabled else { return }
        selection.selected = id
        selection.enabled = interactive
        view.callAsyncJavaScript("""
            if (window.diagramToken !== token) return;
            const overlay = document.querySelector('main > svg');
            overlay.classList.toggle('enabled', enabled);
            const focusable = new Set();
            for (const shape of overlay.querySelectorAll('[role=button]')) {
                shape.classList.toggle('selected', shape.dataset.part === part);
                shape.setAttribute('tabindex', enabled && !focusable.has(shape.dataset.part) ? '0' : '-1');
                focusable.add(shape.dataset.part);
            }
            """, arguments: ["part": id ?? "", "enabled": interactive, "token": selection.token],
            in: nil, in: .defaultClient, completionHandler: nil)
    }

    func show(_ svg: String, printing: Bool = false,
              regions: [DiagramRegion] = [], size: CGSize? = nil) async throws {
        // Isolate generated SVG as an image. No scripts or external resources.
        selection.token = UUID().uuidString
        selection.regions = size == nil ? [] : regions
        selection.enabled = false
        selection.selected = nil
        var overlay = ""
        if let size, !regions.isEmpty {
            overlay = "<svg viewBox=\"0 0 \(size.width) \(size.height)\"></svg>"
        }
        let html = """
        <!doctype html>
        <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
        <style>
        body { margin: 0; background: \(printing ? "white" : "#f4eedd") }
        main { position: absolute; inset: \(printing ? "28px" : "0") }
        img { display: block; width: 100%; height: 100%; object-fit: contain }
        svg { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none }
        svg > * { fill: transparent; stroke: transparent; stroke-width: 2; vector-effect: non-scaling-stroke }
        svg.enabled > * { pointer-events: all; cursor: pointer }
        svg.enabled > .rim { pointer-events: stroke; stroke-width: 6; fill: none }
        svg.enabled > .rim:hover { fill: none; stroke: #23689c77 }
        svg.enabled > :is(:hover, :focus-visible) { stroke: #23689c; fill: #23689c18 }
        svg > .selected, svg.enabled > .selected:hover { stroke: #0058bc; fill: #007aff38 }
        </style>
        <main><img alt="Schéma hodin" src="data:image/svg+xml;base64,\(Data(svg.utf8).base64EncodedString())">\(overlay)</main>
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
        // Only fixed code runs in the isolated world. Coordinates and model
        // identifiers travel as data, never as HTML or executable source.
        Task {
            guard item === navigation else { return }
            let data = (try? JSONEncoder().encode(selection.regions)) ?? Data("[]".utf8)
            let decoded = try? await webView.callAsyncJavaScript("""
                const image = document.images[0];
                await image.decode();
                const overlay = document.querySelector('main > svg');
                if (overlay) {
                    window.diagramToken = token;
                    const regions = JSON.parse(geometry).map((region, index) => ({...region, index}));
                    const area = r => r.rx * (r.ry || r.rx);
                    // Smaller coaxial wheels must stay reachable. Cycle through
                    // identical outlines when several wheels share one circle.
                    const shapes = new Map();
                    const rims = [];
                    const outlines = [];
                    const outerRadius = new Map();
                    for (const r of regions.sort((a,b) => area(b) - area(a))) {
                        const {x,y,rx,ry,angle=0,arc} = r;
                        const key = [x,y,rx,ry,angle,arc].join(',');
                        if (!shapes.has(key)) shapes.set(key, []);
                        shapes.get(key).push(r);
                        const sector = arc && arc < 180;
                        const node = document.createElementNS(overlay.namespaceURI, ry ? 'rect' : sector ? 'path' : 'circle');
                        node.setAttribute('transform', 'translate('+x+' '+y+') rotate('+angle+')');
                        if (ry) {
                            node.setAttribute('x', -rx); node.setAttribute('y', -ry);
                            node.setAttribute('width', 2*rx); node.setAttribute('height', 2*ry);
                        } else if (sector) {
                            const a = arc * Math.PI / 180, dx = rx*Math.cos(a), dy = rx*Math.sin(a);
                            node.setAttribute('d', ['M',0,0,'L',dx,-dy,'A',rx,rx,0,+(arc>90),1,dx,dy,'Z'].join(' '));
                        } else node.setAttribute('r', rx);
                        node.dataset.part = r.id;
                        node.setAttribute('role','button');
                        node.setAttribute('aria-label', r.id);
                        const pick = index => window.webkit.messageHandlers.pick.postMessage({token,index});
                        const click = () => {
                            const peers = shapes.get(key);
                            const current = peers.findIndex(p => p.node.classList.contains('selected'));
                            pick(peers[(current+1) % peers.length].index);
                        };
                        node.addEventListener('click', click);
                        node.addEventListener('keydown', e => {
                            if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(r.index); }
                        });
                        r.node = node;
                        overlay.append(node);
                        // The outline of one wheel may cross another's interior.
                        // Give every rim precedence over the filled hit areas.
                        if (!ry && !sector && shapes.get(key).length === 1) {
                            const rim = node.cloneNode(false);
                            rim.removeAttribute('role');
                            rim.setAttribute('aria-hidden', 'true');
                            rim.classList.add('rim');
                            // Circles arrive largest first. Where six-point hit bands
                            // overlap, split them halfway between concentric outlines.
                            // The clip scales with the drawing, even during a resize.
                            const center = [x,y].join(',');
                            const outer = outerRadius.get(center);
                            if (outer !== undefined) {
                                const clip = document.createElementNS(overlay.namespaceURI, 'clipPath');
                                clip.id = 'boundary-' + r.index;
                                const limit = document.createElementNS(overlay.namespaceURI, 'circle');
                                limit.setAttribute('r', (outer + rx) / 2);
                                clip.append(limit);
                                overlay.append(clip);
                                rim.setAttribute('clip-path', 'url(#' + clip.id + ')');
                            }
                            outerRadius.set(center, rx);
                            rim.addEventListener('click', click);
                            rims.push(rim);
                            // A visible stroke on another arbor must beat the extra
                            // click tolerance. Keep its width in SVG drawing units.
                            const outline = rim.cloneNode(false);
                            outline.style.vectorEffect = 'none';
                            outline.style.strokeWidth = '1.5';
                            outline.addEventListener('click', click);
                            outlines.push(outline);
                        }
                    }
                    overlay.append(...rims, ...outlines);
                }
                return image.complete && image.naturalWidth > 0 && image.naturalHeight > 0;
                """, arguments: ["geometry": String(decoding: data, as: UTF8.self), "token": selection.token],
                contentWorld: .defaultClient)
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
