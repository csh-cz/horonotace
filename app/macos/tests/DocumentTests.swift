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
        let sourceCS = "\u{feff}# 🕰 typ: kolo\r\nhoronotace: \"0.3\"\r\nstroj:\r\n" +
            "  prvky: [{id: kolo, typ: kolo, zuby: 96}] # zuby: 12\r\n" +
            "  hridele: [{id: h, nese: [kolo]}]\r\n"
        let sourceEN = "\u{feff}# 🕰 typ: kolo\r\nhoronotace: \"0.3\"\r\nmovement:\r\n" +
            "  elements: [{id: kolo, type: wheel, teeth: 96}] # zuby: 12\r\n" +
            "  arbors: [{id: h, carries: [kolo]}]\r\n"
        for ui in ["cs", "en"] {
            for (input, expected, target) in [(sourceCS, sourceEN, "en"), (sourceEN, sourceCS, "cs")] {
                let convert = Request(op: "convert", text: input, lang: ui, target: target)
                guard let text = try await core.send(convert).text,
                      ClockDocument(text: text).bytes == Data(expected.utf8) else {
                    throw PreviewError("YAML conversion changed IDs, comments or formatting")
                }
                let form = try await core.send(Request(op: "inspect", text: text, lang: ui))
                guard form.english == (target == "en"), form.issues?.isEmpty == true,
                      Record.element("kolo", in: form.records ?? [])?["zuby"] == "96" else {
                    throw PreviewError("Converted document is not editable in the target language")
                }
            }
        }
        print("OK: YAML conversion in both UI languages, comments, IDs, BOM and CRLF")
        let english = """
        horonotace: "0.3"
        movement:
          elements: [{id: foo, type: wheel, mounting: volne, teeth: 96}] # original
        """
        for ui in ["cs", "en"] {
            let inspection = try await core.send(Request(op: "inspect", text: english, lang: ui))
            let mounting = inspection.fields?["prvek"]?.first { $0.key == "ulozeni" }
            guard inspection.english == true, mounting?.sourceKey == "mounting",
                  mounting?.options == ["fixed", "friction", "loose"],
                  inspection.issues?.first?.path == "movement/elements/0/mounting",
                  let row = Record.element("foo", in: inspection.records ?? []),
                  row.sourcePath == "movement/elements/0" else {
                throw PreviewError("Source diagnostics and form fields must match English YAML")
            }
            let change = Change(path: row.path, values: ["ulozeni": "loose"])
            let reply = try await core.send(Request(op: "edit", text: english, lang: ui, change: change))
            guard let repaired = reply.text,
                  repaired == english.replacingOccurrences(of: "volne", with: "\"loose\"") else {
                throw PreviewError("English form repair changed unrelated YAML")
            }
            let line = try await core.send(Request(op: "terse", text: repaired))
            guard line.terse == "G: 96" else { throw PreviewError("Unexpected English train") }
        }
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
        try await testElementType(core, root)
        try await testArborReferences(core)
        try await testRingRemoval(core)
        try await testVisibleMoves(core, root)
        try await testInscriptions(core)
    }

    private static func testElementType(_ core: PythonCore, _ root: URL) async throws {
        let url = root.appendingPathComponent("ukazka-jednoduchy.yaml")
        let source = try String(contentsOf: url, encoding: .utf8)
        let path = "stroj/prvky/2"
        for value in ["Kolo", "kolo "] {
            let change = Change(path: path, values: ["typ": value])
            let proposal = try await core.send(Request(op: "edit", text: source, change: change))
            let invalid = source.replacingOccurrences(of: "hlavni-kolo, typ: kolo", with: "hlavni-kolo, typ: \"\(value)\"")
            let loaded = try await core.send(Request(op: "inspect", text: invalid))
            guard proposal.text == nil, proposal.issues?.first?.path == "typ",
                  loaded.issues?.first?.path == path + "/typ" else {
                throw PreviewError("Missing type diagnostic on a draft or an opened document")
            }
            let fix = Change(path: path, values: ["typ": "moje-kolo"])
            let edited = try await core.send(Request(op: "edit", text: invalid, change: fix))
            guard let text = edited.text,
                  try await core.send(Request(op: "inspect", text: text)).issues?.isEmpty == true,
                  try await core.send(Request(op: "terse", text: text)).terse?.contains("<moje-kolo>") == true else {
                throw PreviewError("Failed to repair a type using a custom slug")
            }
        }
        print("OK: invalid element types diagnosed and repaired in the same document")
    }

    private static func testArborReferences(_ core: PythonCore) async throws {
        let source = """
        horonotace: "0.1"
        stroj:
          prvky:
            - {id: kolo, typ: kolo, zuby: 96}
            - {id: "kolo\\n", typ: kolo, zuby: 24}
          hridele:
            - id: shaft
              nese:
                - kolo
                - "kolo\\n"
        """
        let inspection = try await core.send(Request(op: "inspect", text: source))
        let path = "stroj/hridele/0"
        let wrong = Change(path: path, values: ["nese": "kolo\n"])
        let rejected = try await core.send(Request(op: "edit", text: source, change: wrong))
        guard let records = inspection.records, let issues = inspection.issues,
              issues.contains(where: { $0.path == "stroj/prvky/1/id" }),
              Record.referenceOptions(for: ["prvek"], in: records, issues: issues) == ["kolo"],
              rejected.text == nil, rejected.issues?.first?.path == "nese/0" else {
            throw PreviewError("A malformed ID could silently select the other wheel")
        }
        let rename = Change(path: "stroj/prvky/1", values: ["id": "kolo-24"])
        let keep = Change(path: path, values: ["nese": "kolo-24"])
        guard let fixed = try await core.send(Request(op: "edit", text: source, change: rename)).text,
              let short = try await core.send(Request(op: "edit", text: fixed, change: keep)).text,
              short == fixed.replacingOccurrences(of: "        - kolo\n", with: ""),
              short.hasSuffix("        - \"kolo-24\""),
              try await core.send(Request(op: "inspect", text: short)).issues?.isEmpty == true else {
            throw PreviewError("Could not repair an ID and keep only the intended wheel")
        }
        print("OK: invalid ID excluded from references and block list shortened after repair")
    }

    private static func testVisibleMoves(_ core: PythonCore, _ root: URL) async throws {
        for (file, assembly, kind, from, to) in [
            ("ukazka-rozvod", "tyden", "prvek", "stroj/prvky/9", "stroj/prvky/7"),
            ("ukazka-rozvod", "tyden", "vazba", "stroj/vazby/4", "stroj/vazby/2"),
            ("cech-1525", "pohon", "hridel", "stroj/hridele/7", "stroj/hridele/1")
        ] {
            let source = try String(contentsOf: root.appendingPathComponent(file + ".yaml"), encoding: .utf8)
            var text = source
            var expected: [[String: String]] = []
            for (action, start, end) in [("up", from, to), ("down", to, from)] {
                let inspection = try await core.send(Request(op: "inspect", text: text))
                guard let records = inspection.records,
                      let selected = records.first(where: { $0.kind == "ustroji" && $0["id"] == assembly }) else {
                    throw PreviewError("Missing assembly \(assembly)")
                }
                let group = selected.assemblyMembers(in: records)
                let visible = (group.parts + group.shafts + group.edges).filter { $0.kind == kind }
                guard visible.first?.move("up", in: visible) == nil,
                      visible.last?.move("down", in: visible) == nil,
                      let row = visible.first(where: { $0.path == start }),
                      let change = row.move(action, in: visible), change.neighbor == end,
                      let i = records.firstIndex(where: { $0.path == start }),
                      let j = records.firstIndex(where: { $0.path == end }) else {
                    throw PreviewError("Incorrect visible neighbor or boundary for \(kind)")
                }
                if action == "up" {
                    expected = records.map(\.values)
                    expected.swapAt(i, j)
                } else if records.map(\.values) != expected {
                    throw PreviewError("Move changed a hidden \(kind) or missed its visible neighbor")
                }
                let response = try await core.send(Request(op: "edit", text: text, change: change))
                guard let result = response.text else { throw PreviewError("Failed to move \(kind)") }
                text = result
            }
            guard text.utf8.elementsEqual(source.utf8) else { throw PreviewError("Move back changed the YAML") }
        }
        print("OK: assembly moves swap visible elements, arbors and connections only")
    }

    private static func testInscriptions(_ core: PythonCore) async throws {
        let source = """
        horonotace: "0.3"
        stroj:
          prvky:
            - id: dial
              typ: cifernik
              sablona: prstence
              prstence: [{druh: napis, vnejsi: 100, vnitrni: 80, texty: {a: ALPHA, b: BETA}}]
        """
        for (labels, legend) in [("b = BETA\na = ALPHA", "BETA · ALPHA"),
                                 ("c = GAMMA\na = ALPHA\nb = BETA", "GAMMA · ALPHA · BETA")] {
            let change = Change(path: "stroj/prvky/0/prstence/0", values: ["texty": labels])
            let response = try await core.send(Request(op: "edit", text: source, change: change))
            guard let text = response.text,
                  let svg = try await core.send(Request(text: text, layer: "D")).svg,
                  svg.contains("nápisy: " + legend), try await DiagramExport.svg.data(svg) == Data(svg.utf8) else {
                throw PreviewError("Export lost the requested inscription order")
            }
        }
        let three = source.replacingOccurrences(of: "b: BETA", with: "b: BETA, c: GAMMA")
        let expected = source.replacingOccurrences(of: ", b: BETA", with: "")
        for ending in ["", "\n", "\r\n"] {
            let trim = Change(path: "stroj/prvky/0/prstence/0", values: ["texty": "a = ALPHA" + ending])
            guard let edited = try await core.send(Request(op: "edit", text: three, change: trim)).text,
                  edited.utf8.elementsEqual(expected.utf8),
                  let svg = try await core.send(Request(text: edited, layer: "D")).svg,
                  svg.contains("nápisy: ALPHA<"), !svg.contains("BETA"), !svg.contains("GAMMA") else {
                throw PreviewError("Could not trim inscriptions with ending \(ending.debugDescription)")
            }
        }
        print("OK: dial legend and SVG export follow label order and deletions with or without LF or CRLF")
    }

    private static func testRingRemoval(_ core: PythonCore) async throws {
        let source = """
        horonotace: "0.3"
        stroj:
          prvky:
            - id: dial
              typ: cifernik
              sablona: prstence
              prstence: [{druh: hodiny, pocet: 12}]
        """
        let path = "stroj/prvky/0/prstence"
        let remove = Change(action: "remove", path: path + "/0")
        let add = Change(path: path, values: ["druh": "hodiny", "pocet": "12"])
        let preview = Preview()
        var text = source
        for change in [remove, add] {
            let edit = try await core.send(Request(op: "edit", text: text, change: change))
            guard let updated = edit.text, edit.issues?.isEmpty == true,
                  try await core.send(Request(op: "inspect", text: updated)).issues?.isEmpty == true else {
                throw PreviewError("Ring edit left an invalid document")
            }
            text = updated
            await preview.update(Request(text: text, layer: "D"), using: core)
            guard preview.problem == nil, preview.svg != nil, preview.exportable == (change.action == "save") else {
                throw PreviewError("Unexpected dial availability after \(change.action)")
            }
        }
        print("OK: last ring removed and restored with valid schema and matching dial export")
    }

    static func testPDFMargins() async throws {
        // A nonempty page can still clip the legend. Check the actual page
        // pixels against a frame that touches all four edges of the source.
        for (width, height) in [(500, 1000), (1250, 1000), (2000, 1000)] {
            let svg = """
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 \(width) \(height)">
            <rect width="100%" height="100%" fill="white" stroke="black" stroke-width="40"/>
            </svg>
            """
            let pdf = try await DiagramExport.pdf.data(svg)
            let paper = width > height ? CGSize(width: 842, height: 595) : CGSize(width: 595, height: 842)
            guard let doc = PDFDocument(data: pdf), doc.pageCount == 1, let page = doc.page(at: 0),
                  page.bounds(for: .mediaBox).size == paper,
                  let bytes = page.thumbnail(of: paper, for: .mediaBox).tiffRepresentation,
                  let rep = NSBitmapImageRep(data: bytes) else { throw PreviewError("Wrong A4 orientation") }
            let scale = min((paper.width - 56) / CGFloat(width), (paper.height - 56) / CGFloat(height))
            for horizontal in [false, true] {
                let pixels = horizontal ? rep.pixelsWide : rep.pixelsHigh
                let side = horizontal ? paper.width : paper.height
                let margin = (side - CGFloat(horizontal ? width : height) * scale) / 2
                let ink = (0..<pixels).filter { i in
                    let x = horizontal ? i : rep.pixelsWide / 2
                    let y = horizontal ? rep.pixelsHigh / 2 : i
                    guard let c = rep.colorAt(x: x, y: y)?.usingColorSpace(.deviceRGB) else { return false }
                    return c.alphaComponent > 0.7 && c.brightnessComponent < 0.4
                }
                let pointsPerPixel = side / CGFloat(pixels)
                guard let first = ink.first, let last = ink.last,
                      abs(CGFloat(first) * pointsPerPixel - margin) < 3,
                      abs(CGFloat(pixels - last - 1) * pointsPerPixel - margin) < 3 else {
                    throw PreviewError("Clipped or off-centre PDF frame for \(width) × \(height)")
                }
            }
        }
        print("OK: all four PDF edges and margins in portrait and landscape")
    }

    static func testPlaceholder(_ resources: URL) async throws {
        let core = PythonCore(resources: resources)
        let file = resources.appendingPathComponent("horonotace/examples/ukazka-jednoduchy.yaml")
        let source = try String(contentsOf: file, encoding: .utf8)
        let named = source.replacingOccurrences(of: "Ukázkový jicí stroj", with: "data-placeholder=1")
        let preview = Preview()
        await preview.update(Request(text: named), using: core)
        guard preview.exportable, let svg = preview.svg, svg.contains("data-placeholder=1") else {
            throw PreviewError("Valid title blocked the export menu")
        }
        await preview.update(Request(text: source, layer: "D"), using: core)
        guard !preview.exportable, let missing = preview.svg,
              missing.contains("data-placeholder=\"dial\"") else { throw PreviewError("Wrong placeholder fixture") }
        for format in DiagramExport.allCases {
            guard !(try await format.data(svg)).isEmpty else { throw PreviewError("False placeholder in title") }
            do {
                _ = try await format.data(missing)
            } catch is PreviewError { continue }
            throw PreviewError("Exported a missing dial as \(format.rawValue)")
        }
        print("OK: titles preserved and missing dials blocked for all formats")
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
