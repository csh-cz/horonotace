import WebKit
import UniformTypeIdentifiers

/// Read the renderer's SVG attributes. Titles, comments and labels may
/// contain the same words as a placeholder without being a missing dial.
private final class SVGMetadata: NSObject, XMLParserDelegate {
    var size: CGSize?
    var isPlaceholder = false

    func parser(_ parser: XMLParser, didStartElement name: String, namespaceURI: String?,
                qualifiedName: String?, attributes: [String: String]) {
        if name == "text" && attributes["data-placeholder"] == "dial" {
            isPlaceholder = true
        }
        guard name == "svg", size == nil, let box = attributes["viewBox"] else { return }
        let parts = box.split { $0.isWhitespace || $0 == "," }
        guard parts.count == 4, let width = Double(parts[2]), let height = Double(parts[3]),
              width > 0, width.isFinite, height > 0, height.isFinite else { return }
        size = CGSize(width: width, height: height)
    }
}

enum DiagramExport: String, CaseIterable, Identifiable {
    case svg, pdf, png
    var id: String { rawValue }
    var title: String {
        switch self {
        case .svg: return "SVG"
        case .pdf: return "PDF · A4"
        case .png: return "PNG · 3508 px"
        }
    }
    var contentType: UTType {
        switch self {
        case .svg: return .svg
        case .pdf: return .pdf
        case .png: return .png
        }
    }

    static func drawingSize(_ svg: String) -> CGSize? {
        let metadata = SVGMetadata()
        let parser = XMLParser(data: Data(svg.utf8))
        parser.shouldResolveExternalEntities = false
        parser.delegate = metadata
        guard parser.parse(), !metadata.isPlaceholder else { return nil }
        return metadata.size
    }

    @MainActor func data(_ svg: String) async throws -> Data {
        guard let size = Self.drawingSize(svg) else {
            throw PreviewError("Invalid SVG dimensions or missing diagram.")
        }
        if self == .svg { return Data(svg.utf8) }

        // Export an independent snapshot, unaffected by window size or zoom.
        let canvas = Preview()
        let (width, height) = (size.width, size.height)
        let landscape = width > height
        let paper = NSSize(width: landscape ? 842 : 595, height: landscape ? 595 : 842)
        let factor = 3508 / max(width, height)
        let pixels = NSSize(width: max(1, (width * factor).rounded()), height: max(1, (height * factor).rounded()))
        canvas.view.frame = NSRect(origin: .zero, size: self == .pdf ? paper : pixels)
        try await canvas.show(svg, printing: self == .pdf)
        if self == .pdf {
            let config = WKPDFConfiguration()
            config.rect = canvas.view.bounds
            return try await canvas.view.pdf(configuration: config)
        }
        let config = WKSnapshotConfiguration()
        config.snapshotWidth = NSNumber(value: Double(pixels.width) / (canvas.view.window?.backingScaleFactor ?? 1))
        let image = try await canvas.view.takeSnapshot(configuration: config)
        guard let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(pixels.width),
                    pixelsHigh: Int(pixels.height), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                    isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0),
              let context = NSGraphicsContext(bitmapImageRep: bitmap) else { throw CocoaError(.fileWriteUnknown) }
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = context
        image.draw(in: NSRect(origin: .zero, size: pixels))
        NSGraphicsContext.restoreGraphicsState()
        guard let png = bitmap.representation(using: .png, properties: [:]) else { throw CocoaError(.fileWriteUnknown) }
        return png
    }
}
