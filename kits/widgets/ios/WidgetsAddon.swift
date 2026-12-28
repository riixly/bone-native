// The app's side: takes cards from Blood, puts them where the widgets find them, and begins, changes and ends Live Activities. WidgetKit and ActivityKit are
// there for Swift only.
import ActivityKit
import UIKit
import WidgetKit

@objc(WidgetsAddon) final class WidgetsAddon: NSObject {
    /// Files and pictures, one after the other.
    private static let work = DispatchQueue(label: "bone.widgets", qos: .userInitiated)

    @objc(ask:args:answer:) static func ask(_ what: String, args: String, answer: @escaping (Bool, String) -> Void) -> Bool {
        let a = (try? JSONSerialization.jsonObject(with: Data(args.utf8))) as? [Any] ?? []
        switch what {
        case "show":
            guard let id = a.first as? String, a.count > 1, let count = a[1] as? Int, (1...40).contains(count), a.count == 2 + count * Card.fields else {
                answer(false, "A plan has 1 to 40 cards."); return true
            }
            work.async {
                let cards = (0..<count).compactMap { Card(a[(2 + $0 * Card.fields)..<(2 + ($0 + 1) * Card.fields)]) }.map(carry)
                do { try Shelf.write(id, cards) } catch {
                    answer(false, Shelf.folder == nil ? "The app and its widgets share no folder: the entitlement for the app group group.\(Shelf.app) is missing in the signature." : "The card could not be written: \(error.localizedDescription)")
                    return
                }
                WidgetCenter.shared.reloadTimelines(ofKind: id)
                answer(true, list([id]))
            }
        case "placed":
            WidgetCenter.shared.getCurrentConfigurations { found in
                guard case let .success(all) = found else { answer(false, "iOS did not say which widgets there are."); return }
                let kinds = Dictionary(grouping: all, by: \.kind).sorted { $0.key < $1.key }
                answer(true, list([kinds.count] + kinds.flatMap { [$0.key, $0.value.count] as [Any] }))
            }
        case "live_start", "live_change", "live_end":
            guard let key = a.first as? String, a.count == 2 + Card.fields, let card = Card(a[1...Card.fields]) else { answer(false, "This is no card."); return true }
            let stays = (a.last as? NSNumber)?.doubleValue ?? 0
            work.async {
                let ready = carry(card)
                DispatchQueue.main.async { MainActor.assumeIsolated { Living.want(what, key, ready, stays, answer) } }
            }
        default: return false
        }
        return true
    }

    static func list(_ a: [Any]) -> String { (try? JSONSerialization.data(withJSONObject: a)).flatMap { String(data: $0, encoding: .utf8) } ?? "[]" }

    /// Puts the picture of a card into the shared folder, small: a widget may use only little memory. The card then has its name there.
    private static func carry(_ card: Card) -> Card {
        guard !card.picture.isEmpty else { return card }
        var card = card
        let from = card.picture.hasPrefix("asset:") ? Bundle.main.bundleURL.appendingPathComponent(String(card.picture.dropFirst(6))) : URL(fileURLWithPath: card.picture)
        card.picture = ""
        guard let folder = Shelf.folder, let whole = UIImage(contentsOfFile: from.path), whole.size.width > 0, whole.size.height > 0 else { return card }
        let k = min(1, 400 / max(whole.size.width * whole.scale, whole.size.height * whole.scale))
        let size = CGSize(width: max(1, (whole.size.width * whole.scale * k).rounded()), height: max(1, (whole.size.height * whole.scale * k).rounded()))
        let format = UIGraphicsImageRendererFormat()
        format.scale = 1
        format.opaque = false
        let small = UIGraphicsImageRenderer(size: size, format: format).pngData { _ in whole.draw(in: CGRect(origin: .zero, size: size)) }
        // Named by what is in it, so the same picture is there once, and a changed one is another.
        var sum: UInt64 = 0xcbf2_9ce4_8422_2325
        for byte in small { sum = (sum ^ UInt64(byte)) &* 0x100_0000_01b3 }
        let name = "p\(String(sum, radix: 16)).png", to = folder.appendingPathComponent(name)
        if !FileManager.default.fileExists(atPath: to.path) {
            try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
            guard (try? small.write(to: to, options: .atomic)) != nil else { return card }
        }
        card.picture = name
        return card
    }
}

@MainActor private enum Living {
    /// Each waits for the one before it, so that the newest card is the last one.
    private static var last: Task<Void, Never>?
    private static var watched: Set<String> = []

    static func want(_ what: String, _ key: String, _ card: Card, _ stays: Double, _ answer: @escaping (Bool, String) -> Void) {
        let before = last
        let stay = UIApplication.shared.beginBackgroundTask()
        last = Task {
            await before?.value
            await go(what, key, card, stays, answer)
            UIApplication.shared.endBackgroundTask(stay)
        }
    }

    private static func go(_ what: String, _ key: String, _ card: Card, _ stays: Double, _ answer: (Bool, String) -> Void) async {
        let mine = Activity<BoneLive>.activities.filter { $0.attributes.key == key && ($0.activityState == .active || $0.activityState == .stale) }
        let state = ActivityContent(state: BoneLive.ContentState(card: card), staleDate: card.ends(at: .now))
        if what == "live_end" {
            for one in mine {
                watched.remove(one.id)
                await one.end(state, dismissalPolicy: stays > 0 ? .after(.now + stays) : .immediate)
            }
            answer(true, WidgetsAddon.list([key]))
            return
        }
        if let one = mine.first {
            await one.update(state)
            watch(one)
            answer(true, WidgetsAddon.list([key]))
            return
        }
        if what == "live_change" { answer(false, "There is no Live Activity \"\(key)\"."); return }
        if Bundle.main.object(forInfoDictionaryKey: "NSSupportsLiveActivities") as? Bool != true { answer(false, "NSSupportsLiveActivities is missing in your Info.plist."); return }
        if !ActivityAuthorizationInfo().areActivitiesEnabled { answer(false, "The person has switched off the Live Activities of this app."); return }
        do {
            watch(try Activity.request(attributes: BoneLive(key: key), content: state, pushType: nil))
            answer(true, WidgetsAddon.list([key]))
        } catch { answer(false, "iOS does not show it: \(error.localizedDescription)") }
    }

    /// Tells when the person has wiped it away, or iOS has ended it after some hours.
    private static func watch(_ one: Activity<BoneLive>) {
        if !watched.insert(one.id).inserted { return }
        Task {
            for await state in one.activityStateUpdates where state == .ended || state == .dismissed {
                if watched.remove(one.id) != nil {
                    NotificationCenter.default.post(name: Notification.Name("BoneNews"), object: "addon widgets.live_gone \(WidgetsAddon.list([one.attributes.key]))")
                }
                break
            }
        }
    }
}
