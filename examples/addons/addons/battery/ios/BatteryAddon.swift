import UIKit

/// The class that Bone Native asks. Its name is in addon.json, and Objective-C must see it by that name.
@objc(BatteryAddon) final class BatteryAddon: NSObject {
    private static var listens = false

    /// On the main thread. False when it does not know `what`. Otherwise it calls `answer` once, now or later, on any thread.
    @objc(ask:args:answer:) static func ask(_ what: String, args: String, answer: @escaping (Bool, String) -> Void) -> Bool {
        guard what == "get" else { return false }
        listen()
        if let now = level() { answer(true, now) } else { answer(false, "This device does not say how full its battery is.") }
        return true
    }

    private static func level() -> String? {
        let phone = UIDevice.current
        guard phone.batteryState != .unknown, phone.batteryLevel >= 0 else { return nil }
        return "[\(phone.batteryLevel),\(phone.batteryState != .unplugged)]"
    }

    private static func listen() {
        if listens { return }
        listens = true
        UIDevice.current.isBatteryMonitoringEnabled = true
        for name in [UIDevice.batteryLevelDidChangeNotification, UIDevice.batteryStateDidChangeNotification] {
            NotificationCenter.default.addObserver(forName: name, object: nil, queue: .main) { _ in
                // News for `v.on_addon("battery.changed")`.
                if let now = level() { NotificationCenter.default.post(name: Notification.Name("BoneNews"), object: "addon battery.changed \(now)") }
            }
        }
    }
}
