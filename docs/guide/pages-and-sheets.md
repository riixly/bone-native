# Pages and sheets

Pages lie on top of each other in a `v.stack`. Which of them are there is in your state, as everything else:

```blood
v.stack("nav") { mut v =>
    v.screen("home", bone.Screen { title: "Letters", right: "New" }) { mut v =>
        v.on_right(.Sheet(true))
        v.button("open", "Open the first", .Open(0), bone.Style { padding: 20.0, color: RED })
    }
    if s.open is .Some(n) {
        v.screen("letter", bone.Screen { title: "Letter ${n + 1}" }) { mut v =>
            v.on_back(.Close)
            v.text("words", s.names[n], bone.Style { padding: 20.0, ..bone.BODY })
        }
    }
    if s.sheet {
        v.screen("new", bone.Screen { presentation: .Sheet, half: true }) { mut v =>
            v.on_back(.Sheet(false))
            v.text("title", "A new letter", bone.Style { padding: 24.0, ..bone.HEADING })
        }
    }
}
```

- The first page is always there. A second one slides in when your state says so.
- Every page above the first needs `v.on_back`. It is sent by the arrow, by swiping from the edge on the iPhone, by the back gesture on Android, and by a touch beside a sheet. Your `on` then takes the page away.
- `presentation` is `.Push` from the side, `.Modal` and `.FullScreen` from below, or `.Sheet`. A sheet is almost as tall as the screen, or half of it with `half: true`.
- `right` and `left` are words in the header. `v.on_right` and `v.on_left` hear them.
- `large_title: true` gives a tall header, `header: false` none.

## Drawings in the header

Call `v.bar_button` inside a `v.screen`, once for each button. `label` is what a screen reader says, and `off` switches the button off:

```blood
v.stack("nav") { mut v =>
    v.screen("home", bone.Screen { title: "Letters" }) { mut v =>
        v.bar_button("star", .Right, bone.BarButton { icon: STAR, label: "Star", off: s.names.is_empty() }, .Save)
        v.bar_button("edit", .Left, bone.BarButton { text: "Edit" }, .Ask)
    }
}
```

`STAR` is the path of an SVG drawing on a field of 24 by 24, and `lines: true` draws it as lines. Sheets have no header, so they show none of these.

## Sheets of other heights

```blood
v.screen("filter", bone.Screen { presentation: .Sheet, fit: true }) { mut v =>
    v.on_back(.Filter(false))
    v.col("inside", bone.Style { padding: 20.0, gap: 12.0 }) { mut v =>
        v.text("title", "Only new letters", v.letters(.Heading))
        v.push_button("ok", "Show them", .Main, .Filter(false), bone.Style {})
    }
}
```

`fit` makes a sheet as high as what is in it. Do not give the things in it `flex`, because there is no height to share. It keeps clear of the keyboard and of the edge of the phone by itself.

```blood
v.screen("places", bone.Screen { presentation: .Sheet, stops: [0.25, 0.6, 0.93], stop: s.stop, open_behind: true }) { mut v =>
    v.on_back(.Places(false))
    v.on_stop { n => .Stop(n) }
    v.text("title", "Near you", bone.Style { padding: 20.0, ..v.letters(.Heading) })
}
```

- `stops` are heights as parts of the screen. The person drags the sheet from one to the next, and below the lowest it closes. A list in the sheet scrolls first, so leave something above it to drag at.
- `v.on_stop` tells where it stands now, and another `stop` in your state sends it there. You need neither: without them it begins at the first and remembers the rest itself.
- `open_behind: true` darkens nothing, and the page behind can still be used, as with a map.
- `grabber: false` takes the small line at the top away.

## A search field in the header

```blood
v.screen("songs", bone.Screen { title: "Songs" }) { mut v =>
    v.header_search("find", s.find, bone.Search { placeholder: "Title or name" }) { move t => .Find(move t) }
    v.text("found", "Results for ${s.find}", v.letters(.Body))
}
```

It stands below the title and stays there while the page scrolls. Call it directly inside `v.screen`. Every key sends the whole text, and the cross sends "". Sheets have no header, so they have no place for it.

## The whole screen, and one direction

```blood
v.screen("photo", bone.Screen { header: false, background: bone.BLACK }) { mut v =>
    v.on_back(.Close)
    v.hide_status_bar()
    v.lock_direction(.Landscape)
}
```

Both count while this page is on top, and end with it. Before the first `v.stack` they are for the whole app. `Info.plist` must allow the direction under `UISupportedInterfaceOrientations`. An iPad and large Android screens leave the direction to the person.

### Light or dark signs at the top

```blood
v.status_bar(.Light)     // for a dark page. Also .Dark, and .Auto for the phone's theme
```

This is for the time and the battery, on both phones. Inside `v.screen` it counts while that page is on top. In a [screen inside another app](inside.md) on the iPhone, a navigation bar around it may decide instead.

## Links that open a page

A small table says which link belongs to which page, and which page lies below it:

