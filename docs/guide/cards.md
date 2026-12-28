# Cards, rows and tables

These parts take their look from the [theme](theme.md).

```blood
v.card("sound", bone.Style {}) { mut v =>
    v.list_row("sound", bone.ListRow { title: "Sound", value: "Rain", icon: bone.ICON_MUSIC, arrow: true }, .Some(.Open), bone.Style {})
    v.divider("line", 52.0)
    v.list_row_with("night", bone.ListRow { title: "At night" }, .None, bone.Style {}) { mut v =>
        v.switch("on", s.night, bone.CLEAR) { on => .Night(on) }
    }
}
```

- `v.card` lifts a group from the page.
- `v.divider` is a thin line. Its number is how far in it begins.
- `v.list_row` has a title, and if you like a `note` below it, an `icon`, a `value` and an `arrow`. `.None` instead of a message: it only shows something. `v.list_row_with` takes something of your own at its end.

## Chips

```blood
v.row("filters", bone.Style { wrap: true, gap: 8.0 }) { mut v =>
    v.chip("new", bone.Chip { label: "New", on: s.only_new }, .OnlyNew)
    v.chip("tea", bone.Chip { label: "Tea", remove: "Remove" }, .NoTea)
}
```

`on` fills it. `remove` adds a cross, and is what a screen reader says for it.

## A part that folds open

```blood
v.fold("more", "More about it", s.more, .More, bone.Style {}) { mut v =>
    v.text("words", "It is made of wood.", v.letters(.Body))
}
```

`s.more` says whether it is open, and `.More` turns it around. What is in it exists only while it is open.

## A table

```blood
let columns: Vec<bone.TableColumn> = [bone.TableColumn { title: "Tea", part: 2.0 }, bone.TableColumn { title: "Price", number: true }]
v.table("prices", columns, s.rows, bone.TableLook { least: 0.0, stripes: true }, bone.Style {})
```

`s.rows` is a `Vec<Vec<str>>`, one list of texts for each row. `part` shares the width out. With `least: 600.0` the table can be moved sideways on a screen that is narrower. A screen reader says each value with its column. All rows exist at once, so take a
[list](lists.md) for more than some hundred.
