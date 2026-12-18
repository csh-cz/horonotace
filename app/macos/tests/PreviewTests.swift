import AppKit
import Combine
import WebKit

// Compile with the same Swift sources as the app. No test hooks in the bundle.
@main @MainActor
enum PreviewTests {
    static func main() {
        let application = NSApplication.shared
        Task {
            do {
                let resources = URL(fileURLWithPath: CommandLine.arguments[1])
                let fixtures = URL(fileURLWithPath: CommandLine.arguments[2])
                for mode in ["start", "read", "write", "cancel"] {
                    try await testRecovery(fixtures.appendingPathComponent(mode), mode: mode)
                }
                try await testPreview(resources)
                try await testWheelSelection(resources)
                try await testDocuments(resources, fixtures)
                try await testPDFMargins()
                try await testPlaceholder(resources)
                try await testInterruptedConversion(fixtures.appendingPathComponent("linear"))
                try await testConversionFailure(fixtures.appendingPathComponent("linear-error"))
                exit(0)
            } catch {
                FileHandle.standardError.write(Data("Preview tests failed: \(error)\n".utf8))
                exit(1)
            }
        }
        application.run()
    }

    static func testRecovery(_ resources: URL, mode: String) async throws {
        let cancel = mode == "cancel"
        let core = PythonCore(resources: resources, timeout: cancel ? 10 : 1)
        let text = mode == "write" ? String(repeating: "a", count: 2_000_000) : ""
        let task = Task { try await core.send(Request(text: text)) }
        var cancelledAt: TimeInterval?
        if cancel {
            // Cancel during the read, not before the actor receives the request.
            let marker = resources.appendingPathComponent("started")
            for _ in 0..<100 where !FileManager.default.fileExists(atPath: marker.path) {
                try await Task.sleep(for: .milliseconds(20))
            }
            guard FileManager.default.fileExists(atPath: marker.path) else {
                throw PreviewError("The test helper never received the request")
            }
            cancelledAt = ProcessInfo.processInfo.systemUptime
            task.cancel()
        }
        do {
            _ = try await task.value
            throw PreviewError("Unexpected response from stalled helper")
        } catch is CancellationError where cancel {
        } catch let error as PreviewError where !cancel && error.message.contains("včas") {
        }
        let reply = try await core.send(Request(op: "info"))
        guard reply.ok else { throw PreviewError("Failed to restart after \(mode)") }
        if let cancelledAt, ProcessInfo.processInfo.systemUptime - cancelledAt > 3 {
            throw PreviewError("Cancellation waited for the response deadline")
        }
        print("OK: recovery after \(mode)")
    }

    static func testInterruptedConversion(_ resources: URL) async throws {
        let preview = Preview()
        let core = PythonCore(resources: resources)
        let elevation = Request(text: ClockDocument.blank)
        let task = Task { await preview.refresh(elevation, using: core) }
        let marker = resources.appendingPathComponent("converting")
        for _ in 0..<250 where !FileManager.default.fileExists(atPath: marker.path) {
            try await Task.sleep(for: .milliseconds(20))
        }
        guard FileManager.default.fileExists(atPath: marker.path), preview.rendered == elevation,
              preview.terse.isEmpty else { throw PreviewError("Did not reach pending conversion") }
        task.cancel()
        await task.value
        let dial = Task { await preview.refresh(Request(text: elevation.text, layer: "D"), using: core) }
        await Task.yield()
        dial.cancel()
        await dial.value
        await preview.refresh(elevation, using: core)
        guard preview.rendered == elevation, preview.problem == nil, preview.terse == "96/12" else {
            throw PreviewError("Cached an incomplete preview after C-D-C")
        }
        print("OK: linear notation recovered after C-D-C during conversion")
    }

    static func testConversionFailure(_ resources: URL) async throws {
        let preview = Preview()
        let core = PythonCore(resources: resources)
        let request = Request(text: ClockDocument.blank)
        await preview.refresh(request, using: core)
        guard preview.rendered == request, preview.exportable, let svg = preview.svg,
              preview.problem == nil, preview.linearProblem == "conversion failed", preview.terse.isEmpty else {
            throw PreviewError("A conversion failure hid the drawing or its warning")
        }
        for format in DiagramExport.allCases {
            guard !(try await format.data(svg)).isEmpty else {
                throw PreviewError("Missing \(format.rawValue) after a conversion failure")
            }
        }
        await preview.refresh(request, using: core)
        guard preview.rendered == request, preview.linearProblem == nil, preview.terse == "96/12" else {
            throw PreviewError("Failed conversion was cached or its warning persisted")
        }
        print("OK: linear warning, three working exports and conversion retry")
    }

