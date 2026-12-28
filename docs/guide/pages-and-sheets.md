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
