# Choices and forms

All parts here take their look from the [theme](theme.md), and every line is at least 44 points high.

## A checkbox

```blood
v.checkbox("terms", "I have read the terms", s.agreed, bone.Style {}) { on => .Agree(on) }
```

## Round choices, of which one counts

```blood
v.choices("size", "Size", ["Small", "Medium", "Large"], .Some(s.size), bone.Style {}) { n => .Size(n) }
```

The second argument tells a screen reader what they are about. `.None` instead of `.Some(..)` means that nothing is chosen yet.

## A line that opens a list

```blood
v.dropdown("land", bone.Dropdown { label: "Country" }, ["Austria", "Malaysia"], s.land, bone.Style {}) { n => .Land(n) }
```

It opens the phone's own menu, with a tick at the present choice. `placeholder` stands there while `s.land` is `.None`.

## Fields that are checked

```blood
let wrong = bone.check(s.mail, [.Needed("Write your address"), .Email("This is no address")])
v.form_field("mail", s.mail, bone.FormField {
    label: "E-mail", help: "Only for your receipt", error: wrong.clone(), show: s.tried
    field: bone.Field { keyboard: .Email, purpose: .Email, capitalize: .None }
}, bone.Style {}) { move t => .Mail(move t) }
v.on_submit(.Send)
```

`bone.check` gives the message of the first check that fails, or "". There are `.Needed`, `.Email`, `.Number`, `.Least(8, ..)` and `.Most(200, ..)` for letters, `.Same(s.password, ..)`, and `.Right(anything, ..)` for a check of your own.

The message shows when the person has left the field, so nobody is corrected while typing. `show` shows it at once: set it when somebody wants to send the form, and send only when `bone.all_right([wrong])`. Check again in `on` and on your server, because a
field only shows what is wrong. A screen reader says the message when it appears.

## Suggestions while typing

```blood
v.suggest_field("town", s.town, bone.FormField { label: "Town" }, s.towns, bone.Style {}) { move t => .Town(move t) }
```

Below the field stand up to five of your texts that fit, first those that begin with what was typed. The person may also type something else.

## A color

```blood
v.color_picker("paint", s.paint, bone.ColorLook { ready: [bone.rgb(0xDC1F3A), bone.rgb(0x2F6FED)] }, bone.Style {}) { to => .Paint(to) }
```

`s.paint` is a `bone.Shade`. `s.paint.color()` is the color, `bone.Shade.of(color)` the way back, and `color.hex()` its name. With `any: false` only the ready ones are there.