    static func testWheelSelection(_ resources: URL) async throws {
        let preview = Preview()
        let core = PythonCore(resources: resources)
        let file = resources.appendingPathComponent("horonotace/examples/vezni-jici-bici.yaml")
        let text = try String(contentsOf: file, encoding: .utf8)
        let info = try await core.send(Request(op: "inspect", text: text))
        let records = info.records ?? []
        guard let wheel = Record.element("hlavni-kolo-j", in: records),
              Record.element("hlavni-kolo-j", in: records + [wheel]) == nil,
              info.calculations?.sections.first?.rows.first?.value == "3600 kyvů/h" else {
            throw PreviewError("Missing or ambiguous wheel or calculation")
        }
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 720, height: 480),
                              styleMask: [.titled], backing: .buffered, defer: false)
        window.contentView = preview.view
        window.orderFront(nil)
        defer { window.orderOut(nil) }
        var picked = [String]()
        let subscription = preview.selection.picks.sink { picked.append($0) }
        defer { subscription.cancel() }
        var previous = ""
        for layer in ["C", "E"] {
            let request = Request(text: text, layer: layer, lang: "en", styl: "tisk")
            _ = try await preview.render(request, using: core)
            preview.highlight(wheel["id"], interactive: true)
            let token = try await preview.view.callAsyncJavaScript("""
                if (old) window.webkit.messageHandlers.pick.postMessage({token:old,index:0});
                const node = document.querySelector('[data-part="hlavni-kolo-j"].selected');
                const rect = node.getBoundingClientRect();
                // In E the great wheel's right rim crosses the next wheel's interior.
                const hit = document.elementFromPoint(rect.x + rect.width * 0.995, rect.y + rect.height / 2);
                if (hit.dataset.part !== node.dataset.part) return 'miss';
                hit.dispatchEvent(new MouseEvent('click', {bubbles:true}));
                return window.diagramToken;
                """, arguments: ["old": previous], contentWorld: .defaultClient)
            guard let token = token as? String, token != "miss", !token.isEmpty, token != previous else {
                throw PreviewError("Failed to hit the highlighted wheel in \(layer)")
            }
            previous = token
            for _ in 0..<50 where picked.isEmpty { try await Task.sleep(for: .milliseconds(10)) }
            guard picked == [wheel["id"]], preview.svg?.contains("data-part") == false else {
                throw PreviewError("Incorrect WebKit selection \(picked) or overlay in export")
            }
            picked = []
            preview.highlight(nil, interactive: false)
            let cleared = try await preview.view.callAsyncJavaScript("""
                window.webkit.messageHandlers.pick.postMessage({token:window.diagramToken,index:0});
                return document.querySelector('svg.enabled, .selected') === null;
                """, contentWorld: .defaultClient)
            guard cleared as? Bool == true, picked.isEmpty else { throw PreviewError("Active selection in draft") }
        }
        guard let svg = preview.svg else { throw PreviewError("Missing selected diagram") }
        let pair = ["coax-a", "coax-b"].map {
            DiagramRegion(id: $0, x: 20, y: 20, rx: 12, ry: nil, angle: nil, arc: nil)
        }
        try await preview.show(svg, regions: pair, size: DiagramExport.drawingSize(svg))
        for i in pair.indices {
            preview.highlight(i == 0 ? nil : pair[0].id, interactive: true)
            _ = try await preview.view.callAsyncJavaScript("""
                document.querySelector('.rim').dispatchEvent(new MouseEvent('click', {bubbles:true}));
                """, contentWorld: .defaultClient)
            for _ in 0..<50 where picked.count <= i { try await Task.sleep(for: .milliseconds(10)) }
        }
        guard picked == pair.map(\.id) else { throw PreviewError("Coincident circles hid a wheel") }
        // The front renderer merges very close pitch diameters into a single outline.
        // Hit the actual on-screen rim instead of sending a click to a chosen node.
        let clock = resources.appendingPathComponent("horonotace/examples/cech-1525.yaml")
        let source = try String(contentsOf: clock, encoding: .utf8)
        let edited = source.replacingOccurrences(of: "zuby: 81, roztecny_prumer: 94,",
                                                 with: "zuby: 81, roztecny_prumer: 93.8,")
        guard edited != source else { throw PreviewError("Missing G wheel in the test model") }
        _ = try await preview.render(Request(text: edited, layer: "E"), using: core)
        preview.highlight("kolicky-b", interactive: true)
        picked = []
        // Check real hit targets after resizing. A six-point rim can span
        // several distinct pitch circles at the normal workspace scale.
        for size in [NSSize(width: 584, height: 307), NSSize(width: 400, height: 260),
                     NSSize(width: 720, height: 480)] {
            window.setContentSize(size)
            let misses = try await preview.view.callAsyncJavaScript("""
                if (innerWidth !== width || innerHeight !== height) return 'unexpected viewport size';
                const misses = [];
                for (const id of ['kolo-k', 'kolicky-b', 'kolo-kolikove', 'kolo-signal']) {
                    const node = document.querySelector('[data-part="' + id + '"]');
                    const m = node.getScreenCTM(), r = +node.getAttribute('r');
                    const center = node.getAttribute('transform');
                    for (let i = 0; i < 360; i++) {
                        const a = i * Math.PI / 180;
                        const p = new DOMPoint(r*Math.cos(a),r*Math.sin(a)).matrixTransform(m);
                        // Only two actual outlines may compete at a crossing.
                        // A wider hit band alone must never obscure a drawn rim.
                        const click = i === 0 || (id === 'kolicky-b' && i % 60 === 30);
                        let hit = document.elementFromPoint(p.x,p.y);
                        if (!click && hit?.dataset.part !== id && hit?.localName === 'circle' &&
                            hit.getAttribute('transform') !== center) {
                            const q = p.matrixTransform(hit.getScreenCTM().inverse());
                            if (Math.abs(Math.hypot(q.x,q.y) - hit.r.baseVal.value) <= 0.751) {
                                hit = document.elementsFromPoint(p.x,p.y).find(el =>
                                    el.classList.contains('rim') && el.getAttribute('transform') === center);
                            }
                        }
                        if (hit?.dataset.part !== id) {
                            misses.push(id + ' at ' + i + '° hit ' + hit?.dataset.part);
                            break;
                        }
                        if (click) hit.dispatchEvent(new MouseEvent('click',
                            {bubbles:true,clientX:p.x,clientY:p.y}));
                    }
                }
                return misses.join(', ');
                """, arguments: ["width": size.width, "height": size.height], contentWorld: .defaultClient)
            guard let report = misses as? String else { throw PreviewError("Missing hit test result") }
            if !report.isEmpty {
                throw PreviewError("Incorrect rim at \(size): \(report)")
            }
            let expected = ["kolo-k"] + Array(repeating: "kolicky-b", count: 7) + ["kolo-kolikove", "kolo-signal"]
            for _ in 0..<50 where picked.count < expected.count { try await Task.sleep(for: .milliseconds(10)) }
            guard picked == expected else {
                throw PreviewError("Incorrect rim selection: \(picked)")
            }
            picked = []
        }
        let pinCircle = try await preview.view.callAsyncJavaScript("""
            return !!document.querySelector('circle.selected[data-part="kolicky-b"]');
            """, contentWorld: .defaultClient)
        guard pinCircle as? Bool == true else { throw PreviewError("Missing meshing pin circle") }
        picked = []
        let expected = ["kolo-d", "kolo-g", "kolo-d", "kolo-g"]
        for i in expected.indices {
            _ = try await preview.view.callAsyncJavaScript("""
                const node = document.querySelector('[data-part="kolo-d"]');
                const rect = node.getBoundingClientRect();
                const hit = document.elementFromPoint(rect.right, rect.y + rect.height / 2);
                hit.dispatchEvent(new MouseEvent('click', {bubbles:true}));
                """, contentWorld: .defaultClient)
            for _ in 0..<50 where picked.count <= i { try await Task.sleep(for: .milliseconds(10)) }
            guard picked == Array(expected.prefix(i + 1)) else {
                throw PreviewError("Merged wheel selection failed: \(picked)")
            }
            preview.highlight(expected[i], interactive: true)
        }
        try await preview.show(svg, printing: true)
        let overlay = try await preview.view.callAsyncJavaScript("return !!document.querySelector('svg')",
                                                               contentWorld: .defaultClient)
        guard overlay as? Bool == false else { throw PreviewError("Selection appeared in print view") }
        print("OK: form and WebKit wheel selection in C/E, stale messages, disabled drafts and clean export")
    }

    static func testPreview(_ resources: URL) async throws {
        let preview = Preview()
        let core = PythonCore(resources: resources)
        let file = resources.appendingPathComponent("horonotace/examples/vezni-pocitadlo.yaml")
        let text = try String(contentsOf: file, encoding: .utf8)
        let broken = text.replacingOccurrences(of: "nazev: \"", with: "nazev: \"Test\\x01")
        do {
            _ = try await preview.render(Request(text: broken), using: core, measuring: true)
            throw PreviewError("Benchmark accepted a broken image")
        } catch let error as PreviewError where error.message.contains("WebKit") && error.message.contains("SVG") {
            print("OK: WebKit rejected undecodable SVG")
        }
        await preview.update(Request(text: ""), using: core)
        guard preview.problem != nil, preview.validation.contains("(root)") else {
            throw PreviewError("Missing validation after a failed render")
        }
        let duplicate = text.replacingOccurrences(of: "zuby: 96", with: "<<: {zuby: 96, zuby: 97}")
        await preview.update(Request(text: duplicate), using: core)
        guard preview.problem?.contains("Duplicate key") == true, preview.validation.isEmpty else {
            throw PreviewError("Ambiguous YAML merge was reported as valid")
        }
        print("OK: duplicate keys in a YAML merge are visible in the editor")
        for keys in ["\"=\": 1\n  *k : 2", "*k : 1\n  \"=\": 2"] {
            let invalid = "x:\n  <<: {pozn: &k =}\n  " + keys
            await preview.update(Request(text: invalid), using: core)
            guard preview.problem == "ValueError: Duplicate key '=' on line 4",
                  preview.validation.isEmpty, preview.terse.isEmpty else {
                throw PreviewError("Wrong duplicate line for \(keys): \(preview.problem ?? preview.validation)")
            }
        }
        print("OK: duplicate keys point to the second occurrence in both alias orders")
        for fields in ["<<: {zuby: !!int invalid}, zuby: 96", "<<: [{zuby: 96}, {zuby: !!int invalid}]"] {
            let invalid = text.replacingOccurrences(of: "zuby: 96", with: fields)
            await preview.update(Request(text: invalid), using: core)
            guard preview.problem != nil, preview.validation.isEmpty, preview.terse.isEmpty else {
                throw PreviewError("Invalid inherited value passed validation")
            }
        }
        print("OK: invalid inherited values are visible before recovery")
        for (fields, message) in [
            ("zuby: !!int {=: 96, =: 0}", "Expected a scalar for !!int"),
            ("<<: {zuby: !!int {=: 96, a: &r [*r]}}, zuby: 96", "Expected a scalar for !!int"),
            ("<<: [{zuby: 96}, {zuby: !!int {=: 96, bad: !!int invalid}}]", "Expected a scalar for !!int"),
            ("<<: {zuby: !!timestamp invalid}, zuby: 96", "Invalid !!timestamp"),
            ("<<: {zuby: !!bool invalid}, zuby: 96", "Invalid !!bool"),
            ("<<: {zuby: !!int \"\"}, zuby: 96", "Invalid !!int")
        ] {
            let invalid = text.replacingOccurrences(of: "zuby: 96", with: fields)
            await preview.update(Request(text: invalid), using: core)
            guard preview.problem?.contains("\(message) on line ") == true,
                  preview.validation.isEmpty, preview.terse.isEmpty else {
                throw PreviewError("Missing YAML diagnostic for \(fields)")
            }
        }
        print("OK: malformed scalar tags report their type and line")
        for fields in [
            "=: 1", "<<: {&k =: 1}, pozn: *k", "<<: [{&k =: 1}], pozn: *k",
            "<<: {pozn: &k =}, *k : 1", "<<: [{pozn: &k =}], *k : 1"
        ] {
            let annotated = text.replacingOccurrences(of: "typ: klecovy-ram", with: "typ: klecovy-ram, \(fields)")
            await preview.update(Request(text: annotated), using: core)
            guard annotated != text, preview.problem == nil, preview.validation.contains("jsonschema"),
                  preview.terse.contains("96.hlavni/") else {
                throw PreviewError("Valid equals key failed after recovery: \(fields)")
            }
            print("OK: preview after recovery with \(fields)")
        }
        await preview.update(Request(text: text), using: core)
        guard preview.problem == nil, preview.validation.contains("jsonschema"), !preview.terse.isEmpty else {
            throw PreviewError("Valid preview failed: \(preview.problem ?? preview.validation)")
        }
        print("OK: schema diagnostics and recovery in WebKit")
        for (first, second) in [(96, 97), (97, 96)] {
            let fields = "<<: [{zuby: \(first)}, {zuby: \(second)}]"
            let merged = text.replacingOccurrences(of: "zuby: 96", with: fields)
            await preview.update(Request(text: merged), using: core)
            guard preview.problem == nil, preview.validation.contains("jsonschema"),
                  preview.terse.contains("\(first).hlavni/") else {
                throw PreviewError("Wrong main wheel after merging \(fields)")
            }
        }
        print("OK: first YAML merge source wins in both orders")
    }
}
