// tools/pdf_text.swift: a PDF's text, page by page, for grep: the page's own text layer when it has one, else the
// macOS Vision OCR of the page rendered by PDFKit (as build/archive/rh1's ocrpdf.swift did for the datasheet's scan).
// Usage: swift tools/pdf_text.swift <file.pdf> [render width, default 2400] > out.txt
// Each page starts with "=== page N (text)" or "=== page N (ocr)". macOS only (PDFKit, Vision, AppKit).
import Foundation
import Vision
import PDFKit
import AppKit

let args = CommandLine.arguments
guard args.count >= 2, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("usage: swift pdf_text.swift <file.pdf> [width]\n".data(using: .utf8)!)
    exit(2)
}
let width = CGFloat(Double(args.count > 2 ? args[2] : "2400") ?? 2400)
for i in 0..<doc.pageCount {
    guard let page = doc.page(at: i) else { continue }
    let own = (page.string ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
    if own.count >= 40 {
        print("=== page \(i + 1) (text)")
        print(own)
        continue
    }
    let box = page.bounds(for: .mediaBox)
    let scale = width / box.width
    let img = page.thumbnail(of: CGSize(width: box.width * scale, height: box.height * scale), for: .mediaBox)
    print("=== page \(i + 1) (ocr)")
    guard let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US"]
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    let obs = (req.results ?? []).sorted { a, b in
        if abs(a.boundingBox.midY - b.boundingBox.midY) > 0.006 { return a.boundingBox.midY > b.boundingBox.midY }
        return a.boundingBox.minX < b.boundingBox.minX
    }
    for o in obs { if let t = o.topCandidates(1).first { print(t.string) } }
}
