# Text

```blood
v.text("title", "A quiet week", bone.TITLE)
v.text("about", "Time spent reading.", bone.Style { color: v.ink().fade(0.6), ..bone.BODY })
```

There are four usual kinds: `bone.TITLE`, `bone.HEADING`, `bone.BODY` and `bone.CAPTION`. They are only styles, so take your own instead when you like. Letters have the color of `v.ink()` unless you give one, and grow with the
person's text size.

| In `bone.Style` | |
|---|---|
| `font_size`, `line_height`, `letter_spacing` | in points |
| `weight` | `.Light`, `.Regular`, `.Medium`, `.Semibold`, `.Bold`, `.Heavy`, `.Black` |
| `font` | `.System`, `.Mono`, `.Serif`, `.Rounded`, `.Condensed`, or your own |
| `italic`, `line: .Under`, `line: .Through` | |
| `text_align` | `.Left`, `.Center`, `.Right` |
| `tabular: true` | all digits have one width, so a clock does not jump |
| `color_to`, `outline`, `glow` | a gradient, a line around the letters, light behind them |

## No more than so many lines

```blood
v.lines("news", s.name, 2, bone.BODY)
```

What does not fit ends in three dots.

## Mixed styles

```blood
v.rich("sum", bone.BODY) { mut v =>
    v.raw("a", "You walked ")
    v.span("b", "12 km", bone.Style { weight: .Bold, color: RED })
    v.raw("c", " this week.")
}
```

## Your own font

Put `Lora.ttf` or `Lora.otf` into the folder `assets/fonts` of the app. Its name is that of the file:

```blood
let lora = v.font("Lora")
v.text("poem", "The sea is calm tonight.", bone.Style { font: lora, font_size: 24.0 })
```

An own font keeps the weight of its file: for bold letters take the file of the bold font.

<!-- new: after joining -->
## Text that can be marked

With `selectable: true` in its style the person can mark a text and copy it.

## Numbers and titles that move

```blood
v.rolling("steps", 12480, bone.Style { font_size: 64.0, weight: .Medium }, ",")
v.arriving("welcome", "Good morning", bone.TITLE)
```

`rolling` rolls each digit to its new place when the number changes. The letters of `arriving` come one after the other.
