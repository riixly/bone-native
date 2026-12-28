# speech

Reads texts aloud and tells the word it is at, and understands what the person says, with parts of it while they speak. In Blood alone.
Nothing leaves the phone: a voice that needs the internet is never used, and where the phone cannot understand a language by itself the kit says so. Only when the app
sets `Listen.may_send` may the phone ask Apple or Google, who then hear what is said. Say that in your privacy policy.

    bone add github:tuancookiez-hub/bone-native/kits/speech@vX.Y.Z

## Permissions

| What the app does | iPhone | Android |
| --- | --- | --- |
| reading aloud | none | none |
| `listen` | `NSSpeechRecognitionUsageDescription` and `NSMicrophoneUsageDescription` | with the first of them the app gets `RECORD_AUDIO` |

Each key is a sentence that says what the app does with it; the iPhone shows both, one after the other. The person is asked at the first `listen`, or when you call `ask`.

## A whole sample

```blood
namespace app

const STORY: str = "The rain began at noon. Ada put the kettle on."

pub struct State { from: u64 = 0, to: u64 = 0, line: str = "" }

pub enum Msg {
    Read
    Listen
    Said(speech.Said)
    Heard(speech.Heard)
}

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Read => speech.say(mut cmds, STORY, speech.How { language: "en", speed: 0.9 })
        .Listen => speech.listen(mut cmds, speech.Listen { language: "en-US" })
        .Said(n) => {
            match n {
                .Word { from, to, .. } => {
                    s.from = from
                    s.to = to
                }
                .Failed { why, .. } => { s.line = why.clone() }
                _ => {
                    s.from = 0
                    s.to = 0
                }
            }
        }
        .Heard(h) => {
            match h {
                .Begins => { s.line = "I am listening" }
                .Part { text } => { s.line = text.clone() }
                .Whole { text } => { s.line = "You said: $text" }
                .Failed { why, .. } => { s.line = why.clone() }
            }
        }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    speech.on_said(mut v) { move n => .Said(move n) }
    speech.on_heard(mut v) { move h => .Heard(move h) }
    v.col("page", bone.Style { flex: 1.0, gap: 16.0, padding: 32.0, justify: .Center }) { mut v =>
        v.text("story", STORY, bone.Style {})
        v.text("word", STORY[s.from..s.to], bone.Style { font_size: 28.0 })
        v.button("read", "Read it to me", .Read, bone.Style { padding: 14.0 })
        v.button("listen", "Listen", .Listen, bone.Style { padding: 14.0 })
        v.text("line", s.line, bone.Style {})
    }
}

pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | Heard by |
| --- | --- |
| `say(mut cmds, text, how)`, `hush`, `rest`, `go_on` | `on_said`: `.Began`, `.Word { name, from, to }`, `.Ended`, `.Stopped`, `.Failed` |
| `voices(mut cmds, "en")` | `on_voices`: `Voices { list, why }` |
| `listen(mut cmds, how)`, `enough`, `never_mind` | `on_heard`: `.Begins`, `.Part`, `.Whole`, `.Failed { what, why }` |
| `look`, `ask` | `on_may`: `bone.AddonMay`, about listening |

`say` takes the place of what is being read, unless `How.after` is set. Music of other apps gets softer while it reads or listens, and is loud again afterwards. It listens
until the person is quiet, and stops when the app goes out of sight. In a test: `t.addon_says("speech.heard", speech.heard_text(.Whole { text: "yes" }))`.

## What a phone lacks

- **Android** understands speech on the phone itself only from Android 12 on, and only where the phone has a part for it. Before that `listen` fails with `.Missing` unless
  `may_send` is set. It has no rest: `rest` stops, and `go_on` begins again at the last word. Whether `.Word` comes depends on the app that reads; Google's tells it. Some phones make a sound when they begin to
  listen.
- **iPhone:** the better voices (`Voice.fine`) are there only when the person has loaded them in the settings.
- Speeds are about the same on both, not exactly. A phone without a voice for the language says `.Failed`.
- Not in here: understanding a recorded file, writing speech into a file, and marks for stress or pauses.
