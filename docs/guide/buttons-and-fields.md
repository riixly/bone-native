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

`v.label` is what a screen reader says, and `v.role` what kind of thing it is: `.Button`, `.Link`, `.Header`, `.Image`, `.Switch`, `.Checkbox`. A button with a word needs neither; one with only a picture needs a label.

<!-- new: after joining -->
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

## Typing

```blood
let look = bone.Style { padding: 12.0, radius: 10.0, background: v.ink().fade(0.07), color: v.ink(), font_size: 17.0 }
v.field("name", s.name, bone.Field { placeholder: "Your name", capitalize: .Words, return_key: .Next }, look) { move text => .Name(move text) }
v.on_submit(.Save)
```

The field shows what is in the state, and every key sends a message with the whole text. `v.on_submit` right after it hears the return key.

`bone.Field` also has `keyboard` (`.Email`, `.Number`, `.Decimal`, `.Phone`, `.Url`, `.Search`), `secure` for passwords, `multiline`, `max_length`, `autofocus` and `editable`. `cmds.focus("page/name")` puts the cursor into a
field, and `cmds.blur()` closes the keyboard.

<!-- new: after joining -->
`purpose` in `bone.Field` tells the phone what the field is for, so that it can offer to fill it in: `.Email`, `.Password`, `.NewPassword`, `.OneTimeCode`, `.Name`, `.Phone`, `.Address`, `.CardNumber` and more. `clear_button: true` shows a small
cross that empties the field.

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
