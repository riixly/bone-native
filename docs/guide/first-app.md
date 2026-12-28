# Your first app

You make a shopping list: type a thing, add it, tick it off, swipe it away. It is still there tomorrow. The finished app is [`examples/list`](../../examples/list/app.blood).

## 1. Make the app

`bone doctor` says what your computer lacks. When it is content:

```sh
bone new shopping --name "Shopping" --id com.example.shopping
```

This makes the folder `shopping` and shows a small counter in a running simulator or emulator. Leave the command running: every time you save `app.blood`, the app shows the change.

## 2. The three parts

An app is a **state**, **messages** that change it, and a function that **draws** it. Put this into `app.blood`, in place of everything that is there:

```blood
namespace app

pub struct State { draft: str = "" }

pub enum Msg { Draft(str) }

/// What a message changes.
pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Draft(text) => { s.draft = move text }
    }
}

/// What the screen looks like now.
pub fn draw(s: State, mut v: bone.View<Msg>) {
    let page = bone.Style { flex: 1.0, background: v.paper(), padding_top: v.env.top + 16.0 }
    v.col("page", page) { mut v =>
        v.text("title", "Shopping", bone.Style { margin_x: 20.0, ..bone.TITLE })
        v.row("new", bone.Style { gap: 10.0, padding: 20.0 }) { mut v =>
            let field = bone.Style { flex: 1.0, padding: 12.0, radius: 12.0, font_size: 17.0, color: v.ink(), background: v.ink().fade(0.07) }
            v.field("draft", s.draft, bone.Field { placeholder: "What do you need?", return_key: .Done }, field) { move text => .Draft(move text) }
        }
    }
}

/// This app is silent.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

The file `app_tests.blood` still tests the counter. Empty it down to its first line, `namespace app`.

- Whatever happens on the screen becomes a message. `on` changes the state, then `draw` runs again. You never change a view yourself.
- Every view has a name, such as `"draft"`. Views beside each other need different names.
- `v.env.top` is the part of the screen under the clock. `v.paper()` and `v.ink()` are the background and the letters, in light and in dark.
- Every app has a `Sound`. This one plays silence.

## 3. Things in the list

Above the state goes a thing, and the state gets a list of them:

```blood
pub struct Item { name: str, done: bool = false }

pub struct State { items: Vec<Item> = [], draft: str = "" }

pub enum Msg { Draft(str), Add, Tick(u64), Remove(u64), Loaded(str) }

const GREEN: bone.Color = bone.rgb(0x1E7B4F)
```

In `on`, below `.Draft`, `.Add` puts what was typed into the list:

```blood
        .Add => {
            let name = s.draft.trim()
            if name == "" { return }
            s.items.push(Item { name })
            s.draft = ""
            cmds.save("items", to_text(s))
        }
        .Tick(i) => {
            s.items[i].done = !s.items[i].done
            cmds.haptic(.Select)
            cmds.save("items", to_text(s))
        }
        .Remove(i) => {
            let _ = s.items.remove(i) catch { _ => Item { name: "" } }
            cmds.save("items", to_text(s))
        }
        .Loaded(text) => { s.items = from_text(text) }
```

`cmds` is for all that the phone shall do: here to save, and to tap softly against the finger. A `match` must name every message, so the messages of the next steps are in it already.

## 4. Save it

What is saved is a text, and you decide what it looks like. Here it is one line for each thing:

```blood
/// One line for each thing: a sign that tells whether it is done, and its name.
fn to_text(s: State) -> str {
    let out = ""
    for item in s.items { out.push("${if item.done { "x" } else { "-" }}${item.name}\n") }
    out
}

fn from_text(text: str) -> Vec<Item> {
    let out: Vec<Item> = []
    for line in text.lines() {
        if line.len() > 1 { out.push(Item { name: line[1..line.len()].clone(), done: line.starts_with("x") }) }
    }
    out
}
```

At the beginning of `draw`, ask for what was saved. It runs once, when the app opens:

```blood
    v.call("load", "storage", "get", "[\"items\"]") { move r => .Loaded(r.body.clone()) }
```

## 5. Show the list

Below the field, still in the row, a button. `v.on_submit` belongs to the field before it: the key Done adds the thing too.

```blood
            v.on_submit(.Add)
            v.button("add", "Add", .Add, bone.Style { padding: 12.0, radius: 12.0, font_size: 17.0, background: GREEN, color: bone.WHITE, press_opacity: 0.7 })
```

Below that row, the list. It only makes the rows that are on the screen, so it may be long. 56 is the height of a row.

```blood
        v.list("items", s.items.len(), 56.0, bone.Style { flex: 1.0, padding_bottom: v.env.bottom + v.env.keyboard }) { mut v, i => row(s.items[i], i, mut v) }
```

And the row, as a function of its own at the end of the file:

```blood
fn row(item: Item, i: u64, mut v: bone.View<Msg>) {
    let remove = bone.RowAction<Msg> { label: "Delete", msg: .Remove(i), full: true, gone: true }
    v.swipe_row("row", bone.Style { flex: 1.0 }, [move remove], []) { mut v =>
        v.row("line", bone.Style { flex: 1.0, gap: 14.0, padding_x: 20.0, background: v.paper() }) { mut v =>
            v.on_press(.Tick(i))
            v.role(.Checkbox)
            v.checked(item.done)
            v.label(item.name)
            v.space("box", bone.Style { width: 22.0, height: 22.0, radius: 11.0, border_width: 2.0, border_color: GREEN, background: if item.done { GREEN } else { bone.CLEAR } })
            v.text("name", item.name, bone.Style { opacity: if item.done { 0.5 } else { 1.0 }, line: if item.done { .Through } else { .None }, ..bone.BODY })
        }
    }
}
```

`role`, `checked` and `label` are for people who hear the screen instead of seeing it.

## 6. Test it without a phone

Put this into `app_tests.blood`:

```blood
test "what is typed comes into the list" {
    let t = bone.Test.open<State, Msg>(State {}, draw, on)
    t.type_text("page/new/draft", "Milk")
    t.tap("page/new/add")
    assert t.app.state.items.len() == 1
    assert t.app.state.items[0].name == "Milk"
    assert t.app.state.draft == ""
}
```

`page/new/draft` is the way to the field: its name, with those of the views around it. Run it in the app's folder with `bone test`.

## 7. Onto a phone

`bone build android` makes an `.apk`, and on a Mac `bone build ios` an app for the simulator. For real phones and the stores see [Building and publishing](building.md).

If a step does not work, compare your file with [the finished one](../../examples/list/app.blood).
