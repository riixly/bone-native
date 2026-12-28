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

<!-- new: after joining -->
## Drawings in the header

`v.bar_button` puts a drawing into the header, and more than one if you like. `label` is what a screen reader says, and `off` switches it off:

```blood
v.bar_button("share", .Right, .Share, icon: SHARE, lines: true, label: "Share", off: s.names.len() == 0)
```

`SHARE` is the path of an SVG drawing on a field of 24 by 24.
