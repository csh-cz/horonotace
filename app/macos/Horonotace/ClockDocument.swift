import SwiftUI
import UniformTypeIdentifiers

/// The editable source is the document. Forms and previews are derived values.
struct ClockDocument: FileDocument {
    static let readableContentTypes: [UTType] = [.yaml]
    static let blank = """
    horonotace: "0.1"
    hlavicka:
      nazev: ""
    stroj:
      ustroji: []
      prvky: []
      hridele: []
      vazby: []

    """
    var text: String
    var bytes: Data { Data(text.utf8) }

    init(text: String = blank) {
        self.text = text
    }

    init(clockType: String) throws {
        let value = String(decoding: try JSONEncoder().encode(clockType), as: UTF8.self)
        text = Self.blank.replacingOccurrences(of: "hlavicka:\n", with: "hlavicka:\n  typ: \(value)\n")
    }

    static func decode(_ data: Data) throws -> String {
        guard let source = String(validating: data, as: UTF8.self) else {
            throw CocoaError(.fileReadInapplicableStringEncoding)
        }
        return source
    }

    init(configuration: ReadConfiguration) throws {
        guard let data = configuration.file.regularFileContents else {
            throw CocoaError(.fileReadCorruptFile)
        }
        text = try Self.decode(data)
    }

    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
        FileWrapper(regularFileWithContents: bytes)
    }
}

/// One rolling recovery file per editing session. Never overwrite the original
/// or an earlier session. The document system separately provides Undo and versions.
enum Backups {
    static func directory() throws -> URL {
        let url = URL.applicationSupportDirectory.appending(path: "Horonotace/Backups", directoryHint: .isDirectory)
        try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true,
                                                attributes: [.posixPermissions: 0o700])
        return url
    }

    static func write(_ source: String, to url: URL) throws {
        try Data(source.utf8).write(to: url, options: .atomic)
    }
}

/// Use a plain text view. Smart quotes and automatic substitutions break YAML.
struct YAMLSource: NSViewRepresentable {
    @Binding var text: String

    final class Coordinator: NSObject, NSTextViewDelegate {
        var binding: Binding<String>
        init(_ text: Binding<String>) { binding = text }

        func textDidChange(_ notification: Notification) {
            guard let editor = notification.object as? NSTextView else { return }
            binding.wrappedValue = editor.string
        }
    }

    func makeCoordinator() -> Coordinator { Coordinator($text) }

    func makeNSView(context: Context) -> NSScrollView {
        let scroll = NSTextView.scrollableTextView()
        let editor = scroll.documentView as! NSTextView
        editor.isRichText = false
        editor.allowsUndo = false // DocumentGroup records the binding changes.
        editor.isAutomaticQuoteSubstitutionEnabled = false
        editor.isAutomaticDashSubstitutionEnabled = false
        editor.isAutomaticTextReplacementEnabled = false
        editor.isAutomaticSpellingCorrectionEnabled = false
        editor.isContinuousSpellCheckingEnabled = false
        editor.font = .monospacedSystemFont(ofSize: 13, weight: .regular)
        editor.textContainerInset = NSSize(width: 10, height: 12)
        editor.string = text
        editor.delegate = context.coordinator
        return scroll
    }

    func updateNSView(_ scroll: NSScrollView, context: Context) {
        context.coordinator.binding = $text
        guard let editor = scroll.documentView as? NSTextView, !editor.string.utf8.elementsEqual(text.utf8) else { return }
        let selection = editor.selectedRange()
        editor.string = text
        editor.setSelectedRange(NSRange(location: min(selection.location, (text as NSString).length), length: 0))
    }
}
