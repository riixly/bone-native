# widgets

Widgets on the home and lock screen, and Live Activities with the Dynamic Island. On Android: widgets on the home screen, and a notification that stays, in the place of the Live Activity. You write only Blood. Your app says what is on them as data, a `widgets.Card`: texts, a number, a bar, a countdown, a picture, colors, and a link into the app.

    bone add github:tuancookiez-hub/bone-native/kits/widgets@vX.Y.Z

## What your app needs

A file `widgets.json` beside your Info.plist, with 1 to 5 widgets. `id` is your name for it, `name` and `about` are what the person reads when choosing one.

```json
[
  { "id": "tea", "name": "Tea", "about": "How long the tea still needs", "sizes": ["small", "medium", "circle", "bar", "line"] }
]
```

`small`, `medium` and `large` are for the home screen, `circle`, `bar` and `line` for the lock screen of an iPhone. On Android the person makes a widget as large as wanted, and `sizes` has no effect.

For Live Activities, and for the notification on Android, in your Info.plist:

```xml
<key>NSSupportsLiveActivities</key><true/>
```

## A whole app

```blood
namespace app

pub struct State { said: str = "" }

pub enum Msg { Brew, Done, Widget(widgets.News) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Brew => {
            let ready = cmds.time() + 180_000
            let card = widgets.Card { title: "Tea", line: "Still too hot", since: cmds.time(), until: ready, link: "myapp://tea" }
            // The second card comes at its time, also while the app is closed.
            widgets.show_plan(mut cmds, "tea", [card.clone(), widgets.Card { title: "Tea", line: "Ready", from: ready }])
            widgets.live_start(mut cmds, "tea", card)
        }
        .Done => widgets.live_end(mut cmds, "tea", widgets.Card { title: "Tea", line: "Enjoy it" }, 10)
        .Widget(.Failed { what, why }) => s.said = "$what: $why"
        .Widget(_) => {}
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    widgets.on_news(mut v) { move n => .Widget(n) }
    v.col("page", bone.Style { flex: 1.0, gap: 12.0, padding: 60.0 }) { mut v =>
        v.button("brew", "Make tea", .Brew, bone.Style { padding: 10.0 })
        v.button("done", "It is ready", .Done, bone.Style { padding: 10.0 })
        v.text("said", s.said, bone.Style {})
    }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

## Functions

| | |
|---|---|
| `show(mut cmds, id, card)` | this is on all widgets of that id, until something else is shown |
| `show_plan(mut cmds, id, cards)` | up to 40 cards, each from its time `from` on |
| `placed(mut cmds)` | how many of each the person has; `News.Placed` tells |
| `live_start`, `live_change`, `live_end` | a Live Activity, by a name of your own |
| `on_news(mut v) { move n => .. }` | everything that comes back, in `draw` |

Times are milliseconds, as `cmds.time()` has them. For a `link` your app has its scheme in `CFBundleURLTypes`, and hears it as every link: see "Links" in
`docs/guide/phone.md`. A `picture` is `"asset:cup.png"` or the path of a file.

## Permissions, and why

- **iPhone:** none that the person is asked for. The app and its widgets share a folder, for which the app has the entitlement `com.apple.security.application-groups` with `group.` and the id of your app.
- **Android:** `POST_NOTIFICATIONS` and `POST_PROMOTED_NOTIFICATIONS`, only with `NSSupportsLiveActivities`. The first `live_start` asks the person.

For the App Store the widgets are a program of their own, with the id of your app and `.widgets` behind it. In your account at Apple you make this second id and the app group, give both ids the group, and make a profile for each. In the simulator nothing of that is needed.

## What one phone lacks

- Nothing of your app runs while a widget is drawn, so a widget has no buttons. A tap opens the app, with the link of the card.
- **iPhone:** iOS decides when a new card is drawn, mostly at once while the app is open, and it counts how often. A Live Activity begins only while the app is open, and iOS ends it after eight hours. It is not changed by a server here.
- **Android:** the bar stands still between two cards; only the countdown moves. A card of a plan may come some minutes late when the phone sleeps. Widgets on the lock screen are there on few phones. From Android 16 on the notification asks to be a Live Update; whether it becomes one, Android and the person decide.
