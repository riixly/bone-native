# contacts

Chooses a person, a number or a mail address on the phone's own page, without a permission. With permission it also reads, searches, adds and changes contacts.
In Blood alone, for the iPhone and Android. Everything stays on the phone: the kit sends nothing anywhere.

    bone add github:tuancookiez-hub/bone-native/kits/contacts@vX.Y.Z

## Permissions

| | iPhone | Android |
| --- | --- | --- |
| `pick` | none | none |
| `look`, `ask`, `search`, `read`, `add`, `change` | `NSContactsUsageDescription` | the same key: with it the app gets `READ_CONTACTS` and `WRITE_CONTACTS` |

So an app that only lets people choose writes nothing into its Info.plist, and nobody is asked. For the rest put a sentence there that says what the app does with
contacts; the iPhone shows it. The person is asked at the first `search`, `read`, `add` or `change`, or when you call `ask`.

## A whole sample

```blood
namespace app

pub struct State { friend: str = "Nobody yet", names: Vec<str> = [] }

pub enum Msg {
    Choose
    Look
    Picked(contacts.One)
    Found(contacts.Found)
}

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Choose => contacts.pick(mut cmds, .Phone)
        .Look => contacts.search(mut cmds, "ada")
        .Picked(one) => {
            if one.person is .Some(p) { s.friend = "${p.name}: ${p.phones[0].text}" } else if one.why.len() > 0 { cmds.log(one.why) }
        }
        .Found(f) => {
            s.names = []
            for p in f.people { s.names.push(p.name.clone()) }
        }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    contacts.on_picked(mut v) { move one => .Picked(move one) }
    contacts.on_found(mut v) { move found => .Found(move found) }
    v.col("page", bone.Style { flex: 1.0, gap: 16.0, padding: 32.0, justify: .Center }) { mut v =>
        v.text("friend", s.friend, bone.Style {})
        v.button("choose", "Choose a number", .Choose, bone.Style { padding: 14.0 })
        v.button("look", "Search for Ada", .Look, bone.Style { padding: 14.0 })
        for i in 0..s.names.len() { v.text("name$i", s.names[i], bone.Style {}) }
    }
}

pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | Heard by |
| --- | --- |
| `pick(mut cmds, .Person)`, `.Phone`, `.Mail` | `on_picked`: `One { person, why }`. Neither of them: the person closed the page |
| `look`, `ask` | `on_may`: `bone.AddonMay` |
| `search(mut cmds, words, from, most)` | `on_found`: `Found { words, people, more, why }`. `""` is everybody |
| `read(mut cmds, id)` | `on_read`: `One` |
| `add`, `change(mut cmds, person)` | `on_saved`: `Saved { id, why }` |

In a test: `t.addon_answers("contacts.pick", contacts.one_text(person))` and `t.addon_answers("contacts.search", contacts.found_text("ada", [person], false))`.

## What a phone lacks

- **Android:** `pick(.Person)` gives only the name when the app may not read contacts. Ask for `.Phone` or `.Mail` to get one of these without a permission.
- **iPhone:** from iOS 18 on the person may show the app only some contacts. Then `on_may` says `.Partly`, and `search` finds only those.
- `search` finds names on both. A number or a mail address must be written out on the iPhone; Android also finds the beginning of one.
- Not in here: pictures, postal addresses, birthdays and groups, and deleting. `change` leaves them as they are. Android's "home", "work" and so on are the words of
  the kit; the person's own words come as they are.
- `id` is this phone's name for a person. It can change when contacts are joined, so keep the new one that `on_saved` gives.
