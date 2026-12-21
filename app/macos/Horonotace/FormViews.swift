import SwiftUI

extension Workspace {
    func title(_ key: String) -> String {
        let labels: [String: (String, String)] = [
            "hlavicka": ("Hlavička", "Header"), "konstrukce": ("Konstrukce", "Construction"),
            "ustroji": ("Ústrojí", "Assemblies"), "prvek": ("Prvky", "Elements"),
            "hridel": ("Hřídele", "Arbors"), "vazba": ("Vazby", "Connections"),
            "reference": ("Reference", "References"), "prstenec": ("Prstence", "Rings"),
            "znacka": ("Značky", "Marks"), "linear": ("Vložit soukolí", "Insert train"),
            "id": ("Identifikátor", "Identifier"), "nazev": ("Název", "Name"),
            "typ": ("Typ", "Type"), "autor": ("Autor", "Author"), "misto": ("Místo", "Location"),
            "datace": ("Datace", "Date"), "funkce": ("Funkce", "Functions"), "inv": ("Inventární číslo", "Inventory no."),
            "sbirka": ("Sbírka", "Collection"), "pozn": ("Poznámka", "Note"), "material": ("Materiál", "Material"),
            "pohled": ("Pohled", "View"), "role": ("Role", "Role"), "zuby": ("Počet zubů", "Teeth"),
            "zuby_nejistota": ("Odchylka ±", "Uncertainty ±"), "doklad": ("Zdroj", "Source"),
            "jistota": ("Jistota", "Certainty"), "druh": ("Druh", "Kind"), "z": ("Z", "From"),
            "do": ("Do", "To"), "pres": ("Přes", "Via"), "popis": ("Popis", "Description"),
            "pohon": ("Pohon", "Drive"), "umisteni": ("Umístění", "Placement"), "nese": ("Nese", "Carries"),
            "osa": ("Osa", "Axis"), "perioda": ("Perioda", "Period"), "ukazuje": ("Ukazuje", "Indicates"),
            "sablona": ("Šablona", "Template"), "lano": ("Lano", "Cord"), "otacky": ("Otáčky", "Turns"),
            "prumer": ("Průměr", "Diameter"), "poloha": ("Poloha", "Position"), "soubor": ("Soubor", "File"),
            "unasec": ("Unášeč", "Carrier"), "uhel": ("Úhel", "Angle"), "smer": ("Směr", "Direction"),
            "vyska": ("Výška", "Height"), "delka": ("Délka", "Length"), "pocet": ("Počet", "Count"),
            "chody": ("Chody", "Starts"), "zuby_segmentu": ("Zuby segmentu", "Segment teeth"),
            "ozubeni": ("Ozubení", "Gearing"), "ulozeni": ("Uložení", "Mount"),
            "roztecny_prumer": ("Roztečný průměr", "Pitch diameter"), "vnejsi_prumer": ("Vnější průměr", "Outer diameter"),
            "zavity": ("Závity", "Coils"), "cil": ("Cílová perioda", "Target period"), "nastaveni": ("Nastavení", "Setting"),
            "pohyb": ("Pohyb", "Motion"), "smysl": ("Smysl otáčení", "Rotation"), "azimut": ("Azimut", "Azimuth"),
            "prstence": ("Prstence", "Rings"), "vnejsi": ("Vnější", "Outer"), "vnitrni": ("Vnitřní", "Inner"),
            "nosic": ("Nosič", "Carrier"), "cislice": ("Číslice", "Numerals"), "opakovani": ("Opakování", "Repetition"),
            "cislovani": ("Číslování", "Numbering"), "deleni": ("Dělení", "Division"), "nahore": ("Nahoře", "Top"),
            "stupnice_zapadu": ("Stupnice západů", "Sunset scale"),
            "hranice": ("Hranice polí", "Field boundaries"), "vystrednost": ("Výstřednost", "Eccentricity"),
            "vystrednost_uhel": ("Směr výstřednosti", "Eccentricity direction"), "apsidy": ("Přímka apsid", "Line of apsides"),
            "texty": ("Texty", "Labels"), "znak": ("Znak", "Symbol"), "hmatniky": ("Hmatníky", "Tactile marks"),
            "u": ("U čísla", "At number"), "cte/stupnice": ("Čte · stupnice", "Reading · scale"),
            "cte/ukazatel": ("Čte · ukazatel", "Reading · hand"), "odkud/soubor": ("Vstup · soubor", "Input · file"),
            "odkud/prvek": ("Vstup · prvek", "Input · element"), "kam/soubor": ("Výstup · soubor", "Output · file"),
            "kam/prvek": ("Výstup · prvek", "Output · element"), "horonotace": ("Verze notace", "Notation version")
        ]
        guard let pair = labels[key] else { return key.capitalized }
        return cs ? pair.0 : pair.1
    }

