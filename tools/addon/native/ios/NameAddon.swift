import Foundation

/// The class that Bone Native asks. Its name is in addon.json, and Objective-C must see it by that name.
@objc(NameAddon) final class NameAddon: NSObject {
    /// On the main thread. `what` is what stands after the point: "hello" for "NAME.hello". False when it does not know it. Otherwise it calls `answer`
    /// once, now or later, on any thread.
    /// News: NotificationCenter.default.post(name: Notification.Name("BoneNews"), object: "addon NAME.changed [1]")
    @objc(ask:args:answer:) static func ask(_ what: String, args: String, answer: @escaping (Bool, String) -> Void) -> Bool {
        guard what == "hello" else { return false }
        guard let who = try? JSONDecoder().decode([String].self, from: Data(args.utf8)), who.count == 1,
              let said = try? JSONEncoder().encode(["Hello " + who[0]]) else {
            answer(false, "NAME.hello wants one name.")
            return true
        }
        answer(true, String(decoding: said, as: UTF8.self))
        return true
    }
}
