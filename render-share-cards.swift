import Foundation
import CoreGraphics
import CoreText
import ImageIO
import UniformTypeIdentifiers

struct Card: Decodable {
    let slug: String
    let title: String
    let asset: String
}

let input = FileHandle.standardInput.readDataToEndOfFile()
let cards = try JSONDecoder().decode([Card].self, from: input)
let folder = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
let assets = folder.appendingPathComponent("assets")
let out = assets.appendingPathComponent("share")
try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)

func installedFont(_ postScriptName: String) -> CTFont {
    let font = CTFontCreateWithName(postScriptName as CFString, 1, nil)
    precondition(CTFontCopyPostScriptName(font) as String == postScriptName, "Install " + postScriptName)
    return font
}

let bold = installedFont("SUIT-Bold")
let heavy = installedFont("SUIT-Heavy")
let regular = installedFont("SUIT-Medium")
let width = 1200, height = 630
let rgb = CGColorSpace(name: CGColorSpace.sRGB)!

func color(_ hex: UInt32) -> CGColor {
    CGColor(srgbRed: CGFloat((hex >> 16) & 255) / 255, green: CGFloat((hex >> 8) & 255) / 255,
            blue: CGFloat(hex & 255) / 255, alpha: 1)
}

func line(_ text: String, font: CTFont, size: CGFloat, ink: CGColor) -> CTLine {
    let attrs: [NSAttributedString.Key: Any] = [
        .init(kCTFontAttributeName as String): CTFontCreateCopyWithAttributes(font, size, nil, nil),
        .init(kCTForegroundColorAttributeName as String): ink
    ]
    return CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: attrs))
}

func inkBounds(_ line: CTLine) -> CGRect {
    CTLineGetBoundsWithOptions(line, .useGlyphPathBounds)
}

func titleLines(_ title: String, size: CGFloat, maxWidth: CGFloat) -> [String] {
    if title.contains("\n") { return title.components(separatedBy: "\n") }
    var rows: [String] = []
    var row = ""
    for word in title.split(separator: " ") {
        let candidate = row.isEmpty ? String(word) : row + " " + word
        if !row.isEmpty && inkBounds(line(candidate, font: heavy, size: size, ink: color(0x262722))).width > maxWidth {
            rows.append(row)
            row = String(word)
        } else {
            row = candidate
        }
    }
    if !row.isEmpty { rows.append(row) }
    return rows
}

