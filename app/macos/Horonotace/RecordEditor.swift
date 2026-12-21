import SwiftUI

extension Workspace {
    func recordEditor(_ binding: Binding<Draft>) -> some View {
        let session = binding.wrappedValue
        let action = session.change.action
        let problems = checked == transaction ? proposal?.issues ?? [] : []
        let specs = form?.fields?[session.kind] ?? []
        let important = ["nazev", "typ", "role", "id", "ustroji", "zuby", "zuby_nejistota", "doklad",
                         "jistota", "druh", "nese", "z", "do", "perioda", "ukazuje", "pozn"]
        let primary = specs.filter { $0.required || important.contains($0.key) || session.original[$0.key] != nil }
            .sorted { (important.firstIndex(of: $0.key) ?? 99) < (important.firstIndex(of: $1.key) ?? 99) }
        let other = specs.filter { field in !primary.contains(where: { $0.key == field.key }) }
        return VStack(alignment: .leading, spacing: 0) {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    Text(title(session.kind)).font(.title2.bold())
                    if action == "linear" {
                        Text(cs ? "Přidá nové prvky, ústrojí, hřídele a vazby. Stávající záznamy zůstanou zachované." :
                                "Add new elements, assemblies, arbors and connections. Existing records stay intact.")
                            .foregroundStyle(.secondary)
                        let example = form?.english == true ? "96/12-96/12-90/12-Ew30-An" : "96/12-96/12-90/12-Kk30-Ko"
                        TextField(example, text: binding.change.line, axis: .vertical)
                            .font(.body.monospaced()).lineLimit(3...10)
                        Button(cs ? "Vložit ukázku" : "Use example") {
                            binding.wrappedValue.change.line = example
                        }
                    } else if action != "save" {
                        Text(session.original["nazev"] ?? session.original["id"] ??
                             session.original["reference"] ?? session.original["typ"] ?? session.change.path)
                        if action == "remove" {
                            Text(cs ? "Odstranit tento záznam?" : "Remove this record?")
                        } else {
                            Text(action == "up" ? (cs ? "Posunout o řádek výš?" : "Move up one row?") :
                                    (cs ? "Posunout o řádek níž?" : "Move down one row?"))
                        }
                    } else {
                        ForEach(primary) { field in
                            fieldEditor(field, binding, problems)
                        }
                        if !other.isEmpty {
                            DisclosureGroup(cs ? "Další vlastnosti" : "More properties") {
                                VStack(alignment: .leading, spacing: 14) {
                                    ForEach(other) { field in fieldEditor(field, binding, problems) }
                                }.padding(.top, 8)
                            }
                        }
                    }
                    ForEach(problems.filter { issue in
                        !specs.contains { issue.path == $0.sourceKey || issue.path.hasPrefix($0.sourceKey + "/") }
                    }, id: \.self) { issue in
                        Text("\(issue.path) · \(issue.message)").foregroundStyle(.red)
                    }
                }.padding(16).frame(maxWidth: .infinity, alignment: .leading)
            }
            Divider()
            if let message = problem ?? problems.first?.message {
                Text(message).foregroundStyle(.red).lineLimit(3).textSelection(.enabled).padding(10)
            } else if action == "save" || action == "linear" {
                Text(cs ? "Do dokumentu se změny zapíšou tlačítkem Použít." :
                        "Click Apply to include these changes in the document.")
                    .font(.caption).foregroundStyle(.secondary).padding(.horizontal, 12).padding(.top, 8)
            }
            HStack {
                Button(cs ? "Zrušit" : "Cancel") { draft = nil }.keyboardShortcut(.cancelAction)
                Spacer()
                Button(action == "remove" ? (cs ? "Odstranit" : "Remove") : (cs ? "Použít" : "Apply")) {
                    applyDraft()
                }.buttonStyle(.borderedProminent).disabled(candidate == nil)
            }.padding(12)
        }.textFieldStyle(.roundedBorder)
    }

    private func choices(_ field: Field) -> [String] {
        let kinds: [String]
        switch field.key {
        case "ustroji": kinds = ["ustroji"]
        case "nese", "pres", "prvek", "nosic", "cte/stupnice", "cte/ukazatel": kinds = ["prvek"]
        case "unasec": kinds = ["hridel"]
        case "z", "do": kinds = ["ustroji", "prvek", "hridel"]
        default: return field.options
        }
        return Record.referenceOptions(for: kinds, in: records, issues: issues)
    }

    private func fieldEditor(_ field: Field, _ binding: Binding<Draft>, _ errors: [Issue]) -> some View {
        let key = field.key
        let value = Binding<String>(
            get: { binding.wrappedValue.change.values[key] ?? binding.wrappedValue.original[key] ?? "" },
            set: { newValue in
                let original = binding.wrappedValue.original[key] ?? ""
                binding.wrappedValue.change.values[key] = original == newValue ? nil : newValue
            })
        let options = choices(field)
        let hint = key == "id" ? (cs ? "Doplní se automaticky" : "Generated automatically") :
            (field.type == "array" ? (cs ? "Oddělte čárkou" : "Separate with commas") :
             (field.type == "object" ? (cs ? "klíč = text" : "key = text") : ""))
        let label = title(key) + (field.required && key != "id" ? " *" : "")
        return VStack(alignment: .leading, spacing: 4) {
            HStack {
                Text(label).font(.callout.weight(.medium))
                if !field.help.isEmpty {
                    Image(systemName: "info.circle").foregroundStyle(.secondary).help(field.help)
                }
                Spacer()
                Text(field.sourceKey).font(.caption.monospaced()).foregroundStyle(.tertiary)
            }
            HStack {
                TextField(hint, text: value, axis: .vertical)
                    .accessibilityLabel(label).lineLimit(1...7).autocorrectionDisabled()
                if !options.isEmpty {
                    Menu {
                        ForEach(options, id: \.self) { option in
                            Button(field.labels[option].map { "\($0) · \(option)" } ?? option) {
                                if field.type == "array" {
                                    var list = value.wrappedValue.components(separatedBy: ",")
                                        .map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }
                                    if list.contains(option) { list.removeAll { $0 == option } } else { list.append(option) }
                                    value.wrappedValue = list.joined(separator: ", ")
                                } else { value.wrappedValue = option }
                            }
                        }
                    } label: { Image(systemName: "chevron.down.circle") }
                    .menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize()
                    .accessibilityLabel(cs ? "Možnosti pro \(label)" : "Options for \(label)")
                }
            }
            if field.type == "object" {
                Text(cs ? "Jeden nápis na řádek. Uvozovky zachovají mezery i rovnítka v klíči. Nový řádek uvnitř uvozovek zapište jako \\n." :
                        "One label per line. Double quotes preserve spaces and equals signs in keys. Use \\n inside quotes for a line break.")
                    .font(.caption).foregroundStyle(.secondary)
            }
            if let error = errors.first(where: { $0.path == field.sourceKey || $0.path.hasPrefix(field.sourceKey + "/") }) {
                Text(error.message).font(.caption).foregroundStyle(.red)
            }
        }
    }
}
