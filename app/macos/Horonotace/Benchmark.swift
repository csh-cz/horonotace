import AppKit
import WebKit

@MainActor
enum Benchmark {
    // The launcher records wall time immediately before starting the executable.
    // Use the same WebKit view and the same long-lived helper as the editor.
    static func run(_ core: PythonCore, _ preview: Preview, arguments: [String]) async {
        do {
            guard arguments.count == 2, let start = Double(arguments[1]) else {
                throw PreviewError("Expected --benchmark OUTPUT START_SECONDS")
            }
            let target = URL(fileURLWithPath: arguments[0])
            let boot = ProcessInfo.processInfo.systemUptime
            try await core.start()
            let ready = (ProcessInfo.processInfo.systemUptime - boot) * 1000
            let first = Request(text: try Examples.text("vezni-pocitadlo"))
            _ = try await preview.render(first, using: core, measuring: true)
            let decoded = (Date().timeIntervalSince1970 - start) * 1000
            let image = try await preview.view.takeSnapshot(configuration: nil)
            guard let tiff = image.tiffRepresentation,
                  let png = NSBitmapImageRep(data: tiff)?.representation(using: .png, properties: [:])
            else { throw PreviewError("Cannot capture the preview") }
            try png.write(to: target.appendingPathExtension("png"), options: .atomic)

            var samples = [[String: Any]]()
            // The tower example has no dial. Never time the fallback message.
            for (name, layers) in [("vezni-pocitadlo", ["C", "E"]),
                                   ("praga-orloj", ["C", "D", "E"]),
                                   ("cech-1525", ["C", "D", "E"])] {
                let text = try Examples.text(name)
                for layer in layers {
                    let request = Request(text: text, layer: layer)
                    let ms = try await preview.render(request, using: core, measuring: true)
                    samples.append(["example": name, "layer": layer, "ms": ms])
                }
            }
            let result: [String: Any] = ["revision": Examples.revision, "ready_ms": ready,
                                         "decoded_ms": decoded, "layers": samples]
            try JSONSerialization.data(withJSONObject: result, options: [.prettyPrinted, .sortedKeys])
                .write(to: target, options: .atomic)
            NSApp.terminate(nil)
        } catch {
            FileHandle.standardError.write(Data("Benchmark failed: \(error)\n".utf8))
            exit(1)
        }
    }
}
