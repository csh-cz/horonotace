import Darwin
import Foundation

struct PreviewError: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

struct Change: Equatable, Encodable {
    var action = "save"
    var path: String
    var values: [String: String] = [:]
    var line = ""
    var neighbor: String?
}

struct Record: Decodable, Identifiable {
    let path: String
    let sourcePath: String
    let kind: String
    let values: [String: String]
    var id: String { path }

    static func element(_ id: String, in records: [Record]) -> Record? {
        let matches = records.filter { $0.kind == "prvek" && $0.values["id"] == id }
        return !id.isEmpty && matches.count == 1 ? matches.first : nil
    }

    static func referenceOptions(for kinds: [String], in records: [Record], issues: [Issue]) -> [String] {
        // A malformed ID from an opened file must not become a menu choice.
        let invalid = Set(issues.map(\.path))
        var seen = Set<String>()
        return records.filter { kinds.contains($0.kind) && !invalid.contains($0.sourcePath + "/id") }
            .compactMap { $0.values["id"] }
            .filter { seen.insert($0).inserted }
    }

    func assemblyMembers(in records: [Record]) -> (parts: [Record], shafts: [Record], edges: [Record]) {
        let parts = records.filter { $0.kind == "prvek" && $0["ustroji"] == self["id"] }
        let ids = Set(parts.map { $0["id"] })
        let shafts = records.filter {
            $0.kind == "hridel" && !ids.isDisjoint(with: $0["nese"].components(separatedBy: ", "))
        }
        let related = ids.union([self["id"]]).union(shafts.map { $0["id"] })
        let edges = records.filter {
            $0.kind == "vazba" && (related.contains($0["z"]) || related.contains($0["do"]))
        }
        return (parts, shafts, edges)
    }

    /// The next visible row may not be adjacent in the YAML sequence.
    func move(_ action: String, in visible: [Record]) -> Change? {
        guard action == "up" || action == "down",
              let index = visible.firstIndex(where: { $0.path == path }) else { return nil }
        let other = index + (action == "up" ? -1 : 1)
        guard visible.indices.contains(other) else { return nil }
        return Change(action: action, path: path, neighbor: visible[other].path)
    }

    subscript(_ field: String) -> String { values[field] ?? "" }
}

struct Field: Decodable, Identifiable {
    let key: String
    let sourceKey: String
    let type: String
    let help: String
    let options: [String]
    let labels: [String: String]
    let required: Bool
    var id: String { key }
}

struct Issue: Decodable, Hashable {
    let path: String
    let message: String
}

struct Request: Equatable, Encodable {
    var op = "render"
    var text = ""
    var layer = "C"
    var lang = "cs"
    var styl = "web"
    var change: Change?
    var target: String?

    static func == (lhs: Request, rhs: Request) -> Bool {
        lhs.op == rhs.op && lhs.layer == rhs.layer && lhs.lang == rhs.lang &&
        lhs.styl == rhs.styl && lhs.target == rhs.target &&
        lhs.change == rhs.change && lhs.text.utf8.elementsEqual(rhs.text.utf8)
    }
}

struct Calculations: Decodable {
    struct Group: Decodable {
        struct Row: Decodable {
            let label: String
            let value: String
        }
        let title: String
        let rows: [Row]
    }
    let sections: [Group]
    let warnings: [String]
}

/// Coordinates share the drawing's viewBox. A missing ry denotes a wheel or sector.
struct DiagramRegion: Codable {
    let id: String
    let x, y, rx: Double
    let ry, angle, arc: Double?
}

struct Response: Decodable {
    let ok: Bool
    let error: String?
    let svg: String?
    let ms: Double
    let validator: String?
    let errors: [String]?
    let terse: String?
    let text: String?
    let path: String?
    let records: [Record]?
    let fields: [String: [Field]]?
    let english: Bool?
    let issues: [Issue]?
    let regions: [DiagramRegion]?
    let calculations: Calculations?
}

