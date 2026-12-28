# siri

Shortcuts of your app. On the iPhone a person asks Siri for them, finds them in Spotlight and the Shortcuts app, or puts them on the Action button. On Android they
are at the app's icon and in the phone's search, and assistants may offer them. You write only a list and Blood. The kit sends nothing anywhere.

    bone add github:tuancookiez-hub/bone-native/kits/siri@vX.Y.Z

## What your app needs

A file `siri.json` beside your Info.plist, with 1 to 10 shortcuts:

```json
[
  { "id": "tea", "title": "Make tea", "phrases": ["Make tea with {app}", "Start the tea in {app}"], "symbol": "cup.and.saucer.fill" }
]
```

- `id`: your name for it, which the app hears.
- `title`: what the person reads.
- `phrases`: what one says to Siri. Apple wants the name of the app in each, once: `{app}`.
- `symbol`: the name of a picture from Apple's SF Symbols. Android shows the app's icon.

And in your Info.plist `CFBundleDevelopmentRegion` with the language of the phrases, such as `en`.

## Permissions, and why

None on either phone, and no entitlement.

## A whole sample

```blood
namespace app

pub struct State { said: str = "Say: Make tea with this app" }

pub enum Msg { Opened, Shortcut(str) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Opened => siri.listen(mut cmds)
        .Shortcut(id) => { if id == "tea" { s.said = "The tea is on" } }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    v.on_open(.Opened)
    siri.on_asked(mut v) { move id => .Shortcut(id) }
    v.col("page", bone.Style { flex: 1.0, padding: 40.0, justify: .Center }) { mut v => v.text("said", s.said, bone.Style {}) }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

`listen` belongs into the first moment of the app: a shortcut that has opened it waits until then.

## What a phone lacks

- Every shortcut opens the app. Not here: shortcuts that work without opening it, and phrases with a choice in them ("Play *rain* with ...").
- **iPhone:** Siri knows the phrases some time after the app was first there. Apple reads one list of actions from an app, so this kit does not go together with
  another add-on that has some, with an `ios/build.sh` that makes some, or with `BoneAlarm`; the build says so.
- **Android:** the shortcuts are there after the first start. A launcher shows about four. The kit tells assistants that the app can open these parts by name
  (`actions.intent.OPEN_APP_FEATURE`, from Android 14 on with the names). Whether the phone's assistant uses that is up to its maker and the language, so do not
  promise it to anybody.
