import SwiftUI
import UniformTypeIdentifiers

struct Draft: Equatable {
    let source: String
    let kind: String
    let original: [String: String]
    var change: Change

    init(_ source: String, record: Record, change: Change) {
        self.source = source
        kind = record.kind
        original = record.values
        self.change = change
    }

    init(_ source: String, kind: String, path: String, values: [String: String] = [:],
         action: String = "save", defaults: [String: String] = [:]) {
        self.source = source
        self.kind = kind
        original = values
        change = Change(action: action, path: path, values: defaults)
    }
}

struct Workspace: View {
    @Binding var document: ClockDocument
    let fileURL: URL?
    @AppStorage("uiLanguage") var language = "cs"
    @State var selection = "hlavicka"
    @State var selectedPart: String?
    @State var scrollRequest = UUID()
    @State private var showCalculations = false
    @State var sourceMode = false
    @State var form: Response?
    @State var inspected: Request?
    @State var draft: Draft?
    @State var proposal: Response?
    @State var checked: Request?
    @State var problem: String?
    @State var layer = "C"
    @State var style = "web"
    @State var diagramLanguage = "cs"
    @StateObject var preview = Preview()
    @State private var core = PythonCore()
    @State private var backup: URL?
    @State private var backupError: String?
    @State private var exportError: String?
    @State private var exporting = false
    @State private var converting = false
    @State private var conversionError: String?

    var cs: Bool { language == "cs" }
    var records: [Record] { form?.records ?? [] }
    var issues: [Issue] { form?.issues ?? [] }
    var inspection: Request { Request(op: "inspect", text: document.text, lang: language) }
    var transaction: Request { Request(op: "edit", text: document.text, lang: language, change: draft?.change) }
    var candidate: String? { checked == transaction && draft != nil ? proposal?.text : nil }
    var request: Request {
        Request(text: candidate ?? document.text, layer: layer, lang: diagramLanguage, styl: style)
    }
    var current: Bool {
        (draft == nil ? inspected == inspection : candidate != nil) && preview.rendered == request
    }
    var calculations: Calculations? {
        if draft != nil { return candidate == nil ? nil : proposal?.calculations }
        return inspected == inspection ? form?.calculations : nil
    }

    private var highlighted: String? {
        guard current else { return nil }
        if let draft, draft.kind == "prvek" {
            if draft.change.action == "remove" { return nil }
            return draft.change.values["id"] ?? draft.original["id"]
        }
        return selectedPart
    }

    private func pick(_ id: String) {
        guard current, draft == nil, !emptyMovement,
              let part = Record.element(id, in: records) else { return }
        sourceMode = false
        let assembly = records.first { $0.kind == "ustroji" && $0["id"] == part["ustroji"] }
        if selection != "stroj/prvky" { selection = assembly?.path ?? "stroj/prvky" }
        selectedPart = id
        scrollRequest = UUID()
    }
    private var emptyMovement: Bool {
        inspected == inspection && issues.isEmpty && candidate == nil &&
        !records.contains { ["ustroji", "prvek", "hridel", "vazba"].contains($0.kind) }
    }
    var canExport: Bool {
        current && draft == nil && issues.isEmpty && !emptyMovement && !exporting &&
        preview.exportable && preview.problem == nil
    }

    var body: some View {
        VStack(spacing: 0) {
            HSplitView {
                outline.frame(minWidth: 178, idealWidth: 215, maxWidth: 255)
                center.frame(minWidth: 330, idealWidth: 420, maxWidth: 500)
                drawing.frame(minWidth: 400, idealWidth: 680, maxWidth: .infinity).layoutPriority(1)
            }
            Divider()
            status
        }
        .frame(minWidth: 980, minHeight: 575)
        .toolbar {
            ToolbarItemGroup {
                TemplateMenu()
                Picker(cs ? "Rozhraní" : "Interface", selection: $language) {
                    Text("Čeština").tag("cs")
                    Text("English").tag("en")
                }.labelsHidden().frame(width: 105).disabled(draft != nil)
                Menu {
                    ForEach(DiagramExport.allCases) { format in
                        Button(format.title) { export(format) }
                    }
                } label: { Label("Export", systemImage: "square.and.arrow.up") }
                .disabled(!canExport)
            }
        }
        .onAppear {
            if fileURL?.deletingPathExtension().lastPathComponent == "ukazka-prehled" ||
                (document.text.contains("soubor:") && !document.text.contains("prvky:")) {
                layer = "overview"
            }
        }
        .onChange(of: document.bytes) {
            if draft?.source.utf8.elementsEqual(document.text.utf8) != true { draft = nil }
            saveRecovery(document.text)
        }
        .task(id: transaction) { await refresh(transaction) }
        .task(id: request) { await preview.refresh(request, using: core) }
        .onReceive(preview.selection.picks) { pick($0) }
        .alert(cs ? "Export se nezdařil" : "Export failed", isPresented: Binding(
            get: { exportError != nil }, set: { if !$0 { exportError = nil } }
        )) { Button("OK") {} } message: { Text(exportError ?? "") }
    }

