# bluetooth

Bluetooth low energy: searches for things nearby, connects, reads, writes, and hears of changes. For a heart rate strap, a lamp, a sensor or a toy.
In Blood alone, for the iPhone and Android. The kit sends nothing anywhere.

    bone add github:tuancookiez-hub/bone-native/kits/bluetooth@vX.Y.Z

## Permissions, and why

| | |
| --- | --- |
| iPhone | `NSBluetoothAlwaysUsageDescription` in your Info.plist, a sentence that says for what. iOS shows it at the first `search` or `connect` |
| Android 12 and later | `BLUETOOTH_SCAN` and `BLUETOOTH_CONNECT`. The person is asked for "nearby devices". The app promises Android not to work out the place from it |
| Android 9 to 11 | `ACCESS_FINE_LOCATION`: before Android 12 a search needs the place, and the phone's location must be switched on. On later phones the app does not have it |

## A whole sample

It searches for heart rate straps, connects with the first one and shows the pulse.

```blood
namespace app

pub struct State { said: str = "Nothing yet", strap: str = "" }

pub enum Msg { Search, Leave, Ble(bluetooth.News) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Search => bluetooth.search(mut cmds, bluetooth.Filter { services: ["180d"] })
        .Leave => bluetooth.leave(mut cmds, s.strap)
        .Ble(.Found(t)) => {
            if s.strap == "" {
                s.strap = t.id.clone()
                bluetooth.stop_search(mut cmds)
                bluetooth.connect(mut cmds, t.id)
            }
        }
        .Ble(.Connected { id, values }) => bluetooth.listen(mut cmds, id, "180d", "2a37")
        .Ble(.Value { id, service, value, bytes }) => {
            // The first byte says how the pulse is written: in one byte, or in two.
            if bytes.len() > 1 && bytes[0] & 1 == 0 { s.said = "Pulse ${bytes[1]}" }
        }
        .Ble(.Gone { id, why }) => {
            s.strap = ""
            s.said = "Gone. $why"
        }
        .Ble(.Failed { what, id, why }) => s.said = "$what: $why"
        .Ble(_) => {}
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    bluetooth.on_news(mut v) { move n => .Ble(n) }
    v.col("page", bone.Style { flex: 1.0, gap: 12.0, padding: 60.0 }) { mut v =>
        v.text("said", s.said, bone.Style {})
        v.button("search", "Search", .Search, bone.Style { padding: 10.0 })
        v.button("leave", "Leave it", .Leave, bone.Style { padding: 10.0 })
    }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

| Call | Answer in `on_news` |
| --- | --- |
| `look` | `Power`, without asking the person. Later also whenever it changes |
| `search(mut cmds, filter)`, `stop_search` | `Found` for each thing, `SearchEnded` |
| `connect(mut cmds, id)`, `leave` | `Connected` with all that it offers, `Gone` |
| `read`, `write`, `listen(mut cmds, id, service, value, ..)` | `Value`, `Wrote`, `Listens`; after `listen` a `Value` for each change |

What did not go comes as `Failed`. Several questions at once are fine: they are done one after the other.

## What is not there, and what one phone lacks

- Not here: the old Bluetooth of headphones and keyboards, being a thing oneself, and working while the app is closed. A search ends when the app goes out of sight.
- **iPhone:** the `id` of a thing is made up by the iPhone, so another iPhone has another one. Pairing is asked by iOS itself when the thing wants it.
- **Android:** the `id` is the address of the thing. `connect` gives up after some 30 seconds; an iPhone tries until you `leave`. More than five searches in half a minute are refused by Android.
- The simulator has no Bluetooth: there `look` says `Missing`.
