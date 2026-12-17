import SwiftUI

enum Examples {
    private static let directory = PythonCore.root.appendingPathComponent("examples")
    static let names = ((try? FileManager.default.contentsOfDirectory(atPath: directory.path)) ?? [])
        .filter { $0.hasSuffix(".yaml") }.map { String($0.dropLast(5)) }.sorted()
    static let revision = (try? String(contentsOf: PythonCore.root.appendingPathComponent("revision.txt"),
                                       encoding: .utf8).trimmingCharacters(in: .newlines)) ?? "?"
    static func text(_ name: String) throws -> String {
        try String(contentsOf: directory.appendingPathComponent(name + ".yaml"), encoding: .utf8)
    }
}

@main
struct HoronotaceApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) private var delegate

    var body: some Scene {
        Settings { EmptyView() }
            .commands { CommandGroup(replacing: .appSettings) {} }
    }
}

@MainActor
final class AppDelegate: NSObject, NSApplicationDelegate {
    private var window: NSWindow?

    func applicationDidFinishLaunching(_ notification: Notification) {
        // Create the single preview window even if there is no restorable scene.
        let window = NSWindow(contentViewController: NSHostingController(rootView: ContentView()))
        window.title = "Horonotace"
        window.styleMask = [.titled, .closable, .miniaturizable, .resizable]
        window.isReleasedWhenClosed = false
        window.setContentSize(NSSize(width: 1280, height: 800))
        window.contentMinSize = NSSize(width: 920, height: 540)
        window.center()
        window.makeKeyAndOrderFront(nil)
        self.window = window
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

struct ContentView: View {
    @StateObject private var preview = Preview()
    @State private var core = PythonCore()
    @State private var name = "vezni-pocitadlo"
    @State private var request = Request(text: (try? Examples.text("vezni-pocitadlo")) ?? "")
    @State private var status = ""
    @State private var problem: String?
    @State private var terse = ""
    @State private var validation = ""
    @State private var first = true

    var body: some View {
        VStack(spacing: 0) {
            HStack {
                Picker("Příklad", selection: $name) {
                    ForEach(Examples.names, id: \.self) { Text($0) }
                }.frame(maxWidth: 270)
                Spacer()
                Picker("Pohled", selection: $request.layer) {
                    Text("Elevace").tag("C")
                    Text("Číselník").tag("D")
                    Text("Čelní pohled").tag("E")
                    Text("Ústrojí").tag("overview")
                }.pickerStyle(.segmented).labelsHidden().fixedSize()
                Picker("Styl", selection: $request.styl) {
                    ForEach(["web", "tisk", "tisk-barva", "prezentace", "clanek"], id: \.self) { Text($0) }
                }.labelsHidden().frame(width: 122)
                Picker("Jazyk", selection: $request.lang) {
                    Text("Česky").tag("cs")
                    Text("English").tag("en")
                }.labelsHidden().frame(width: 98)
            }.padding(12)
            Divider()
            HSplitView {
                VStack(alignment: .leading, spacing: 6) {
                    Text("YAML · Změny se neukládají").font(.caption).foregroundStyle(.secondary)
                        .padding(.horizontal, 10).padding(.top, 8)
                    TextEditor(text: $request.text)
                        .font(.system(.body, design: .monospaced))
                        .autocorrectionDisabled().padding(.horizontal, 5)
                }.frame(minWidth: 280, idealWidth: 400)
                PreviewView(preview: preview).frame(minWidth: 470)
            }
            Divider()
            VStack(alignment: .leading, spacing: 4) {
                if let problem {
                    Text(problem).foregroundStyle(.red).lineLimit(4)
                } else if !terse.isEmpty {
                    Text(terse).font(.caption.monospaced()).lineLimit(2)
                }
                HStack {
                    Text(validation).lineLimit(2)
                    Spacer()
                    Text(status)
                    Text("· Notace \(Examples.revision)").foregroundStyle(.secondary)
                }
            }.font(.caption).padding(10).textSelection(.enabled)
        }
        .onChange(of: name) { _, selected in
            do {
                request.text = try Examples.text(selected)
                request.layer = selected == "ukazka-prehled" ? "overview" : "C"
            } catch { problem = error.localizedDescription }
        }
        .task(id: request) {
            if let index = CommandLine.arguments.firstIndex(of: "--benchmark") {
                await Benchmark.run(core, preview, arguments: Array(CommandLine.arguments.dropFirst(index + 1)))
            } else {
                await update(request)
            }
        }
    }

    private func update(_ input: Request) async {
        do {
            if !first { try await Task.sleep(for: .milliseconds(220)) }
            first = false
            status = "Vykresluji…"
            validation = ""
            terse = ""
            let time = try await preview.render(input, using: core)
            problem = nil
            status = String(format: "Kreslení %.1f ms", time)
        } catch {
            guard !Task.isCancelled else { return }
            status = "Náhled není aktuální"
            problem = error.localizedDescription
            return
        }
        do {
            let schema = try await core.send(Request(op: "validate", text: input.text))
            try Task.checkCancellation()
            validation = schema.errors?.first ?? "Schéma v pořádku · \(schema.validator ?? "")"
            let linear = try await core.send(Request(op: "terse", text: input.text))
            try Task.checkCancellation()
            terse = linear.terse ?? ""
        } catch {
            guard !Task.isCancelled else { return }
            problem = error.localizedDescription
        }
    }
}
