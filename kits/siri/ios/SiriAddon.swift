// The app's shortcuts. Apple reads them out of the built program, so they must stand here one by one, and only Swift can write them. tools/addon_more.py makes
// one for each entry of the app's siri.json. Each does the same: it opens the app and tells it which one it was.
import AppIntents
import Foundation

@objc(SiriAddon) final class SiriAddon: NSObject {
    /// iOS may run a shortcut before the app can listen. Those wait here. Only touched on the main thread.
    private static var waiting: [String] = []
    private static var listens = false

    @objc(ask:args:answer:) static func ask(_ what: String, args: String, answer: @escaping (Bool, String) -> Void) -> Bool {
        if what != "listen" { return false }
        DispatchQueue.main.async {
            listens = true
            answer(true, "[]")
            waiting.forEach(tell)
            waiting = []
        }
        return true
    }

    @MainActor static func asked(_ id: String) { if listens { tell(id) } else { waiting.append(id) } }

    private static func tell(_ id: String) { NotificationCenter.default.post(name: Notification.Name("BoneNews"), object: "addon siri.asked [\"\(id)\"]") }
}

// each of siri.json
struct Shortcut__N__: AppIntent {
    static let title: LocalizedStringResource = "__title__"
    static let openAppWhenRun = true

    @MainActor func perform() async throws -> some IntentResult {
        SiriAddon.asked("__id__")
        return .result()
    }
}

// end of each
struct AppPhrases: AppShortcutsProvider {
    static var appShortcuts: [AppShortcut] {
        // each of siri.json
        AppShortcut(intent: Shortcut__N__(), phrases: ["__phrases__"], shortTitle: "__title__", systemImageName: "__symbol__")
        // end of each
    }
}
