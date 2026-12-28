# Menus and choices

## A menu on a button

```blood
v.row("more", bone.Style { min_height: 44.0, padding_x: 12.0 }) { mut v =>
    v.menu("", [
        bone.MenuItem { label: "Rename", msg: .Some(.Rename), icon: bone.ICON_PENCIL }
        bone.MenuItem { label: "Sort by", items: [
            bone.MenuItem { label: "Name", msg: .Some(.Sort(0)), on: s.sort == 0 }
            bone.MenuItem { label: "Day", msg: .Some(.Sort(1)), on: s.sort == 1 }
        ] }
        bone.MenuItem { label: "Delete", msg: .Some(.Ask), icon: bone.ICON_TRASH, danger: true, line: true }
    ])
    v.text("name", "More", v.letters(.Body))
}
```

A press opens the phone's own menu beside the view. Its first argument is a title, or "". `on` is a tick, `danger` red, `off` cannot be chosen now, and `line` begins a new group. `items` makes a menu inside the menu; more than one inside another works on
the iPhone only, and Android shows those lines in one list.

`v.hold_menu` does the same after a long press, beside what a short press does. A screen reader offers it as "Menu", or as `v.hold_label` says when it stands before.

An icon is a drawing in lines on a field of 24 by 24. Android 9 shows menus without them.

## Choices from below

```blood
cmds.action_sheet("Delete this photo?", "It cannot be brought back.", [
    bone.Choice<Msg> { label: "Delete photo", msg: .Delete, danger: true }
    bone.Choice<Msg> { label: "Cancel", msg: .Close, cancel: true }
])
```

A touch beside it means `cancel`, so give one. Android and the iPad show the choices as a small window.

In a test, `t.choose("Delete photo")` takes a line of the menu or of the choices that opened last.

## Short messages

```blood
if s.toast is .Some(text) {
    v.toast("toast", bone.Toast { text: text.clone(), action: "Undo" }, .Undo, .ToastGone)
}
```

It stands at the bottom above everything drawn before it, so call it last. `.ToastGone` comes after four seconds, or eight with an action; `ms` says it otherwise. Take the text out of your state then. A screen reader says it at once. `above`
leaves room below it, such as for tabs.

## Small hints

```blood
v.col("star", bone.Style { width: 44.0, height: 44.0 }) { mut v =>
    v.on_press(.Star)
    v.label("Star")
    v.icon("icon", bone.ICON_STAR, 24.0, bone.CLEAR)
    if s.hint { v.tip("Keeps the letter at the top", 200.0, .Below, .HintGone) }
}
```

The hint hangs on the view that it is called in, 200 points wide here, and moves nothing. `.AboveStart` and the like let it reach to one side, for buttons at the edge of the screen. It goes after five seconds. A box around it that hides what reaches over its
edge cuts it off.
