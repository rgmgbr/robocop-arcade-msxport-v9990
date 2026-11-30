// tools/trth_split.swift: cut a scanned PDF into chunks of N pages (default 10), so that the Read tool can open
// each chunk whole (the MSX turbo R Technical Hand Book's scan is 124 MB, over Read's limit).
// Usage: swift tools/trth_split.swift <book.pdf> <out folder> [pages a chunk]
// Writes <out folder>/trth_pNNN-MMM.pdf with the PDF's own page numbers (1-based). macOS PDFKit only.
import Foundation
import PDFKit

let args = CommandLine.arguments
guard args.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("usage: swift trth_split.swift <book.pdf> <out folder> [pages a chunk]\n".data(using: .utf8)!)
    exit(2)
}
let chunk = args.count > 3 ? max(1, Int(args[3]) ?? 10) : 10
let out = URL(fileURLWithPath: args[2])
try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)
var first = 0
while first < doc.pageCount {
    let last = min(first + chunk, doc.pageCount)
    let part = PDFDocument()
    for i in first..<last {
        if let page = doc.page(at: i)?.copy() as? PDFPage { part.insert(page, at: part.pageCount) }
    }
    let name = String(format: "trth_p%03d-%03d.pdf", first + 1, last)
    if !part.write(to: out.appendingPathComponent(name)) { exit(1) }
    first = last
}
print("\(doc.pageCount) pages in chunks of \(chunk) under \(out.path)")
