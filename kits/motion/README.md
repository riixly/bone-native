# motion

How the phone moves, turns and lies, where north is, steps, the pressure of the air, and on Android how light it is. In Blood alone. Everything stays on the phone: the kit
sends nothing anywhere.

    bone add github:tuancookiez-hub/bone-native/kits/motion@vX.Y.Z

Sensors cost battery, so nothing is measured while the app is out of sight. When it is back, what you watch goes on by itself. Steps that were made meanwhile are counted.

## Permissions

| What the app does | iPhone | Android |
| --- | --- | --- |
| `.Acceleration`, `.Turning`, `.Gravity`, `.Compass` | none | none |
| `.Pressure` | `NSMotionUsageDescription` | none |
| `.Light` | has none | none |
| `.Steps`, `steps` | `NSMotionUsageDescription` | the same key: with it the app gets `ACTIVITY_RECOGNITION` |

The key is a sentence that says what the app does with it; the iPhone shows it. The person is asked when you first count steps, or when you call `ask`.

## A whole sample

```blood
namespace app

pub struct State { north: f64 = 0.0, line: str = "" }

pub enum Msg {
    Begin
    End
    Today
    Moved(motion.Moved)
    Steps(motion.DaySteps)
}

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Begin => motion.watch(mut cmds, .Compass, 20.0)
        .End => motion.stop(mut cmds, .Compass)
        .Today => {
            let c = cmds.clock()
            motion.steps(mut cmds, bone.Day { year: c.year, month: c.month, day: c.day })
        }
        .Moved(m) => {
            match m {
                .Compass { degrees } => { s.north = degrees }
                .Cannot { why, .. } => { s.line = why.clone() }
                _ => {}
            }
        }
        .Steps(d) => { s.line = if d.why.len() > 0 { d.why.clone() } else { "${d.count} steps today" } }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    motion.on_moved(mut v) { move m => .Moved(move m) }
    motion.on_steps(mut v) { move d => .Steps(move d) }
    v.col("page", bone.Style { flex: 1.0, gap: 16.0, padding: 32.0, justify: .Center, align: .Center }) { mut v =>
        // It turns against the phone, so it goes on pointing north.
        v.text("needle", "N", bone.Style { font_size: 60.0, rotate: (0.0 - s.north).to_f32() })
        v.button("begin", "Compass", .Begin, bone.Style { padding: 14.0 })
        v.button("end", "Stop", .End, bone.Style { padding: 14.0 })
        v.button("today", "Steps today", .Today, bone.Style { padding: 14.0 })
        v.text("line", s.line, bone.Style {})
    }
}

pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | Heard by |
| --- | --- |
| `watch(mut cmds, sense, rate)`, `stop`, `stop_all` | `on_moved`: `Moved`, or `.Cannot { what, why }` when the phone has no such sensor |
| `steps(mut cmds, day)` | `on_steps`: `DaySteps { day, count, metres, whole, why }` |
| `look`, `ask` | `on_may`: `bone.AddonMay`, about steps |
| `climbed(from_hpa, to_hpa)` | gives the metres between two pressures |

Both phones say the same thing with the same signs and units, which their own sensors do not: metres per second squared, degrees per second, hectopascal, lux. `rate` is up to
100 a second; each message draws the app anew, so take what the eye needs, 10 to 30. In a test: `t.addon_says("motion.moved", motion.moved_text(.Compass { degrees: 90.0 }))`.

## What a phone lacks

- **iPhone:** no light. The pressure comes about once a second. Steps go back seven days.
- **Android:** it keeps no steps of earlier days. `steps` tells only those since this app looked for the first time on that day (`whole` is false), for the last eight days
  on which it did. They are in a file that Android does not back up. For all steps of a day use the kit `health`. There are no metres for steps. Before a phone counts, it may
  need some steps in a row.
- Many cheaper Android phones have no gyroscope: then `.Turning` says `.Cannot`, and `.Gravity` and `.Acceleration` are worked out from the one sensor that every phone has,
  a little slower. Pressure is missing on many phones. A simulator has no sensors at all.
- The compass shows the magnetic north. It wants to be turned around now and then, and metal nearby disturbs it.
