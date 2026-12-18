import AppKit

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