    private func refresh(_ input: Request) async {
        problem = nil
        do {
            if input.change == nil {
                proposal = nil
                checked = nil
                let query = inspection
                if inspected == query { return }
                try await Task.sleep(for: .milliseconds(120))
                let response = try await core.send(query)
                try Task.checkCancellation()
                guard inspection == query else { return }
                form = response
                inspected = query
                if let id = selectedPart, Record.element(id, in: records) == nil { selectedPart = nil }
            } else {
                try await Task.sleep(for: .milliseconds(165))
                let response = try await core.send(input)
                try Task.checkCancellation()
                guard transaction == input else { return }
                proposal = response
                checked = input
            }
        } catch {
            guard !Task.isCancelled else { return }
            if input.change == nil { form = nil; inspected = nil }
            checked = nil
            problem = error.localizedDescription
        }
    }

    private func saveRecovery(_ source: String) {
        do {
            if backup == nil {
                let name = String((fileURL?.deletingPathExtension().lastPathComponent ?? "Horonotace").prefix(40))
                backup = try Backups.directory().appendingPathComponent("\(name)-\(UUID().uuidString).yaml")
            }
            if let backup { try Backups.write(source, to: backup) }
            backupError = nil
        } catch { backupError = error.localizedDescription }
    }

    func applyDraft() {
        guard let draft, let candidate, document.text.utf8.elementsEqual(draft.source.utf8) else { return }
        if draft.kind == "prvek" {
            selectedPart = draft.change.action == "remove" ? nil : draft.change.values["id"] ?? draft.original["id"]
        }
        if draft.kind == "ustroji" {
            if draft.change.action == "remove" { selection = "stroj/ustroji" }
            else { selection = draft.change.neighbor ?? proposal?.path ?? "stroj/ustroji" }
        } else if draft.change.action == "linear" { selection = "stroj/ustroji" }
        self.draft = nil
        proposal = nil
        checked = nil
        if !document.text.utf8.elementsEqual(candidate.utf8) { document = ClockDocument(text: candidate) }
    }

    private var conversionTitle: String {
        if converting { return cs ? "Převádím…" : "Converting…" }
        guard let english = form?.english else { return cs ? "Převést YAML" : "Convert YAML" }
        if english { return cs ? "YAML do češtiny" : "YAML to Czech" }
        return cs ? "YAML do angličtiny" : "YAML to English"
    }

    private var canConvert: Bool {
        !converting && draft == nil && inspected == inspection && form?.english != nil && issues.isEmpty
    }

    private func convertYAML() async {
        guard canConvert, let english = form?.english else { return }
        converting = true
        defer { converting = false }
        let source = document.text
        let query = Request(op: "convert", text: source, target: english ? "cs" : "en")
        do {
            let response = try await core.send(query)
            // One document replacement, just like Apply in the form. Never
            // overwrite typing, Undo or a new form draft during the request.
            guard draft == nil, document.text.utf8.elementsEqual(source.utf8) else { return }
            guard let text = response.text else { throw PreviewError("Missing YAML") }
            document = ClockDocument(text: text)
        } catch {
            guard draft == nil, document.text.utf8.elementsEqual(source.utf8) else { return }
            let message = cs ? "Zápis zůstal beze změny. Zkontrolujte klíče a sdílené kotvy YAML." :
                               "Your document is unchanged. Check the keys and shared YAML anchors."
            conversionError = message + "\n\n" + error.localizedDescription
        }
    }