    private func items(_ kind: String) -> [Record] { records.filter { $0.kind == kind } }

    private func sidebarItem(_ id: String, _ label: String, _ icon: String) -> some View {
        Label(label, systemImage: icon).lineLimit(1).help(label).tag(id)
    }

    var outline: some View {
        VStack(spacing: 0) {
            List(selection: Binding(get: { selection }, set: {
                selection = $0
                selectedPart = nil
            })) {
                Section(cs ? "Dokument" : "Document") {
                    sidebarItem("hlavicka", title("hlavicka"), "doc.text")
                    sidebarItem("stroj/konstrukce", title("konstrukce"), "square.stack.3d.up")
                }
                Section(title("ustroji")) {
                    sidebarItem("stroj/ustroji", cs ? "Všechna ústrojí" : "All assemblies", "square.grid.2x2")
                    ForEach(items("ustroji")) { item in
                        sidebarItem(item.path, item.values["nazev"] ?? item["id"], "gearshape.2")
                    }
                }
                Section(cs ? "Celý stroj" : "Movement") {
                    sidebarItem("stroj/prvky", title("prvek"), "gearshape")
                    sidebarItem("stroj/hridele", title("hridel"), "circle.dotted")
                    sidebarItem("stroj/vazby", title("vazba"), "link")
                    sidebarItem("reference", title("reference"), "books.vertical")
                }
            }.listStyle(.sidebar).onChange(of: selection) { sourceMode = false }
            Divider()
            VStack(alignment: .leading, spacing: 10) {
                Button {
                    sourceMode = false
                    draft = Draft(document.text, kind: "ustroji", path: "stroj/ustroji")
                } label: { Label(cs ? "Nové ústrojí" : "New assembly", systemImage: "plus.circle") }
                Button {
                    sourceMode = false
                    draft = Draft(document.text, kind: "linear", path: "", action: "linear")
                } label: { Label(title("linear"), systemImage: "text.badge.plus") }
            }.buttonStyle(.borderless).frame(maxWidth: .infinity, alignment: .leading).padding()
                .disabled(inspected != inspection || records.isEmpty)
        }.disabled(draft != nil)
    }

    var formList: some View {
        ScrollViewReader { reader in
            formRows.onChange(of: scrollRequest, initial: true) {
                if let id = selectedPart, let part = Record.element(id, in: records) {
                    reader.scrollTo(part.path, anchor: .center)
                }
            }
        }.id(selection)
    }