// One line in flight. Never suspend the actor in the middle of an exchange.
actor PythonCore {
    static let resources = Bundle.main.resourceURL!
    static let root = resources.appendingPathComponent("horonotace")
    private var process: Process?
    private var input: FileHandle?
    private var output: FileHandle?
    private let resourcesURL: URL
    private let timeout: TimeInterval

    init(resources: URL = PythonCore.resources, timeout: TimeInterval = 10) {
        resourcesURL = resources
        self.timeout = timeout
    }

    deinit {
        if let process, process.isRunning { process.terminate() }
    }

    private var now: TimeInterval { ProcessInfo.processInfo.systemUptime }

    func start() throws {
        if process?.isRunning == true { return }
        let child = Process()
        child.executableURL = resourcesURL.appendingPathComponent("python/bin/python3.12")
        let script = resourcesURL.appendingPathComponent("horonotace/core/horonotace_core.py")
        child.arguments = ["-I", "-B", "-u", script.path]
        let stdin = Pipe(), stdout = Pipe()
        child.standardInput = stdin
        child.standardOutput = stdout
        try child.run()
        process = child
        input = stdin.fileHandleForWriting
        output = stdout.fileHandleForReading
        struct Hello: Decodable { let ready: Bool }
        do {
            let fd = stdin.fileHandleForWriting.fileDescriptor
            // A large document must not block a write if the child stops reading.
            guard fcntl(fd, F_SETNOSIGPIPE, 1) == 0,
                  fcntl(fd, F_SETFL, O_NONBLOCK) == 0 else { throw disconnected }
            guard try read(Hello.self, until: now + timeout).ready else {
                throw PreviewError("Jádro není připravené.")
            }
        } catch {
            stop()
            throw error
        }
    }

    private let disconnected = PreviewError("Spojení s Pythonem bylo přerušeno.")

    private func wait(_ fd: Int32, for event: Int32, until deadline: TimeInterval) throws {
        var descriptor = pollfd(fd: fd, events: Int16(event), revents: 0)
        while true {
            try Task.checkCancellation()
            guard now < deadline else { throw PreviewError("Python neodpověděl včas.") }
            // Recheck cancellation even when the child produces no data.
            let result = poll(&descriptor, 1, 50)
            if result > 0 {
                guard descriptor.revents & descriptor.events != 0 else { throw disconnected }
                return
            }
            if result < 0 && errno != EINTR { throw disconnected }
        }
    }

    private func write(_ data: Data, until deadline: TimeInterval) throws {
        guard let fd = input?.fileDescriptor else { throw disconnected }
        try data.withUnsafeBytes { bytes in
            var offset = 0
            while offset < bytes.count {
                try wait(fd, for: POLLOUT, until: deadline)
                let count = Darwin.write(fd, bytes.baseAddress! + offset, bytes.count - offset)
                if count < 0 && (errno == EAGAIN || errno == EINTR) { continue }
                guard count > 0 else { throw disconnected }
                offset += count
            }
        }
    }

    private func read<T: Decodable>(_ type: T.Type, until deadline: TimeInterval) throws -> T {
        guard let output else { throw disconnected }
        var line = Data()
        while line.last != 10 {
            try wait(output.fileDescriptor, for: POLLIN, until: deadline)
            let chunk = output.availableData
            guard !chunk.isEmpty else { throw disconnected }
            line.append(chunk)
        }
        return try JSONDecoder().decode(type, from: line)
    }

    func send(_ request: Request) throws -> Response {
        try Task.checkCancellation()
        try start()
        let response: Response
        do {
            var line = try JSONEncoder().encode(request)
            line.append(10)
            let deadline = now + timeout
            try write(line, until: deadline)
            response = try read(Response.self, until: deadline)
        } catch {
            stop()
            throw error
        }
        try Task.checkCancellation()
        guard response.ok else { throw PreviewError(response.error ?? "Chyba jádra.") }
        return response
    }

    private func stop() {
        // Discard both pipes too, so no late reply can satisfy the next request.
        if let process, process.isRunning { kill(process.processIdentifier, SIGKILL) }
        process = nil
        input = nil
        output = nil
    }
}