```blood
let routes: Vec<bone.Route> = [
    bone.Route { page: "songs", path: "songs" }
    bone.Route { page: "song", path: "songs/#id", under: "songs" }
]
if bone.link_pages(news, routes) is .Some(pages) {
    s.open = .None
    for at in pages { if at.page == "song" { s.open = at.number("id") } }
}
```

`news` is what `v.on_news` hears. `myapp://songs/12` and `https://your.site/songs/12` both give the pages "songs" and "song", the lowest first. `#id` takes only a whole number and `:id` any one step. `at.text("from")` also finds what stands after the "?".

News that are no link give `.None`. A link that is broken or in no line of the table gives an empty list, so the app shows its first page. Anybody can write a link: look whether there is such a song, and delete nothing because of one. How an app gets links is in
[The phone's features](phone.md).

## A drawer from the side

```blood
v.drawer("menu", s.menu, bone.Drawer {}, .Menu(false)) { mut v =>
    v.list_row("home", bone.ListRow { title: "Home", icon: bone.ICON_HOME }, .Some(.Close), bone.Style {})
}
```

Call it after everything that it should cover. A press beside it, a push to the side and the way back all send `.Menu(false)`. Your own button opens it. `far: true` lets it come from the other side.

## Two pages beside each other

```blood
v.side_by_side("mail", bone.Split { empty: "No letter chosen" }, s.open is .Some(_), { mut v =>
    v.screen("letters", bone.Screen { title: "Letters" }) { mut v => v.text("list", "Your letters", v.letters(.Body)) }
}, { mut v =>
    v.screen("letter", bone.Screen { title: "Letter" }) { mut v =>
        v.on_back(.Close)
        v.text("text", "Dear reader", v.letters(.Body))
    }
})
```

From 700 points on both stand beside each other, with `empty` in the place of the second until something is chosen. On a narrower screen the second lies above the first, with the way back. `least` and `first` change the widths. Inside, `v.env.width` is the
width of that page. `v.is_beside(look)` tells which it is now, with the same `bone.Split`.

## From the right

With `v.rtl(v.env.rtl)` at the start of `draw`, pages come from the left, the swipe back on an iPhone begins at the right edge, a drawer comes from the right, and the buttons of `v.swipe_row` change sides.

## Phones that fold

`v.side_by_side` keeps clear of the fold by itself: open like a book, the phone shows one page left and one right of it. For a page that should use both halves there is `v.at_fold`:

    v.at_fold("player", { mut v => film(s, mut v) }, { mut v => buttons(s, mut v) })

While the phone stands half open on a table, the first part is above the fold and the second below it; open like a book they are left and right of it. On every other phone the second part is as high as it likes, at the bottom, and the first has the rest. It must reach from side to side and down to the end of its page.

`v.phone_fold()` tells where the fold is, in points from the corner of the screen, and whether the phone stands half open: `there`, `half`, `x`, `y`, `width`, `height`. `draw` runs again when that changes, and `v.on_fold({ f => .Folded(f) })` sends a message then. In a test, `t.fold(bone.Fold { there: true, half: true, y: 420.0, width: 393.0 })` folds the phone.

Android tells it through its window extensions, which most folding phones have. An iPhone tells it from iOS 27.1 on, and gives the app its whole inner screen only when it was built with Xcode 27.1 or later.

## The phone's own header

With `system: true` an iPhone draws the header itself: with glass from iOS 26 on, and with a soft blur before.

    v.screen("songs", bone.Screen { title: "Songs", large_title: true, system: true }) { mut v =>
        v.header_search("find", s.find, bone.Search {}) { move text => .Find { text } }
        v.bar_button("add", .Right, bone.BarButton { symbol: "plus", icon: PLUS, lines: true, label: "Add" }, .Add)
        v.list("rows", 60, 56.0, bone.Style { flex: 1.0 }) { mut v, i => v.text("t", "Song $i", bone.BODY) }
    }

A list or scroll page that is the first thing in the page goes on behind the header, and its inside begins below it. Anything else begins below the header, as always. Call `header_search` before the list. The buttons, the way back, the swipe from the edge and the search work as they do without it, and so do your tests. `symbol` is the name of one of [Apple's symbols](https://developer.apple.com/sf-symbols/); Android shows your drawing.

Android has no such header in the system, only in a library of Google's. There the header stays bone's and takes the colors that the person chose for the phone, from Android 12 on. They are in `v.env.yours` for your own use.

A sheet with `system: true` is a sheet of glass. For a button or a bar of your own that floats above a page, call `v.glass` first in its box:

    v.row("play", bone.Style { position: .Absolute, right: 20.0, bottom: 20.0, height: 56.0, padding_x: 22.0, radius: 28.0 }) { mut v =>
        v.glass(bone.GlassLook {})
        v.on_press(.Play)
        v.text("t", "Play", bone.BODY)
    }

Before iOS 26, and on Android from version 12 on, that is a blur. Older Androids get a plain color.
