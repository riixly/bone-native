# health

Steps, sleep, pulse, weight and training: reads and writes them where the phone keeps them for all apps, in Apple Health and in Android's Health Connect.
In Blood alone. The data stay on the phone: the kit sends nothing anywhere.

    bone add github:tuancookiez-hub/bone-native/kits/health@vX.Y.Z

## Permissions, and why

The person is asked for each kind by itself, and for reading and writing apart.

**iPhone:** `NSHealthShareUsageDescription` in your Info.plist, and `NSHealthUpdateUsageDescription` if the app writes: two sentences that say for what. The
entitlement `com.apple.developer.healthkit` comes with the kit; in your account at Apple switch on HealthKit for the id of your app.

**Android 14 and later:** a permission for each kind and way. So that your app has only those that it uses, name them in your Info.plist with `<true/>`:

| | reads | writes |
| --- | --- | --- |
| `.Steps` | `HealthReadSteps` | `HealthWriteSteps` |
| `.Sleep` | `HealthReadSleep` | `HealthWriteSleep` |
| `.Pulse` | `HealthReadPulse` | `HealthWritePulse` |
| `.Weight` | `HealthReadWeight` | `HealthWriteWeight` |
| `.Training` | `HealthReadTraining` | `HealthWriteTraining` |

**What the stores want:** a page in your app that says what it does with the data, and a privacy policy. On Android the person opens that page from Health
Connect: show it at `News.Explain`. Google Play also has a declaration for health data in its console, for each kind. Neither store allows health data for advertising.

## A whole sample

It shows the steps of the last seven days. In its Info.plist are `NSHealthShareUsageDescription` and `HealthReadSteps`.

```blood
namespace app

pub struct State { days: Vec<str> = [], why: bool = false, trouble: str = "" }

pub enum Msg { Opened, Ask, Health(health.News) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Opened => health.look(mut cmds)
        .Ask => health.ask(mut cmds, [.Steps], [])
        .Health(.Ready(there)) => { if !there { s.trouble = "This phone keeps no health data." } }
        .Health(.Asked) => {
            // From midnight on, six days ago.
            let day: i64 = 86_400_000
            let now = cmds.clock()
            let midnight = cmds.time() - (now.hour * 3600 + now.minute * 60 + now.second) * 1000
            health.read(mut cmds, .Steps, midnight - 6 * day, cmds.time())
        }
        .Health(.Read { kind, samples }) => {
            s.days = []
            for x in samples { s.days.push("${x.value.to_i64()} steps") }
        }
        .Health(.Explain) => s.why = true
        .Health(.Failed { what, why }) => s.trouble = why
        .Health(.Wrote(_)) => {}
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    v.on_open(.Opened)
    health.on_news(mut v) { move n => .Health(n) }
    v.col("page", bone.Style { flex: 1.0, gap: 12.0, padding: 40.0, justify: .Center }) { mut v =>
        if s.why { v.text("why", "This app shows your steps of the last days. It keeps them nowhere and sends them to nobody.", bone.Style {}) }
        v.button("ask", "Show my steps", .Ask, bone.Style { padding: 12.0 })
        for n in 0..s.days.len() { v.text("day$n", s.days[n], bone.Style {}) }
        v.text("trouble", s.trouble, bone.Style {})
    }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | Answer in `on_news` |
| --- | --- |
| `look` | `Ready`. Call it when the app opens: on Android also `Explain` waits for it |
| `ask(mut cmds, reads, writes)` | `Asked`, whatever the person has said |
| `read(mut cmds, kind, from, to, most)` | `Read`, the oldest first. Steps are a sum for each 24 hours from `from` on |
| `write(mut cmds, sample)` | `Wrote` |

## What a phone lacks

- **iPhone:** iOS does not tell an app that the person said no to reading: it just finds nothing. So never write "you have no steps", but "no steps found".
  While the phone is locked nothing can be read.
- **Android 9 to 13:** Health Connect is an app of Google's there, which only Google's library speaks with. `look` says `Ready(false)`.
- **Android 14 and later:** without a further permission, which is not in here, an app reads what is up to 30 days older than its first permission. Several pulses in one record come as several
  samples, so there can be more than `most`. The seconds of a day with a change of the clock do not fit: a day is 24 hours there.
- Not here: other kinds of data, changing and deleting, and hearing of new data while the app is closed.
