import SwiftUI
import UniformTypeIdentifiers

enum Examples {
    static let types: [String] = {
        let url = PythonCore.root.appendingPathComponent("schema/horonotace.schema.json")
        guard let data = try? Data(contentsOf: url),
              let schema = try? JSONSerialization.jsonObject(with: data) as? NSDictionary,
              let names = schema.value(forKeyPath: "$defs.hlavicka.properties.typ.enum") as? [String]
        else { return [] }
        return names
    }()
    private static let directory = PythonCore.root.appendingPathComponent("examples")
    static let names = ((try? FileManager.default.contentsOfDirectory(atPath: directory.path)) ?? [])
        .filter { $0.hasSuffix(".yaml") }.map { String($0.dropLast(5)) }.sorted()
    static let revision = (try? String(contentsOf: PythonCore.root.appendingPathComponent("revision.txt"),
                                       encoding: .utf8).trimmingCharacters(in: .newlines)) ?? "?"
    static func text(_ name: String) throws -> String {
        try ClockDocument.decode(Data(contentsOf: directory.appendingPathComponent(name + ".yaml")))
    }
}

@main
enum Launch {
    @MainActor static func main() {
        if CommandLine.arguments.contains("--benchmark") {
            MeasurementApp.main()
        } else {
            HoronotaceApp.main()
        }
    }
}

struct HoronotaceApp: App {
    var body: some Scene {
        DocumentGroup(newDocument: ClockDocument()) { configuration in
            Workspace(document: configuration.$document, fileURL: configuration.fileURL)
        }
        .defaultSize(width: 1320, height: 800)
        .commands {
            CommandGroup(after: .newItem) {
                TemplateMenu()
            }
        }
    }
}

// Measurements must neither restore user documents nor start an open panel.
private struct MeasurementApp: App {
    @NSApplicationDelegateAdaptor(MeasurementDelegate.self) var delegate
    var body: some Scene { Settings { EmptyView() } }
}

@MainActor
private final class MeasurementDelegate: NSObject, NSApplicationDelegate {
    private var window: NSWindow?

    func applicationDidFinishLaunching(_ notification: Notification) {
        guard let index = CommandLine.arguments.firstIndex(of: "--benchmark") else { return }
        let preview = Preview()
        let window = NSWindow(contentViewController: NSHostingController(rootView: PreviewView(preview: preview)))
        window.setContentSize(NSSize(width: 860, height: 680))
        window.makeKeyAndOrderFront(nil)
        self.window = window
        Task {
            await Benchmark.run(PythonCore(), preview, arguments: Array(CommandLine.arguments.dropFirst(index + 1)))
        }
    }
}

struct TemplateMenu: View {
    @Environment(\.newDocument) private var newDocument
    @AppStorage("uiLanguage") private var language = "cs"
    private var cs: Bool { language == "cs" }

    private func title(_ key: String) -> String {
        let names = ["vezni": ("Věžní", "Tower"), "stolni": ("Stolní", "Table"),
                     "nastenne": ("Nástěnné", "Wall"), "skrinove": ("Skříňové", "Longcase"),
                     "astronomicke": ("Astronomické", "Astronomical"), "orloj": ("Orloj", "Astronomical display"),
                     "jine": ("Jiné", "Other")]
        guard let pair = names[key] else { return key }
        return cs ? pair.0 : pair.1
    }

    var body: some View {
        Menu {
            Menu(cs ? "Prázdný model podle druhu" : "Blank model by type") {
                ForEach(Examples.types, id: \.self) { type in
                    Button(title(type)) {
                        do {
                            let document = try ClockDocument(clockType: type)
                            newDocument(document)
                        } catch { NSApp.presentError(error) }
                    }
                }
            }
            Divider()
            ForEach(Examples.names, id: \.self) { name in
                Button(name) {
                    do {
                        let source = try Examples.text(name)
                        newDocument(ClockDocument(text: source))
                    } catch { NSApp.presentError(error) }
                }
            }
            Divider()
            Button(cs ? "Otevřít kopii ze zálohy…" : "Open backup as a copy…") {
                do {
                    let panel = NSOpenPanel()
                    panel.allowedContentTypes = [.yaml]
                    panel.directoryURL = try Backups.directory()
                    if panel.runModal() == .OK, let url = panel.url {
                        let source = try ClockDocument.decode(Data(contentsOf: url))
                        newDocument(ClockDocument(text: source))
                    }
                } catch { NSApp.presentError(error) }
            }
        } label: {
            Label(cs ? "Ze šablony" : "From Template", systemImage: "doc.on.doc")
        }
    }
}
