import AppKit
import PDFKit

extension PreviewTests {
    static func testDocuments(_ resources: URL, _ fixtures: URL) async throws {
        let root = resources.appendingPathComponent("horonotace/examples")
        let urls = try FileManager.default.contentsOfDirectory(at: root, includingPropertiesForKeys: nil)
            .filter { $0.pathExtension == "yaml" }
        guard !urls.isEmpty else { throw PreviewError("Missing templates") }
        var inputs = try urls.map { try Data(contentsOf: $0) }
        inputs.append(Data("\u{feff}# notes\r\nkey: e\u{301}\r\n".utf8))
        for bytes in inputs {
            let document = ClockDocument(text: try ClockDocument.decode(bytes))
            let backup = fixtures.appendingPathComponent("recovery.yaml")
            try Backups.write(document.text, to: backup)
            guard document.bytes == bytes, try Data(contentsOf: backup) == bytes else {
                throw PreviewError("Document or recovery copy changed bytes")
            }
        }
        guard (try? ClockDocument.decode(Data([0xff]))) == nil else {
            throw PreviewError("Invalid UTF-8 would silently be replaced")
        }
        print("OK: \(urls.count) templates and BOM/CRLF preserved in documents and backups")
        let core = PythonCore(resources: resources)
        let tower = try ClockDocument(clockType: "vezni")
        let fresh = try await core.send(Request(op: "inspect", text: tower.text))
        guard fresh.issues?.isEmpty == true, fresh.records?.first?["typ"] == "vezni",
              Request(text: "e\u{301}") != Request(text: "é") else {
            throw PreviewError("Wrong movement template or changed source identity")
        }
        let model = try await core.send(Request(op: "inspect", text: ClockDocument.blank))
        guard model.issues?.isEmpty == true, model.fields?["prvek"]?.contains(where: {
            $0.key == "druh" && $0.options.contains("kotvovy")
        }) == true else { throw PreviewError("The bundled schema or vocabulary is incomplete") }
        let add = Change(action: "linear", path: "", line: "96/12-96/12-90/12-Kk30-Ko")
        let edited = try await core.send(Request(op: "edit", text: ClockDocument.blank, change: add))
        guard let source = edited.text, source.contains("krokove-kolo") else {
            throw PreviewError("Could not insert a new gear train")
        }
        let rename = Change(path: "stroj/prvky/0", values: ["id": "test-wheel", "zuby": "97"])
        let update = try await core.send(Request(op: "edit", text: source, change: rename))
        guard let result = update.text, result.contains("test-wheel"),
              let svg = try await core.send(Request(text: result)).svg,
              svg.contains(">97<") else { throw PreviewError("Wrong result after editing the train") }
        let invalid = Change(path: "stroj/prvky/0", values: ["zuby": "-1"])
        let rejected = try await core.send(Request(op: "edit", text: result, change: invalid))
        guard rejected.text == nil, rejected.issues?.first?.path == "zuby" else {
            throw PreviewError("Invalid tooth count did not produce a field error")
        }
        print("OK: bundled schema, linear input, form edits and field diagnostics")
        let vector = try await DiagramExport.svg.data(svg)
        guard vector == Data(svg.utf8) else { throw PreviewError("Changed SVG") }
        let pdf = try await DiagramExport.pdf.data(svg)
        guard let document = PDFDocument(data: pdf), document.pageCount == 1, let page = document.page(at: 0),
              page.bounds(for: .mediaBox).size == CGSize(width: 842, height: 595) else {
            throw PreviewError("Expected one landscape A4 page")
        }
        let thumbnail = page.thumbnail(of: CGSize(width: 420, height: 297), for: .mediaBox)
        try checkInk(thumbnail)
        let png = try await DiagramExport.png.data(svg)
        guard let bitmap = NSBitmapImageRep(data: png), bitmap.pixelsWide == 3508,
              let image = NSImage(data: png) else { throw PreviewError("Wrong PNG dimensions") }
        try checkInk(image)
        print("OK: original SVG, visible A4 PDF and 3508 px PNG")
    }

    private static func checkInk(_ image: NSImage) throws {
        guard let bytes = image.tiffRepresentation, let rep = NSBitmapImageRep(data: bytes) else {
            throw PreviewError("Cannot read image")
        }
        var dark = 0, light = 0
        for y in stride(from: 0, to: rep.pixelsHigh, by: max(1, rep.pixelsHigh / 250)) {
            for x in stride(from: 0, to: rep.pixelsWide, by: max(1, rep.pixelsWide / 300)) {
                if let color = rep.colorAt(x: x, y: y)?.usingColorSpace(.deviceRGB), color.alphaComponent > 0.7 {
                    if color.brightnessComponent < 0.6 { dark += 1 }
                    if color.brightnessComponent > 0.8 { light += 1 }
                }
            }
        }
        guard dark > 20, light > 100 else { throw PreviewError("Empty export: \(dark) dark, \(light) light") }
    }
}
