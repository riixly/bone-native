# One look for the whole app

A theme holds the colors for light and dark, the corners, the distances and the kinds of text. All ready-made parts take theirs from it. Without one they look as the phone does. Give it first in `draw`:

```blood
v.theme(bone.Theme {
    light: bone.Colors { accent: bone.rgb(0xDC1F3A) }
    dark: bone.Colors { accent: bone.rgb(0xFF5A70) }
    corner: 16.0
})
```

What you leave open is as usual. An app with a color of its own in both halves is easy to read in both; with only a light one, the dark half uses the same.

Your own parts can use it too:

```blood
let c = v.colors()
let title = v.letters(.Title)
let page = bone.Style { flex: 1.0, padding: v.gap(.Medium), gap: v.gap(.Small), background: c.paper }
v.col("page", page) { mut v =>
    v.text("title", "Today", title)
    v.push_button("go", "Start", .Main, .Start, bone.Style {})
}
```

- `v.colors()` gives the colors for what the person has now: `accent`, `on_accent`, `ink`, `soft`, `faint`, `paper`, `card`, `raised`, `fill`, `line`, `danger`, `good` and `warning`.
- `v.letters(kind)` is `.Title`, `.Heading`, `.Body`, `.Label` or `.Caption`. All grow with the text size of the phone.
- `v.corner(size)` and `v.gap(size)` are `.Small`, `.Medium` or `.Large`.
- `v.push_button` is `.Main`, `.Soft`, `.Plain` or `.Danger`, and at least 48 points high.

A style or a color that you give to a part wins over the theme.