func renderCalendarPreview(asset: String, to destination: URL) {
    let pdfURL = assets.appendingPathComponent(asset + ".pdf")
    guard let document = CGPDFDocument(pdfURL as CFURL), let page = document.page(at: 1) else {
        fatalError("Could not open the first PDF page: " + pdfURL.path)
    }
    let box = page.getBoxRect(.mediaBox)
    precondition(page.rotationAngle == 0 && !box.isEmpty, "Expected an upright calendar PDF: " + asset)
    let portrait = box.width < box.height
    let previewWidth = portrait ? 1018 : 1440
    let previewHeight = portrait ? 1440 : 1018
    let canvas = CGContext(data: nil, width: previewWidth, height: previewHeight, bitsPerComponent: 8, bytesPerRow: 0,
                           space: rgb, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    canvas.setFillColor(color(0xFFFFFF))
    canvas.fill(CGRect(x: 0, y: 0, width: previewWidth, height: previewHeight))

    let scale = min(CGFloat(previewWidth) / box.width, CGFloat(previewHeight) / box.height)
    canvas.translateBy(x: (CGFloat(previewWidth) - scale * box.width) / 2,
                       y: (CGFloat(previewHeight) - scale * box.height) / 2)
    canvas.scaleBy(x: scale, y: scale)
    canvas.translateBy(x: -box.minX, y: -box.minY)
    canvas.drawPDFPage(page)

    let png = CGImageDestinationCreateWithURL(destination as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(png, canvas.makeImage()!, nil)
    precondition(CGImageDestinationFinalize(png), "Could not write " + destination.path)
}

for card in cards {
    let calendarSeries = card.slug.hasPrefix("planners-2027-") &&
        (card.slug.hasSuffix("-ko") || card.slug.hasSuffix("-en"))
    let imageURL = assets.appendingPathComponent(card.asset + ".png")
    if calendarSeries {
        renderCalendarPreview(asset: card.asset, to: imageURL)
    }
    let source = CGImageSourceCreateWithURL(imageURL as CFURL, nil)!
    let image = CGImageSourceCreateImageAtIndex(source, 0, nil)!
    let canvas = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                           space: rgb, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    canvas.interpolationQuality = .high
    canvas.setFillColor(color(0xF4EDE1))
    canvas.fill(CGRect(x: 0, y: 0, width: width, height: height))

    let panel = CGRect(x: 526, y: 55, width: 620, height: 520)
    canvas.setFillColor(color(0xE9DFCE))
    canvas.addPath(CGPath(roundedRect: panel, cornerWidth: 23, cornerHeight: 23, transform: nil))
    canvas.fillPath()
    let aspect = CGFloat(image.width) / CGFloat(image.height)
    let sheetWidth = min(566, 464 * aspect)
    let sheetHeight = sheetWidth / aspect
    let sheet = CGRect(x: panel.midX - sheetWidth / 2, y: panel.midY - sheetHeight / 2,
                       width: sheetWidth, height: sheetHeight)
    canvas.saveGState()
    canvas.setShadow(offset: CGSize(width: 0, height: -8), blur: 17, color: CGColor(gray: 0, alpha: 0.25))
    canvas.setFillColor(color(0xFFFFFF))
    canvas.fill(sheet)
    canvas.restoreGState()
    canvas.draw(image, in: sheet)

    func draw(_ value: CTLine, left: CGFloat, centerY: CGFloat) {
        let ink = inkBounds(value)
        canvas.textPosition = CGPoint(x: left - ink.minX, y: centerY - ink.midY)
        CTLineDraw(value, canvas)
    }

    // Naver crops wide link images around the center in narrow cards.
    let left: CGFloat = calendarSeries ? 135 : 62
    let badge = line("무료 PDF 다운로드", font: bold, size: 23, ink: color(0xA25442))
    let badgeBox = CGRect(x: left, y: 452, width: ceil(inkBounds(badge).width) + 32, height: 41)
    canvas.setFillColor(color(0xF1DDD2))
    canvas.addPath(CGPath(roundedRect: badgeBox, cornerWidth: 19, cornerHeight: 19, transform: nil))
    canvas.fillPath()
    draw(badge, left: left + 16, centerY: badgeBox.midY)

    let maxWidth: CGFloat = calendarSeries ? 372 : 425
    var size: CGFloat = 60
    var rows = titleLines(card.title, size: size, maxWidth: maxWidth)
    // Shorter type keeps long Korean words together.
    while rows.count > 2 || rows.contains(where: { inkBounds(line($0, font: heavy, size: size, ink: color(0x262722))).width > maxWidth }) {
        size -= 2
        precondition(size >= 35, "Title does not fit: " + card.title)
        rows = titleLines(card.title, size: size, maxWidth: maxWidth)
    }
    for (index, row) in rows.enumerated() {
        draw(line(row, font: heavy, size: size, ink: color(0x262722)), left: left,
             centerY: (rows.count == 1 ? 349 : 381) - CGFloat(index) * (size + 11))
    }
    let footer = card.slug == "home" ? "무료 플래너와 기록표" : "젬마타타의 서식 서랍"
    draw(line(footer, font: regular, size: 24, ink: color(0x6D5749)), left: left, centerY: 156)

    let path = out.appendingPathComponent(card.slug + ".jpg")
    let jpeg = CGImageDestinationCreateWithURL(path as CFURL, UTType.jpeg.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(jpeg, canvas.makeImage()!, [kCGImageDestinationLossyCompressionQuality: 0.91] as CFDictionary)
    precondition(CGImageDestinationFinalize(jpeg))
}
print("Rendered \(cards.count) 1200 × 630 share cards.")
