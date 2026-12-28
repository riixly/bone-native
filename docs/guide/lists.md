# Lists

## Rows of one height

```blood
v.list("letters", s.names.len(), 56.0, bone.Style { flex: 1.0 }) { mut v, i =>
    v.row("line", bone.Style { flex: 1.0, padding_x: 20.0, align: .Center }) { mut v =>
        v.on_press(.Open(i))
        v.text("name", s.names[i], bone.BODY)
    }
}
```

You say how many rows there are and how tall each is, and draw the row with the number `i`. Only the rows on the screen exist, so a list may have thousands. The names inside a row may be the same in every row.

A list opens with the rows on the screen alone and prepares those around it a moment later, so a page comes up sooner. In a quick scroll it prepares more rows where the scroll goes. You do nothing for either. In a test all of them are there at once.

## Rows of any height

For a chat, or texts of any length:

```blood
v.feed("chat", s.names.len(), 70.0, bone.Style { flex: 1.0, gap: 8.0, padding_x: 16.0 }) { mut v, i =>
    v.text("words", s.names[i], bone.BODY)
}
```

70 is only a guess how tall a row is. It helps the scroll bar until a row was seen. `cmds.scroll_to_row("page/chat", 200)` goes to a row, and `cmds.scroll_to_end("page/chat")` to the last one.

## Rows that keep what is theirs

In `list` and `feed` a row is known by its place. When rows can go away, come in between or move, tell which is which:

```blood
v.list_by("mail", s.mails.len(), 56.0, bone.Style { flex: 1.0 }, { i => s.mails[i].id }) { mut v, i =>
    v.text("name", s.mails[i].name, bone.BODY)
}
```

The key is a number or a text, and no two rows have the same. A text is given with `.clone()`. What is typed in a row, how far it is swiped aside and its views then stay with the thing and not with the place. `feed_by` does the same for rows of any height, and what is read stays where it is when rows come in above. `sort_list_by` is for a list in the person's own order. In a test such a row is called by its key: `page/mail/17`.

## A chat

`v.chat` is `feed_by` for a talk. It opens at its end. While the person is at the end, new rows glide in, and the page stays there when the last row grows or the keyboard opens. While they read further up, nothing moves. Older rows may come in above at any time.

```blood
v.chat("talk", s.lines.len(), 60.0, bone.Style { flex: 1.0, gap: 8.0 }, { i => s.lines[i].id }) { mut v, i =>
    v.text("words", s.lines[i].text, bone.BODY)
}
if s.more { v.on_near_top(.Older) }
```

`on_near_top` stands right after the list and sends one message when less than a screen is left above. It sends the next one only when other rows are there. `on_near_end` does the same for the end, to load what comes next in any list. After one's own message, `cmds.scroll_to_end("page/talk")` goes to the end from anywhere.

## Side by side

```blood
v.grid("photos", s.photos.len(), bone.Grid { least: 110.0, aspect: 1.0, gap: 2.0 }, bone.Style { flex: 1.0 }) { mut v, i =>
    v.image("photo", s.photos[i].url, .Cover, bone.Style { flex: 1.0 })
}
```

As many stand side by side as fit, each at least 110 points wide. `columns: 3` gives a fixed number instead. Every line has the height `row`, or the one that `aspect` makes of the width: 1 for squares. Without both, a line is as tall as the tallest thing in it, and `guess` is about how tall that is. When the phone is turned, the grid is divided anew.

For photos that keep their shape, like a wall, `mosaic` puts each into the column that ends highest. It asks how tall a thing is at the width it gets:

```blood
v.mosaic("wall", s.photos.len(), bone.Grid { columns: 2, gap: 8.0 }, bone.Style { flex: 1.0 }, { i, wide => wide * s.photos[i].high / s.photos[i].wide }) { mut v, i =>
    v.image("photo", s.photos[i].url, .Cover, bone.Style { flex: 1.0 })
}
```

`grid_by` and `mosaic_by` take a key for each thing, like `list_by`. Only what is near the screen exists.

## Headings that stay

```blood
v.sections("people", s.counts, 56.0, 32.0, bone.Style { flex: 1.0 }, { mut v, part =>
    v.row("line", bone.Style { flex: 1.0, padding_x: 20.0, align: .Center, background: v.paper() }) { mut v => v.text("letter", s.letters[part], bone.HEADING) }
}, { mut v, part, i => v.text("name", s.name(part, i), bone.BODY) })
```

`s.counts` says how many rows each section has. 56 is about how tall a row is, 32 is how tall a heading is. The heading of the section that is read stays at the top until the next one pushes it away. Give it a background, because rows pass below it. With `sections_by` each row has a key. For `cmds.scroll_to_row` the headings count as rows.

## Swiped aside

```blood
v.list("mail", s.names.len(), 56.0, bone.Style { flex: 1.0 }) { mut v, i =>
    let delete = bone.RowAction<Msg> { label: "Delete", msg: .Delete(i), full: true, gone: true }
    let keep = bone.RowAction<Msg> { label: "Keep", msg: .Open(i), color: bone.rgb(0x2F6FDE) }
    v.swipe_row("row", bone.Style { flex: 1.0 }, [move delete], [move keep]) { mut v =>
        v.col("cell", bone.Style { flex: 1.0, justify: .Center, padding_x: 20.0, background: v.paper() }) { mut v => v.text("name", s.names[i], bone.BODY) }
    }
}
```

The first list of buttons is for the right side, the second for the left. With `full` a long swipe does it at once. `gone` says that the row is away afterwards.

## Put in order by the finger

```blood
v.sort_list("order", s.names.len(), 56.0, bone.Style { flex: 1.0 }, { from, to => .Moved(from, to) }) { mut v, i =>
    v.row("cell", bone.Style { flex: 1.0, padding_x: 20.0, align: .Center, background: v.paper() }) { mut v => v.text("name", s.names[i], bone.BODY) }
}
```

The person holds a row and moves it. Then you take it out of your list at `from` and put it in at `to`.

## Pull to refresh

```blood
v.refresh("pull", s.loading, RED, .Load) { mut v =>
    v.scroll("all", bone.Style { padding: 20.0 }) { mut v => v.text("first", "Pull me down", bone.BODY) }
}
```

It turns for as long as `s.loading` is true.
