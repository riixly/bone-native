# {name}: for coding agents

An iPhone and Android app in the language Blood, made with Bone Native. The framework is in `{bone}`. Do not change it for the app's sake.

- Guide: `{bone}/docs/guide/README.md`, a short page for each subject
- Examples: `{bone}/examples/*/app.blood`. `tour` and `parts` use most of what there is
- Every call: `{bone}/bone/*.blood`, `pub fn View.*` for `draw` and `pub fn Cmds.*` for `on`. When you are not sure that a call exists, search there. Do not guess

## Commands

Run them in this folder. `bone` is `{bone}/bin/bone`.

```sh
bone test                      # checks the code and runs the tests, without a phone. Do this after every change
bone test -k "a name"          # only tests with these words in their name
bone dev --browser --no-open   # the app in a browser, without a phone. Says its address. It does not end by itself
bone dev                       # shows every save in a running simulator or emulator. It does not end by itself
bone build android             # an .apk
bone build ios                 # on a Mac: for the simulator, with --phone for a real iPhone
bone doctor                    # what this computer lacks
```

## Files

| | |
|---|---|
| `app.blood` | the app. More `.blood` files beside it belong to it without being named anywhere |
| `app_tests.blood` | the tests |
| `Info.plist` | name, id, and what the app may use, for both phones |
| `package.blood` | where the framework is |
| `assets/`, `assets/fonts/` | pictures (`"asset:logo.png"`) and fonts (`v.font("Lora")`) |
| `words/en.txt` | the texts, when the app has several languages |
| `icon.png` | the icon, 1024 by 1024 |

## The shape of an app

