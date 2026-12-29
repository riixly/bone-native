# nfc

Reads and writes the small tags that one holds to the phone: stickers, cards, posters. In Blood alone, for the iPhone and Android. The kit sends nothing anywhere.

    bone add github:tuancookiez-hub/bone-native/kits/nfc@vX.Y.Z

## Permissions, and why

| | |
| --- | --- |
| iPhone | `NFCReaderUsageDescription` in your Info.plist, a sentence that says for what. The entitlement `com.apple.developer.nfc.readersession.formats` comes with the kit; in your account at Apple switch on "NFC Tag Reading" for the id of your app |
| Android | `NFC`. Nobody is asked |

## A whole sample

```blood
namespace app

pub struct State { said: str = "Nothing read yet", waits: bool = false }

pub enum Msg { Read, Write, Tag(nfc.News) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Read => nfc.read(mut cmds, "Hold the phone to the tag")
        .Write => nfc.write(mut cmds, "Hold the phone to the tag", [.Link("https://example.com")])
        .Tag(.Waits) => s.waits = true
        .Tag(.Read { notes, writable, room }) => {
            s.waits = false
            s.said = "${notes.len()} notes, room for $room bytes"
            for n in notes { if n is .Link(link) { s.said = link.clone() } }
        }
        .Tag(.Wrote) => {
            s.waits = false
            s.said = "Written"
        }
        .Tag(.Failed { what, why }) => {
            s.waits = false
            s.said = why
        }
        .Tag(_) => s.waits = false
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    nfc.on_news(mut v) { move n => .Tag(n) }
    v.col("page", bone.Style { flex: 1.0, gap: 16.0, padding: 40.0, justify: .Center }) { mut v =>
        // An iPhone says this on a page of its own, Android says nothing.
        v.text("said", if s.waits { "Hold the phone to the tag" } else { s.said }, bone.Style {})
        v.button("read", "Read a tag", .Read, bone.Style { padding: 12.0 })
        v.button("write", "Write a tag", .Write, bone.Style { padding: 12.0 })
    }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | Answer in `on_news` |
| --- | --- |
| `look` | `Ready`: `.On`, `.Off` or `.Missing` |
| `read(mut cmds, hint)` | `Waits`, then `Read` with the notes |
| `write(mut cmds, hint, notes)` | `Waits`, then `Wrote`. It replaces what is on the tag; an empty list wipes it |
| `stop` | `Closed`, which also comes when the person closes the iPhone's page |

What is on a tag was written by somebody: look at a link before your app opens it.

## What a phone lacks

- **iPhone:** its own page is shown while it waits, and closes after a minute. The simulator and iPads read no tags: `look` says `.Missing`.
- **Android:** nothing is shown while it waits, so say it on your page. It waits until a tag comes or you call `stop`. The person can switch NFC off.
- Not here: tags that open the app by themselves, bank cards, passports, protected tags, and the phone as a card. Texts in UTF-16 come as `.Own`.
