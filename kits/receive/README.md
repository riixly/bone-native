# receive

Your app in the share sheet of the iPhone, for texts, links, pictures and files. They reach `v.on_shared`, the same as on Android, also when your app was closed.

    bone add github:tuancookiez-hub/bone-native/kits/receive@vX.Y.Z

**On Android this kit adds nothing,** because the core does it there. Without the kit an iPhone app gets only pictures and files, and only from apps that offer "open in".

## What your app needs

In your Info.plist, what it takes. Both phones read the same key:

```xml
<key>BoneReceive</key><array><string>text</string><string>link</string><string>image</string><string>file</string></array>
```

And `v.on_shared` in `draw`, on every page that may be open: what comes while nobody listens is gone, as on Android. There is nothing else to call.

## A whole app

```blood
namespace app

pub struct State { said: str = "Share something with this app" }

pub enum Msg { Got(bone.Shared) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Got(it) => {
            s.said = if it.link.len() > 0 { it.link.clone() } else { it.text.clone() }
            for f in it.files { s.said.push("\n${f.name}, ${f.bytes} bytes") }
        }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    v.on_shared { move it => .Got(move it) }
    v.col("page", bone.Style { flex: 1.0, padding: 60.0 }) { mut v => v.text("said", s.said, bone.Style {}) }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

In your tests: `t.shared(bone.Shared { text: "Hi" })`.

## What the person sees

Somebody shares in another app and chooses yours. A plain sheet asks "Save this for APP?", with Save and Cancel. After Save it says "Saved. Open APP to see it." and closes by itself.
When your app opens next, it gets everything that was saved, the oldest first and each once. An app that is open beside the other one on an iPad gets it at once.

**The sheet cannot open your app.** Apple lets only widgets and iMessage extensions open their app (`NSExtensionContext.open`), and says that there is no supported way for a share
extension. Some apps reach for the hidden application object instead. This kit does not: Apple can refuse such an app, or end the trick with any version of iOS.

The words are English. Put your own into your Info.plist; `{app}` is the name of your app, and what you leave out stays:

```xml
<key>ReceiveWords</key><dict>
  <key>ask</key><string>Für {app} sichern?</string>
  <key>save</key><string>Sichern</string>
</dict>
```

There are `ask`, `part`, `save`, `cancel`, `close`, `busy`, `saved`, `cannot`, `large`, `waiting` and `failed`; `ios/extension/Info.plist` has them all. They are the same in every language of
the phone.

## How much, and what is safe

- At once up to 20 things with 200 MB together, and a million bytes of text. What is larger is refused in the sheet, before anything is kept.
- Whole or not at all: a parcel is written in a folder of its own and gets to your app by one rename. When a single thing in it does not come, nothing is kept.
- Up to 50 parcels wait for your app. Then the sheet asks the person to open it first. Nothing that waits is thrown away.
- What other apps send may be anything. Their file names are only shown and never used as a place on the disk; folders and links to other files are refused; sizes are measured again in your
  app. Only `http` and `https` count as links, others are text. **Still, look at a file before you trust what is in it.**
- What was left half done is deleted after an hour, the next time somebody shares or your app opens.
- `it.files` are copies in your app's own folder. Delete what you do not need, with `cmds.file_delete`.

## Permissions, and why

None that the person is asked for. The extension and your app share a folder, for which both have the entitlement `com.apple.security.application-groups` with `group.` and the id of your app.
The kit sends nothing anywhere.

## Your part at Apple, for a real iPhone and the App Store

The extension is a program of its own. In the simulator nothing of this is needed. In your account at developer.apple.com, under Identifiers:

1. An app group: `group.` and the id of your app, such as `group.com.example.notes`. The kit [widgets](../widgets) uses the same one, so with both kits you make it once.
2. A second App ID: the id of your app and `.receive`, such as `com.example.notes.receive`.
3. App Groups switched on for both ids, with this group chosen.
4. A profile for each of the two ids. `tools/testflight.sh` lets Xcode make them.

App Review needs nothing extra for a share extension, but tries it: have `v.on_shared` do something that one can see.

## What is not Blood here

One function of C in `ios/extension/start.c`, five lines with its comment. The sheet and all its work are Blood, which sends the messages of Objective-C itself. But iOS looks for the class of the sheet as soon as the
extension begins, and the App Store takes only extensions that begin in Apple's `NSExtensionMain`. So the class must be there while the program is still being loaded. In C that is one word,
`constructor`, and Blood has nothing for it.

There is no Swift in it. The extension does not contain the framework either: it is about 190 KB, and copies files without reading them into memory, so it stays far from the limit that iOS sets for extensions.

## What is missing

- The sheet shows no preview, and has no field for a note.
- A web page comes as its link, often with its title as `it.text`; its content does not come.
- For pictures and files your app can stand in the share sheet twice: once with this sheet, and once as "open in", which the core makes from the same key and which opens your app at once.