```blood
namespace app

pub struct State { count: u32 = 0, name: str = "" }

pub enum Msg { Add, Name(str) }

pub fn on(mut s: State, move msg: Msg, mut cmds: bone.Cmds<Msg>) {
    match move msg {
        .Add => {
            s.count += 1
            cmds.haptic(.Light)
        }
        .Name(text) => { s.name = move text }
    }
}

pub fn draw(s: State, mut v: bone.View<Msg>) {
    let look = bone.Style { padding: 12.0, radius: 10.0, background: v.ink().fade(0.07), color: v.ink(), font_size: 17.0 }
    v.col("page", bone.Style { flex: 1.0, gap: 16.0, padding: 20.0, padding_top: v.env.top + 20.0, background: v.paper() }) { mut v =>
        v.text("count", "${s.count}", bone.TITLE)
        v.button("add", "One more", .Add, look)
        v.field("name", s.name, bone.Field { placeholder: "Name" }, look) { move text => .Name(move text) }
        if s.name != "" { greeting(s, mut v) }
    }
}

fn greeting(s: State, mut v: bone.View<Msg>) { v.text("hello", "Hello, ${s.name}!", bone.BODY) }

/// Every app needs these three, also a silent one.
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

- `draw` only describes the screen, from the state. It runs again after each message. It changes nothing.
- `on` is the only place where the state changes. What the phone shall do goes through `cmds`.
- Requests, timers and the loading of saved data stand in `draw`. They run while `draw` has them.
- Views beside each other need different names. In a loop put the number into the name: `"card$i"`. Not needed inside the rows of a `v.list`.
- A path such as `"page/add"`, for tests and for `cmds.focus`, is the view's name with those of the views around it.

## Blood is not Rust, Swift or TypeScript

- There are no imports. Write the full name: `bone.Style`, `std.num.max(a, b)`. All files of the app begin with `namespace app`, and function names are shared between them.
- `let` can be changed later. There is no `let mut` and no `var`.
- What a function changes is marked at the call as well: `greeting(s, mut v)`. A closure that draws begins with `{ mut v =>`.
- Numbers are never converted by themselves, and there is no `as`: `n.to_f32()`, `x.round().to_u64()`. A decimal number needs its point: `padding: 12.0`, never `12`.
- `0..n` counts in `u64`, and so do `len()` and places in a list. For another type write `0u32..5u32`.
- Going below 0 in an unsigned number, an overflow, or a place outside a list ends the app. Check before.
- `str` has no `+`. Write `"${a} and $b"`, or `out.push(b)`. A dollar sign is `$$`.
- Texts, lists and structs with them move. From something you only read, take a copy: `s.name.clone()`. In a closure or a `match` that keeps the value: `{ move text => .Name(move text) }`.
- There is no `null`: `Option<T>` is `.Some(x)` or `.None`. `if s.open is .Some(n) { .. }`, `a ?? b`.
- `if` and `match` give values, so there is no `? :`. The last line of a function is its result.
- A `match` needs every case, or `_ => {}`.
- What can fail must be handled: `let _ = s.items.remove(i) catch { _ => Item {} }`.
- Closures go straight into a call. One that uses something around it cannot be kept in a variable: write a small `fn`.
- A closure at the end of a condition needs brackets: `if (list.any { x => x > 2 }) { .. }`.
- Struct fields are divided by commas or new lines. A style can go on from another, which stands last: `bone.Style { color: RED, ..bone.BODY }`.
- `@derive(Copy, Eq)` only fits a type without texts and lists.

## The calls used most

`s` is a `bone.Style`, `k` a name. What is in braces at the end is a closure.

| In `draw` | |
|---|---|
| boxes | `v.col(k, s) { mut v => .. }`, `v.row(k, s) { .. }`, `v.space(k, s)`, `v.scroll(k, s) { .. }`, `v.strip(k, s, bone.ScrollOptions {}) { .. }` |
| text | `v.text(k, "..", s)`, `v.lines(k, "..", 2, s)`, `v.rich(k, s) { mut v => v.raw(k, ".."); v.span(k, "..", s) }`; styles `bone.TITLE`, `HEADING`, `BODY`, `CAPTION` |
| pressing | `v.button(k, "..", msg, s)`; in a box `v.on_press(msg)`, `v.on_long_press(msg)`, `v.label("..")`, `v.role(.Button)`, `v.checked(on)` |
| typing | `v.field(k, value, bone.Field {}, s) { move t => .. }`, then `v.on_submit(msg)` |
| controls | `v.switch(k, on, color) { on => .. }`, `v.slider(k, x, color, s) { x => .. }`, `v.date_picker(k, day, bone.DateOptions {}, s, { d => .. })`, `v.segments(k, names, chosen, bone.SegmentLook {}, s, { n => .. })`, `v.spinner(k, color)` |
| lists | `v.list(k, count, row_height, s) { mut v, i => .. }`, `v.feed(k, count, guess, s) { mut v, i => .. }`, `v.swipe_row(k, s, right, left) { .. }`, `v.sort_list(k, count, row_height, s, { from, to => .. }) { mut v, i => .. }`, `v.refresh(k, busy, color, msg) { .. }` |
| pages | `v.stack(k) { mut v => .. }`, in it `v.screen(k, bone.Screen { title: ".." }) { mut v => .. }`, in that `v.on_back(msg)`, `v.on_right(msg)`; `v.tabs(k, chosen, tabs, bone.TabLook {}, { n => .. }) { mut v, n => .. }` |
| pictures | `v.image(k, "asset:a.png", .Cover, s)`, `v.svg(k, bone.Svg {}, s) { v => v.path(k, "M..", bone.Shape {}) }`, `v.small_icon(k, path, size, color, lines)` |
| gestures | `v.on_drag { d => .. }`, `v.on_swipe(.Left, msg)`, `v.on_pinch { p => .. }` |
| motion, time | `v.spring(k, to, bone.SMOOTH)` gives a number, `v.after(k, ms, msg)`, `v.every(k, ms, msg)`, `v.on_open(msg)` |
| internet | `v.fetch(k, bone.Request { url: ".." }) { move r => .. }` |
| saved text | `v.call(k, "storage", "get", "[\"name\"]") { move r => .Loaded(r.body.clone()) }` |
| the phone | `v.on_news { move text => .. }`, `v.on_sound(started, stopped)`, `v.status_bar(.Light)`, `v.clock()`; `v.env.top`, `bottom`, `keyboard`, `width`, `height`, `dark`, `font_scale` |

| In `on` | |
|---|---|
| saving | `cmds.save("name", text)`, `cmds.keep_secret("name", text)` |
| the screen | `cmds.focus(path)`, `cmds.blur()`, `cmds.scroll_to_row(path, n)`, `cmds.scroll_to_end(path)`, `cmds.animate()` |
| a question | `cmds.ask("title", "text", [bone.Choice<Msg> { label: "OK", msg: .Add }])` |
| more | `cmds.send(msg)`, `cmds.after(ms, msg)`, `cmds.haptic(.Light)`, `cmds.blip(.Tap)`, `cmds.share(text)`, `cmds.copy_text(text)`, `cmds.open_url(url)`, `cmds.clock()`, `cmds.log(text)` |
| sound | `cmds.play()`, `cmds.pause()`, `cmds.knob(0, 0.5)` |
| notifications | `cmds.notify("id", "title", "text", seconds)`, `cmds.notify_daily("id", "title", "text", hour, minute)`, `cmds.notify_cancel("id")` |

| Newer parts | |
|---|---|
| in `draw` | `v.bar_button(k, .Right, bone.BarButton { icon: PATH, label: ".." }, msg)` inside a `v.screen`, `v.progress(k, bone.Progress { value: 0.4 }, s)`, `v.progress_ring(k, 48.0, bone.Progress {})`, `v.disabled(on)`, `v.hint("..")`, `v.touches(.Through)`, `v.on_leave(msg)`, `v.on_return(msg)` |
| own files | `cmds.file_write("a/b.txt", text)`, `cmds.file_read(name)`, `cmds.share_file(name, "B.txt")`; answers in `v.on_files { move f => .. }` |
| a database | `cmds.db_open("notes", steps)`, `cmds.db_run("notes", tag, "insert .. (?)", [.Text(t)])`, `cmds.db_query("notes", tag, "select ..", [])`; answers in `v.on_db { move a => .. }`. Values always stand for a `?` |
| sending files | `cmds.transfer("photo", bone.Transfer { url: "..", body: .File { name } })`; progress and answer in `v.on_transfer { move t => .. }` |
| signing in | `cmds.sign_in("google", bone.google("..", ".."))`, `v.sign_token(k, "google") { move t => .. }`, `bone.read_sign(text)` |
| add-ons | `bone add FOLDER`, `cmds.ask_addon("name.what", "[1]")`, `v.on_addon("name.what") { move r => .. }` |

## `Info.plist` switches parts on

Without its key a part does not work, and mostly says so in a news text that ends in `missing`: `BoneNotify`, `BoneAlarm`, `BoneBackground`, `BoneOnline`, `BoneAudio`, `BoneMic`, `BoneRefresh`, `BonePins`, `BoneCamera`, `BoneLocation`, `BoneFace`, `BoneVideo`, `BoneWeb`, `BoneMaps`, `BoneShop`, `BonePush`. The iPhone also
wants a sentence for the person, such as `NSCameraUsageDescription`. See `{bone}/docs/guide/phone.md`.

## Before you say that it is done

- `bone test` passes, with a test for what you built: `bone.Test.open<State, Msg>(State {}, draw, on)`, then `t.tap(path)`, `t.type_text(path, "..")`, `t.text(path)`. See `{bone}/docs/guide/tests.md`.
- It looks right in light and dark (`v.ink()`, `v.paper()`), and nothing lies under the clock or the keyboard.
- Pictures and drawings that can be pressed have a `v.label`.
- No secret key is in the code. Whoever has the app can read it.
- A test is not a phone. Say what nobody has seen on one.
