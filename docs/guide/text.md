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
| `caps` | `.Upper`, `.Lower` or `.Words`, whatever the text says |
| `tabular: true` | all digits have one width, so a clock does not jump |
| `color_to`, `outline`, `glow` | a gradient, a line around the letters, light behind them |

## No more than so many lines

```blood
v.lines("news", s.name, 2, bone.BODY)
```

What does not fit ends in three dots.

## One line that shrinks until it fits

```blood
v.fitting("total", "1,204,000 steps", 0.5, bone.Style { font_size: 40.0 })
```

Here the letters shrink to half their size at most. Only what does not fit even then ends in three dots.

## Links, phone numbers and days in a text

```blood
let find = bone.Links { web: true, phone: true, date: true, color: BLUE }
v.linked("about", "Call 0171 2345678 or see www.example.com by 12 March 2027.", find, bone.BODY) { move found => .Open(move found) }
```

Switch on what you want to be found: `web`, `mail`, `phone`, `date`. Nothing opens by itself: the message says what was pressed, and `cmds.open_url(found.address())` in `on` opens it. A day comes as `.Date(year, month, day)`. Days are found as
2027-03-12, 12.03.2027, 12 March 2027 and March 12, 2027, with English names of months; 03/12/2027 is left alone, because it is another day in other countries. On an iPhone the person can also mark such a text.

## How large the letters get

Letters grow with the text size that the person has chosen. Where there is truly no room for that, such as in a round badge, set a limit for all letters inside:

```blood
v.col("badge", bone.Style { width: 28.0, height: 28.0 }) { mut v =>
    v.most_letters(1.5)
    v.text("count", "12", bone.Style {})
}
```

Use it with care: who asks for large text needs it to read. Let a text take more lines instead wherever you can, and never go below 1.5 for anything that matters.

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

## Text that can be marked

With `selectable: true` in its style the person can mark a text and copy it.

## Numbers and titles that move

```blood
v.rolling("steps", 12480, bone.Style { font_size: 64.0, weight: .Medium }, ",")
v.arriving("welcome", "Good morning", bone.TITLE)
```

`rolling` rolls each digit to its new place when the number changes. The letters of `arriving` come one after the other.