    private var formRows: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                if let selected = records.first(where: { $0.path == selection }) {
                    if selected.kind == "ustroji" {
                        assembly(selected)
                    } else {
                        HStack {
                            Text(title(selected.kind)).font(.title2.bold())
                            Spacer()
                            Button(cs ? "Upravit" : "Edit") { begin(selected) }
                        }
                        ForEach(form?.fields?[selected.kind] ?? []) { field in
                            if let value = selected.values[field.key] {
                                VStack(alignment: .leading, spacing: 4) {
                                    Text(title(field.key)).font(.caption).foregroundStyle(.secondary)
                                    Text(value.isEmpty ? "—" : value).textSelection(.enabled)
                                }.help(field.help)
                                Divider()
                            }
                        }
                        if let issue = issues.first(where: { $0.path.hasPrefix(selected.sourcePath + "/") }) {
                            Text(issue.message).foregroundStyle(.red)
                        }
                        if selection == "hlavicka" && items("ustroji").isEmpty {
                            Text(cs ? "Zadejte název a druh hodin. Potom vlevo přidejte ústrojí nebo vložte soukolí z lineárního zápisu." :
                                    "Enter a name and clock type. Then add an assembly or insert a train from linear notation.")
                                .foregroundStyle(.secondary)
                        }
                    }
                } else {
                    switch selection {
                    case "stroj/prvky":
                        group("prvek", "stroj/prvky", items("prvek"))
                    case "stroj/hridele":
                        group("hridel", "stroj/hridele", items("hridel"))
                    case "stroj/vazby":
                        group("vazba", "stroj/vazby", items("vazba"))
                    case "reference":
                        group("reference", "reference", items("reference"))
                    default:
                        group("ustroji", "stroj/ustroji", items("ustroji"))
                    }
                }
            }.padding(16).frame(maxWidth: .infinity, alignment: .leading)
        }
    }

    @ViewBuilder private func assembly(_ item: Record) -> some View {
        let (parts, shafts, edges) = item.assemblyMembers(in: records)
        row(item)
        group("prvek", "stroj/prvky", parts, defaults: ["ustroji": item["id"]])
        group("hridel", "stroj/hridele", shafts)
        group("vazba", "stroj/vazby", edges)
    }

    private func group(_ kind: String, _ path: String, _ list: [Record],
                       defaults: [String: String] = [:]) -> some View {
        VStack(alignment: .leading, spacing: 7) {
            HStack {
                Text(title(kind)).font(.headline)
                Text("\(list.count)").foregroundStyle(.secondary).monospacedDigit()
                Spacer()
                Button {
                    draft = Draft(document.text, kind: kind, path: path, defaults: defaults)
                } label: { Label(cs ? "Přidat" : "Add", systemImage: "plus") }
            }
            ForEach(list) { item in
                row(item, in: list)
                if kind == "prvek" && (item["typ"] == (form?.english == true ? "dial" : "cifernik") ||
                                        item["sablona"] == (form?.english == true ? "rings" : "prstence")) {
                    DisclosureGroup(title("prstence")) {
                        nested(item.path + "/prstence", kind: "prstenec")
                    }.padding(.leading, 8)
                }
            }
        }
    }

    private func nested(_ path: String, kind: String) -> some View {
        VStack(alignment: .leading) {
            let rings = items(kind).filter { $0.path.hasPrefix(path + "/") }
            ForEach(rings) { item in
                row(item, in: rings)
                if kind == "prstenec" {
                    DisclosureGroup(title("znacka")) {
                        let marks = items("znacka").filter { $0.path.hasPrefix(item.path + "/znacky/") }
                        ForEach(marks) { row($0, in: marks) }
                        Button(cs ? "Přidat značku" : "Add mark") {
                            draft = Draft(document.text, kind: "znacka", path: item.path + "/znacky")
                        }
                    }
                }
            }
            Button(cs ? "Přidat prstenec" : "Add ring") {
                draft = Draft(document.text, kind: kind, path: path)
            }
        }.padding(8)
    }

    private func begin(_ item: Record, _ change: Change? = nil) {
        if item.kind == "prvek" { selectedPart = item.values["id"] }
        draft = Draft(document.text, record: item, change: change ?? Change(path: item.path))
    }

    private func row(_ item: Record, in visible: [Record] = []) -> some View {
        let v = item.values
        let heading = v["nazev"] ?? v["id"] ?? v["reference"] ?? v["typ"] ?? item["druh"]
        let detail = ["typ", "role", "nese", "z", "do", "prvek", "pocet", "pozn"].compactMap { v[$0] }
            .filter { $0 != heading }.joined(separator: " · ")
        let up = item.move("up", in: visible)
        let down = item.move("down", in: visible)
        let selectable = item.kind == "prvek" && Record.element(item["id"], in: records) != nil
        let chosen = selectable && selectedPart == item["id"]
        return HStack {
            Button {
                if selectable { selectedPart = item["id"] } else { begin(item) }
            } label: {
                HStack {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(heading.isEmpty ? title(item.kind) : heading).fontWeight(.medium).lineLimit(2)
                        if !detail.isEmpty { Text(detail).font(.caption).foregroundStyle(.secondary).lineLimit(2) }
                        if let issue = issues.first(where: { $0.path.hasPrefix(item.sourcePath + "/") }) {
                            Text(issue.message).foregroundStyle(.red).font(.caption)
                        }
                    }.frame(maxWidth: .infinity, alignment: .leading)
                    if let count = v["zuby"] {
                        Text(count + (v["zuby_nejistota"].map { " ± " + $0 } ?? ""))
                            .monospacedDigit().foregroundStyle(Color.accentColor)
                    }
                }.contentShape(Rectangle())
            }.buttonStyle(.plain).accessibilityAddTraits(chosen ? .isSelected : [])
            if selectable {
                Button { begin(item) } label: {
                    Label(cs ? "Upravit" : "Edit", systemImage: "pencil").labelStyle(.iconOnly)
                }.buttonStyle(.borderless).help(cs ? "Upravit prvek" : "Edit element")
            }
            Menu {
                Button(cs ? "Upravit" : "Edit") { begin(item) }
                Button(cs ? "Posunout výš" : "Move up") { if let up { begin(item, up) } }.disabled(up == nil)
                Button(cs ? "Posunout níž" : "Move down") { if let down { begin(item, down) } }.disabled(down == nil)
                Divider()
                Button(cs ? "Odstranit" : "Remove", role: .destructive) {
                    begin(item, Change(action: "remove", path: item.path))
                }
            } label: { Image(systemName: "ellipsis.circle") }
                .menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize()
        }
        .padding(10).background(.quaternary.opacity(0.55), in: RoundedRectangle(cornerRadius: 8))
        .background(chosen ? Color.accentColor.opacity(0.18) : .clear, in: RoundedRectangle(cornerRadius: 8))
        .overlay(RoundedRectangle(cornerRadius: 8).stroke(chosen ? Color.accentColor : .clear, lineWidth: 1.5))
        .id(item.path)
    }
}
