# calendar

Offers an event to the phone's calendar on the phone's own page, without a permission. With permission it also reads the events of some days, adds, changes and deletes
them, and does the same with the reminders of the iPhone. In Blood alone. Everything stays on the phone: the kit sends nothing anywhere.

    bone add github:tuancookiez-hub/bone-native/kits/calendar@vX.Y.Z

## Permissions

| What the app does | Key in Info.plist | On Android |
| --- | --- | --- |
| `offer` | none | none |
| everything else with events | `NSCalendarsFullAccessUsageDescription` | with this key the app gets `READ_CALENDAR` and `WRITE_CALENDAR` |
| only `add`, on the iPhone, seeing no other events | `NSCalendarsWriteOnlyAccessUsageDescription` | has nothing like it, so use `offer` there |
| reminders | `NSRemindersFullAccessUsageDescription` | has none |

Each key is a sentence that says what the app does with it; the iPhone shows it. The person is asked when you first call something that needs it, or when you call `ask`.

## A whole sample

```blood
namespace app

pub struct State { line: str = "", week: Vec<calendar.Event> = [] }

pub enum Msg {
    Plan
    Look
    Offered(calendar.Offer)
    Week(calendar.Span)
}

fn day(cmds: bone.Cmds<Msg>, later: i64, minute: i64) -> bone.Day {
    let c = cmds.clock()
    let d = bone.Day { year: c.year, month: c.month, day: c.day }
    let there = bone.Clock.at((d.number() + later) * 86_400_000, 0)
    bone.Day { year: there.year, month: there.month, day: there.day, minute }
}

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        // Tomorrow from half past three to half past four, with a word ten minutes before.
        .Plan => calendar.offer(mut cmds, calendar.Event { title: "Tea", start: day(cmds, 1, 930), end: day(cmds, 1, 990), alerts: [10] })
        .Look => calendar.days(mut cmds, day(cmds, 0, 0), day(cmds, 7, 0))
        .Offered(o) => { s.line = if o == .Saved { "It is in your calendar." } else { "" } }
        .Week(w) => {
            s.line = w.why.clone()
            s.week = w.events.clone()
        }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    calendar.on_offered(mut v) { move o => .Offered(o) }
    calendar.on_days(mut v) { move w => .Week(move w) }
    v.col("page", bone.Style { flex: 1.0, gap: 16.0, padding: 32.0, justify: .Center }) { mut v =>
        v.button("plan", "Plan tea", .Plan, bone.Style { padding: 14.0 })
        v.button("look", "This week", .Look, bone.Style { padding: 14.0 })
        v.text("line", s.line, bone.Style {})
        for i in 0..s.week.len() { v.text("event$i", "${s.week[i].start.text()}  ${s.week[i].title}", bone.Style {}) }
    }
}

pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | Heard by |
| --- | --- |
| `offer(mut cmds, event)` | `on_offered`: `.Saved`, `.Closed`, `.Unknown`, `.Failed` |
| `look`, `ask(mut cmds, .Events)` or `.Reminders` | `on_may`: `May { what, may }` |
| `calendars(mut cmds)` | `on_calendars` |
| `days(mut cmds, from, to)` | `on_days`: `Span { from, to, events, why }` |
| `add`, `change`, `remove(mut cmds, event, .Only)` or `.All` | `on_saved`: `Saved { id, why }` |
| `reminders`, `add_reminder`, `change_reminder`, `remove_reminder` | `on_reminders`, and `on_saved` |

Days are `bone.Day`, what the clock on the wall says. A whole day has the same `start` and `end`. An event that repeats comes once for each time; `.Only` changes this one
and `.All` all of them. In a test: `t.addon_answers("calendar.days", calendar.span_text(from, to, [event]))`.

## What a phone lacks

- **Android** never says whether the person saved what `offer` showed: it is always `.Unknown`. Its page takes no alerts, which are left out there. There are no reminders
  that apps share, and an event cannot move to another calendar.
- **iPhone:** `days` looks through four years at most.
- Not in here: guests, links, news when another app changes the calendar, and rules such as "every second Tuesday". Those are read as `.Other`, and `change` leaves them.
