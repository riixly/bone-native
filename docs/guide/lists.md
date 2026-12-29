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

70 is only a guess how tall a row is. It helps the scroll bar until a row was seen. How to go to a row is [below](#going-to-a-place).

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

## Sideways

```blood
v.row_list("albums", s.albums.len(), 140.0, bone.Style { height: 180.0, gap: 12.0, padding_x: 16.0 }) { mut v, i =>
    v.text("name", s.albums[i].name, bone.BODY)
}
```

Each row is 140 points wide, and only those near the screen exist. The list needs a height, from its style or from what is around it. `row_list_by` takes a key for each row.

## Pages that are swiped

```blood
v.pages("viewer", s.photos.len(), s.page, bone.Style { flex: 1.0 }, { i => .Page(i) }) { mut v, i =>
    v.image("photo", s.photos[i].url, .Contain, bone.Style { flex: 1.0 })
}
```

One page fills the box. `s.page` is the page to show. When the person swipes, `.Page(i)` comes, and `on` sets `s.page = i`. Set it yourself, and the page glides there. Only the page that is seen and its neighbours exist. Make a photo in it larger with [`v.zoom`](gestures.md#zoom).

In a test, `t.swipe_to_page("page/viewer", 2)` is such a swipe.

## Where it is scrolled

These stand right after a list, or after any `scroll` or `strip`, and are about it:

```blood
v.scroll("text", bone.Style { flex: 1.0 }) { mut v => v.text("words", s.text, bone.BODY) }
v.on_scroll(100.0, { p => .Scrolled(p.y) })
```

`on_scroll` tells the place at most every 100 milliseconds, and once more when the page lies still. Each message draws the app anew, so do not ask for more than you need. `v.on_rows({ first, last => .Seen(first, last) })` tells which rows of a list are seen, when that changes; `last` is the one after the last. `v.rows_ahead(10)` gives the first and last of the ten rows that come next, to load their pictures with `v.pictures_ahead`.

## Going to a place

```blood
cmds.scroll_to_row("page/chat", 200)
cmds.glide_to_row("page/photos", 40)
cmds.scroll_to_end("page/chat")
cmds.scroll_to("page/text", 0.0)
cmds.scroll_at_once("page/text", 0.0)
cmds.scroll_across("page/days", 180.0, true)
```

`scroll_to_row` and `scroll_to_end` show a row at once, `glide_to_row` and `glide_to_end` glide. A row more than four screens away is shown at once anyway. They know every list, and in a grid the things. The others go to a place in points: `scroll_to` glides, `scroll_at_once` does not, and `scroll_across` is for strips and sideways lists, gliding when the last word is `true`.

## Headers that shrink or fade

```blood
v.col("news", bone.Style { flex: 1.0 }) { mut v =>
    v.scroll("text", bone.Style { flex: 1.0, padding_top: 160.0 }) { mut v => v.text("words", s.text, bone.BODY) }
    v.shrink_header("header", "page/news/text", 160.0, 56.0, bone.Style { background: v.paper(), justify: .End }) { mut v =>
        v.col("big", bone.Style {}) { mut v =>
            v.with_scroll("page/news/text", [bone.ScrollMove { part: .Opacity, from: 0.0, to: 80.0, start: 1.0, end: 0.0 }])
            v.text("title", "News", bone.HEADING)
        }
    }
}
```

The header is 160 points tall and shrinks to 56 while the page at the path scrolls. It lies over the page, so the page begins with as much space, and the header is drawn after it. It moves up as a whole: what should remain stands at its lower end.

`with_scroll` lets any view follow a page: while that goes from `from` to `to`, its `Opacity`, `MoveX`, `MoveY`, `Scale` or `Rotate` goes from `start` to `end`. The phone does it by itself, without drawing the app anew.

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