    private var center: some View {
        VStack(spacing: 0) {
            HStack {
                Picker("", selection: $sourceMode) {
                    Text(cs ? "Formulář" : "Form").tag(false)
                    Text("YAML").tag(true)
                }.labelsHidden().pickerStyle(.segmented).disabled(draft != nil)
                Button(conversionTitle) {
                    Task { await convertYAML() }
                }
                .fixedSize()
                .disabled(!canConvert)
                .help(cs ? "Převést klíče a řízené hodnoty YAML. Komentáře a identifikátory zůstanou zachované." :
                           "Convert YAML keys and vocabulary values. Keep comments and identifiers.")
            }.padding(10)
            .alert(cs ? "Převod YAML se nezdařil" : "YAML conversion failed", isPresented: Binding(
                get: { conversionError != nil }, set: { if !$0 { conversionError = nil } }
            )) { Button("OK") {} } message: { Text(conversionError ?? "") }
            Divider()
            if sourceMode {
                YAMLSource(text: $document.text)
            } else if let draft = Binding($draft) {
                recordEditor(draft)
            } else if records.isEmpty {
                ContentUnavailableView("Model", systemImage: "doc.text",
                    description: Text(problem ?? issues.first?.message ?? (cs ? "Načítám…" : "Loading…")))
            } else {
                formList.disabled(inspected != inspection)
            }
        }
    }

    private var drawing: some View {
        VStack(spacing: 0) {
            HStack {
                Picker(cs ? "Pohled" : "View", selection: $layer) {
                    Text(cs ? "Elevace" : "Elevation").tag("C")
                    Text(cs ? "Čelní" : "Front").tag("E")
                    Text(cs ? "Číselník" : "Dial").tag("D")
                    Text(cs ? "Přehled" : "Overview").tag("overview")
                }.labelsHidden().pickerStyle(.segmented)
            }.padding(.horizontal, 12).padding(.top, 10)
            HStack {
                Picker(cs ? "Styl" : "Style", selection: $style) {
                    Text("Web").tag("web")
                    Text(cs ? "Tisk" : "Print").tag("tisk")
                    Text(cs ? "Tisk barevně" : "Colour print").tag("tisk-barva")
                    Text(cs ? "Prezentace" : "Slides").tag("prezentace")
                    Text(cs ? "Článek" : "Article").tag("clanek")
                }.frame(maxWidth: 190)
                Spacer()
                Picker(cs ? "Popisky" : "Labels", selection: $diagramLanguage) {
                    Text("CS").tag("cs")
                    Text("EN").tag("en")
                }.pickerStyle(.segmented).fixedSize()
            }.padding(12)
            Divider()
            ZStack {
                PreviewView(preview: preview, selected: highlighted, interactive: current && draft == nil && !emptyMovement)
                    .opacity(emptyMovement ? 0 : (current ? 1 : 0.18))
                if emptyMovement && draft == nil {
                    ContentUnavailableView {
                        Label(cs ? "Prázdný stroj" : "Empty movement", systemImage: "gearshape.2")
                    } description: {
                        Text(cs ? "Přidejte první ústrojí nebo vložte soukolí. Výkres se objeví zde." :
                                "Add an assembly or insert a train to see your drawing here.")
                    } actions: {
                        Button(title("linear")) {
                            sourceMode = false
                            draft = Draft(document.text, kind: "linear", path: "", action: "linear")
                        }.buttonStyle(.borderedProminent)
                        TemplateMenu().fixedSize()
                    }
                } else if !current {
                    if let message = problem ?? preview.problem {
                        Text(message).lineLimit(5).textSelection(.enabled).padding().background(.regularMaterial,
                            in: RoundedRectangle(cornerRadius: 10)).padding()
                    } else if draft != nil && checked == transaction && candidate == nil {
                        Text(cs ? "Doplňte údaje" : "Complete the fields")
                    } else { ProgressView().controlSize(.small) }
                }
            }
            Divider()
            VStack(alignment: .leading, spacing: 6) {
                HStack {
                    Picker("", selection: $showCalculations) {
                        Text(cs ? "Lineární zápis" : "Linear notation").tag(false)
                        Text(cs ? "Výpočty" : "Calculations").tag(true)
                    }.labelsHidden().pickerStyle(.segmented).fixedSize()
                    Spacer()
                    if let warnings = calculations?.warnings, !warnings.isEmpty {
                        Image(systemName: "exclamationmark.triangle.fill")
                            .foregroundStyle(.orange).help(warnings.joined(separator: "\n"))
                    }
                    if !showCalculations {
                        Button {
                            NSPasteboard.general.clearContents()
                            NSPasteboard.general.setString(preview.terse, forType: .string)
                        } label: { Label(cs ? "Kopírovat" : "Copy", systemImage: "doc.on.doc") }
                        .disabled(preview.terse.isEmpty || !current)
                    }
                }
                if showCalculations {
                    calculationPanel
                } else {
                    linearPanel
                }
            }.padding(12)
        }
    }

