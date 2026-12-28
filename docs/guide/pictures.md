# Pictures

```blood
v.image("photo", "https://example.com/harbour.jpg", .Cover, bone.Style { height: 200.0, radius: 16.0 })
v.image("logo", "asset:logo.png", .Contain, bone.Style { width: 80.0, height: 80.0 })
```

- `asset:logo.png` is the file `logo.png` in the folder `assets` of the app. A picture with an address is loaded, made as large as it is shown, and kept for a while.
- `.Cover` fills the box and cuts off the rest, `.Contain` shows all of it, `.Stretch` distorts it, `.Center` keeps its size.
- A picture needs a size: `height`, or `width` and `height`, or `flex`.
- The background of the style shows until the picture is there.

A photo that the person chose or took is shown by its link, see [The phone's features](phone.md).

## Drawings

```blood
v.svg("mark", bone.Svg { width: 48.0, height: 48.0, vb_width: 24.0, vb_height: 24.0, color: v.ink() }, bone.Style {}) { v =>
    v.path("line", "M4 12l5 5L20 6", bone.Shape { fill: .None, stroke: .Current, stroke_width: 2.0, stroke_cap: .Round })
    v.circle("dot", 20.0, 20.0, 2.0, bone.Shape { fill: .Solid(RED) })
}
```

`vb_width` and `vb_height` are the last two numbers of the `viewBox` in an SVG file, and the text of a path is its `d`. There are also `v.rect`, `v.line` and `v.svg_group`. For one path on a field of 24 by 24,
`v.small_icon("home", HOME, 24.0, RED, false)` is shorter.

## Films

```blood
v.video("film", "asset:film.mp4", bone.VideoLook { loops: true, quiet: true }, bone.Style { height: 200.0 }) { move news => .Film(move news) }
```

It needs `<key>BoneVideo</key><true/>` in `Info.plist`.
