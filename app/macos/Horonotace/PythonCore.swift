import Foundation

struct PreviewError: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

struct Request: Equatable, Encodable {
    var op = "render"
    var text = ""
    var layer = "C"
    var lang = "cs"
    var styl = "web"
}

struct Response: Decodable {
    let ok: Bool
    let error: String?
    let svg: String?
    let ms: Double
    let validator: String?
    let errors: [String]?
    let terse: String?
}

// One outstanding line at a time. Blocking pipe I/O stays off the main actor.
actor PythonCore {
    static let resources = Bundle.main.resourceURL!
    static let root = resources.appendingPathComponent("horonotace")
    private var process: Process?
    private var input: FileHandle?
    private var output: FileHandle?

    func start() throws {
        if process?.isRunning == true { return }
        let child = Process()
        child.executableURL = Self.resources.appendingPathComponent("python/bin/python3.12")
        child.arguments = ["-I", "-B", "-u", Self.root.appendingPathComponent("core/horonotace_core.py").path]
        let stdin = Pipe(), stdout = Pipe()
        child.standardInput = stdin
        child.standardOutput = stdout
        try child.run()
        process = child
        input = stdin.fileHandleForWriting
        output = stdout.fileHandleForReading
        // A terminated helper must yield a write error, not terminate the app.
        _ = fcntl(stdin.fileHandleForWriting.fileDescriptor, F_SETNOSIGPIPE, 1)
        struct Hello: Decodable { let ready: Bool }
        do {
            guard try read(Hello.self).ready else { throw PreviewError("Jádro není připravené.") }
        } catch {
            stop()
            throw error
        }
    }

    private func read<T: Decodable>(_ type: T.Type) throws -> T {
        var line = Data()
        while line.last != 10 {
            guard let chunk = output?.availableData, !chunk.isEmpty else {
                throw PreviewError("Spojení s Pythonem bylo přerušeno.")
            }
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
            try input?.write(contentsOf: line)
            response = try read(Response.self)
        } catch {
            stop()
            throw error
        }
        try Task.checkCancellation()
        guard response.ok else { throw PreviewError(response.error ?? "Chyba jádra.") }
        return response
    }

    private func stop() {
        if process?.isRunning == true { process?.terminate() }
        process = nil
        input = nil
        output = nil
    }
}
