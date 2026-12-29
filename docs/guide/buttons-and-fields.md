# Buttons and fields

## Pressing

```blood
v.button("save", "Save", .Save, bone.Style { padding: 14.0, radius: 12.0, background: RED, color: bone.WHITE, press_opacity: 0.6 })
```

`press_opacity`, `press_scale` and `press_background` say what it looks like under the finger. Any box can be pressed:

```blood
v.col("card", bone.Style { padding: 20.0, press_scale: 0.97 }) { mut v =>
    v.on_press(.Open(1))
    v.on_long_press(.Ask)
    v.role(.Button)
    v.label("Open the first letter")
    v.text("name", "First letter", bone.BODY)
}
```

`v.label` is what a screen reader says, and `v.role` what kind of thing it is: `.Button`, `.Link`, `.Header`, `.Image`, `.Switch`, `.Checkbox`, `.Progress`, `.Tab`, `.Slider`, `.Search`, `.Alert`. A button with a word needs neither; one with only a picture needs a label.

A small button is easier to hit with `press_area` in its style: so many points around it count too.

```blood
v.col("star", bone.Style { width: 24.0, height: 24.0, press_area: 12.0, opacity: if s.loading { 0.4 } else { 1.0 } }) { mut v =>
    v.disabled(s.loading)
    v.on_press(.Save)
    v.role(.Button)
    v.label("Star")
    v.hint("Keeps the letter at the top")
    v.small_icon("icon", STAR, 24.0, RED, false)
}
```

`v.disabled(true)` stands before what is inside: nothing in the box answers a press, and a screen reader says so. What it looks like then is yours. `v.hint` is said last. `v.value(.Text("Half full"))` says how something stands, and
`v.expanded(open)` whether a part that opens is open.

### More for a screen reader

```blood
v.row("mail", bone.Style { padding: 12.0 }) { mut v =>
    v.label("Letter from Mia")
    v.action("Archive", .Archive)
    v.action("Delete", .Delete)
    v.text("who", "Mia", bone.Style {})
}
v.col("volume", bone.Style { height: 40.0 }) { mut v =>
    v.label("Volume")
    v.value(.Range(s.level, 0.0, 10.0))
    v.on_adjust(.Louder, .Quieter)
}
v.col("score", bone.Style {}) { mut v =>
    v.read_order(["points", "title"])
    v.text("title", "Score", bone.Style {})
    v.text("points", "120", bone.Style {})
}
```

- `v.action` offers what others reach by swiping or in a menu, under a name in the language of the app. It is for a view that is read as one, with nothing in it to press.
- `v.on_adjust` is for your own slider or counter: a screen reader makes it larger and smaller.
- `v.read_order` names what is directly inside by its keys. What is not named comes after it.
- `v.unheard()` leaves out the view and all that is in it. Use it only for decoration, or for what is said elsewhere.
- `v.language("fr")` says that the texts in the view are French, where that is another language than the app's.
- The role `.Alert` is read out when it comes, and again when its words change.

### What the person has switched on

`v.env.reader`, `v.env.bold_text`, `v.env.more_contrast` and `v.env.less_clear` say whether a screen reader, bold text, more contrast or less transparency is on, and `v.env.reduce_motion` whether the person wants less motion.
The page is drawn again when one of them changes. Android tells at once only about the screen reader; the others are read when the app comes back. It knows bold text from version 12 on and more contrast from 14 on, and it has no
setting for less transparency, so `less_clear` is always false there.

## Typing

```blood
let look = bone.Style { padding: 12.0, radius: 10.0, background: v.ink().fade(0.07), color: v.ink(), font_size: 17.0 }
v.field("name", s.name, bone.Field { placeholder: "Your name", capitalize: .Words, return_key: .Next }, look) { move text => .Name(move text) }
v.on_submit(.Save)
```

The field shows what is in the state, and every key sends a message with the whole text. `v.on_submit` right after it hears the return key.

`bone.Field` also has `keyboard` (`.Email`, `.Number`, `.Decimal`, `.Phone`, `.Url`, `.Search`), `secure` for passwords, `multiline`, `max_length`, `autofocus` and `editable`. `cmds.focus("page/name")` puts the cursor into a
field, and `cmds.blur()` closes the keyboard.

`v.focused("name")` says while drawing whether the field has the keyboard. After `cmds.focus` and `autofocus` too: the phone answers right after that step, and the page is drawn once
more. A test does the same, so after a tap that calls `cmds.focus` it needs no `t.focus`.

`purpose` in `bone.Field` tells the phone what the field is for, so that it can offer to fill it in: `.Email`, `.Password`, `.NewPassword`, `.OneTimeCode`, `.Name`, `.Phone`, `.Address`, `.CardNumber` and more. `clear_button: true` shows a small
cross that empties the field.

### The cursor and the keyboard

```blood
v.field("note", s.note, bone.Field { placeholder: "Note" }, bone.Style { padding: 12.0 }) { move text => .Note(move text) }
v.on_marked { from, to => .Marked(from, to) }
v.on_keyboard(.Typing(true), .Typing(false))
```

Both stand right after their field. `v.on_marked` says where the cursor is, or which letters are marked, counted from 0; both numbers are the same when nothing is marked. `v.on_keyboard` tells when the field gets the keyboard and when it
loses it. In `on`, `cmds.mark("page/note", 0, 4)` marks the first four letters, `cmds.mark("page/note", 4, 4)` puts the cursor behind them, and `cmds.mark_all("page/note")` marks everything. The field gets the keyboard with it.

### A bar above the keyboard

```blood
v.key_bar("tools", bone.Style { height: 44.0, background: v.paper() }) { mut v => v.button("bold", "Mark", .Bold, bone.Style { padding: 10.0 }) }
```

It is there only while the keyboard is open. Put it last, directly into the page that has the size of the screen. `v.focused("note")` says which field is typed in, for a bar that belongs to only one.

## Switches, sliders, wheels

```blood
v.switch("sound", s.on, RED) { on => .Flip(on) }
v.slider("loud", s.level, RED, bone.Style { height: 40.0 }) { to => .Level(to) }
v.time_wheel("wake", s.minutes, bone.Style { height: 180.0 }) { at => .Minutes(at) }
v.spinner("busy", bone.CLEAR)
```

A slider goes from 0 to 1. The wheel counts minutes since midnight, and `v.length_wheel` is the same for how long something takes. With `bone.CLEAR` as its color a thing keeps the color of the phone.

## Dates

```blood
v.date_picker("day", s.day, bone.DateOptions { look: .Calendar, time: true }, bone.Style {}, { day => .Day(day) })
```

The looks are `.Compact`, `.Wheel` and `.Calendar`. `s.day` is a `bone.Day` with `year`, `month`, `day` and `minute`.

## A question

```blood
cmds.ask("Delete this letter?", "It cannot be brought back.", [
    bone.Choice<Msg> { label: "Cancel", msg: .Close, cancel: true }
    bone.Choice<Msg> { label: "Delete", msg: .Delete(1), danger: true }
])
```