    private var calculationPanel: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                if let report = calculations, !report.sections.isEmpty || !report.warnings.isEmpty {
                    ForEach(report.warnings.indices, id: \.self) { i in
                        Label(report.warnings[i], systemImage: "exclamationmark.triangle").foregroundStyle(.orange)
                    }
                    ForEach(report.sections.indices, id: \.self) { i in
                        let group = report.sections[i]
                        Text(group.title).font(.headline)
                        ForEach(group.rows.indices, id: \.self) { j in
                            HStack(alignment: .firstTextBaseline) {
                                Text(group.rows[j].label).foregroundStyle(.secondary)
                                Spacer()
                                Text(group.rows[j].value).monospacedDigit().multilineTextAlignment(.trailing)
                            }
                        }
                        Divider()
                    }
                } else if (draft == nil && inspected != inspection && problem == nil) ||
                          (draft != nil && checked != transaction && problem == nil) {
                    Text(cs ? "Počítám…" : "Calculating…")
                } else {
                    Text(cs ? "Pro výpočet doplňte údaje soukolí a opravte případné chyby." :
                        "Complete the train data and correct any errors to see calculations.")
                }
            }.frame(maxWidth: .infinity, alignment: .leading).textSelection(.enabled).padding(.trailing, 8)
        }.frame(height: 152)
    }

    private var linearPanel: some View {
        ScrollView {
            if current, let error = preview.linearProblem {
                Text(cs ? "Lineární zápis se nepodařilo vytvořit. \(error)" :
                        "Could not generate linear notation. \(error)")
                    .foregroundStyle(.orange).textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            } else {
                Text(!current || preview.terse.isEmpty ? "—" : preview.terse)
                    .font(.system(.callout, design: .monospaced)).textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }.frame(minHeight: 45, maxHeight: 100)
    }

    private var status: some View {
        HStack {
            if let error = backupError ?? problem ?? (current ? preview.problem : nil) {
                Label(error, systemImage: "exclamationmark.triangle").foregroundStyle(.red)
            } else if let issue = issues.first {
                Label("\(issue.path) · \(issue.message)", systemImage: "exclamationmark.triangle")
                    .foregroundStyle(.orange).help(issues.map { "\($0.path) · \($0.message)" }.joined(separator: "\n"))
            } else if draft != nil {
                Label(cs ? "Návrh · potvrďte změny" : "Draft · apply to save changes", systemImage: "pencil")
            } else if inspected == inspection {
                Label(cs ? "Model je platný" : "Valid model", systemImage: "checkmark.circle.fill")
                    .foregroundStyle(.green)
            }
            Spacer()
            if let backup {
                Button { NSWorkspace.shared.activateFileViewerSelecting([backup]) } label: {
                    Label(cs ? "Záloha" : "Backup", systemImage: "clock.arrow.circlepath")
                }.buttonStyle(.borderless)
            }
            Text("Horonotace \(records.first?["horonotace"] ?? "–") · \(Examples.revision)").foregroundStyle(.secondary)
        }.font(.caption).lineLimit(2).padding(.vertical, 7).padding(.horizontal, 12)
    }

    private func export(_ format: DiagramExport) {
        guard canExport, let svg = preview.svg else { return }
        let dialog = NSSavePanel()
        dialog.allowedContentTypes = [format.contentType]
        let name = fileURL?.deletingPathExtension().lastPathComponent ?? "Horonotace"
        dialog.nameFieldStringValue = "\(name)-\(layer)-\(diagramLanguage)-\(style).\(format.rawValue)"
        guard dialog.runModal() == .OK, let url = dialog.url else { return }
        exporting = true
        Task {
            defer { exporting = false }
            do { try await format.data(svg).write(to: url, options: .atomic) }
            catch { exportError = error.localizedDescription }
        }
    }
}
