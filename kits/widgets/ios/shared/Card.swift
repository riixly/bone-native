// What the app and its widgets both know: a card, and where the cards are. Both halves are built with this file. It is fixed: everything that an app wants to
// be different is in its cards and in its widgets.json. widgets.blood writes the same fields in the same order.
import ActivityKit
import SwiftUI
import UIKit

struct Card: Codable, Hashable {
    var from = 0.0
    var title = "", line = "", number = ""
    var progress = -1.0
    var until = 0.0, since = 0.0
    var picture = "", link = ""
    var ink: UInt32 = 0, soft: UInt32 = 0, tint: UInt32 = 0, paper: UInt32 = 0

    static let fields = 13

    init(title: String = "") { self.title = title }

    /// From a part of the list that Blood has written.
    init?(_ a: ArraySlice<Any>) {
        guard a.count == Card.fields else { return nil }
        let a = Array(a)
        func text(_ i: Int) -> String { a[i] as? String ?? "" }
        func number(_ i: Int) -> Double { (a[i] as? NSNumber)?.doubleValue ?? 0 }
        func color(_ i: Int) -> UInt32 { UInt32(truncatingIfNeeded: (a[i] as? NSNumber)?.int64Value ?? 0) }
        from = number(0); title = text(1); line = text(2); self.number = text(3)
        progress = number(4); until = number(5); since = number(6)
        picture = text(7); link = text(8)
        ink = color(9); soft = color(10); tint = color(11); paper = color(12)
    }

    var url: URL? { link.isEmpty ? nil : URL(string: link) }
    /// Nothing once it is over.
    func ends(at now: Date) -> Date? { until > now.timeIntervalSince1970 ? Date(timeIntervalSince1970: until) : nil }
}

/// The folder that the app and its widgets share. It is there when both have the same app group in their signature.
enum Shelf {
    static let app: String = {
        let id = Bundle.main.bundleIdentifier ?? ""
        return Bundle.main.bundlePath.hasSuffix(".appex") ? id.split(separator: ".").dropLast().joined(separator: ".") : id
    }()
    static let folder = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: "group.\(app)")?.appendingPathComponent("widgets", isDirectory: true)

    static func read(_ id: String) -> [Card] {
        guard let at = folder?.appendingPathComponent("\(id).json"), let data = try? Data(contentsOf: at) else { return [] }
        return (try? JSONDecoder().decode([Card].self, from: data)) ?? []
    }

    static func write(_ id: String, _ cards: [Card]) throws {
        guard let folder else { throw CocoaError(.fileNoSuchFile) }
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        try JSONEncoder().encode(cards).write(to: folder.appendingPathComponent("\(id).json"), options: .atomic)
    }

    static func picture(_ name: String) -> UIImage? {
        name.isEmpty ? nil : folder.flatMap { UIImage(contentsOfFile: $0.appendingPathComponent(name).path) }
    }
}

/// A Live Activity. iOS finds the drawing in the other half by the name of this type.
struct BoneLive: ActivityAttributes {
    struct ContentState: Codable, Hashable { var card: Card }
    var key: String
}
