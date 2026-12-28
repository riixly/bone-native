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

## Loading, fading, blur and GIFs

`v.picture` is `v.image` with more to say:

```blood
v.picture("photo", "https://example.com/harbour.jpg", bone.Picture { fade: 200.0, waiting: "asset:grey.png", failed: "asset:broken.png" }, bone.Style { height: 200.0 })
v.on_picture { ok => .Photo(ok) }
v.picture("behind", "https://example.com/harbour.jpg", bone.Picture { blur: 20.0 }, bone.Style { height: 200.0 })
v.picture("party", "asset:party.gif", bone.Picture { moving: true }, bone.Style { width: 80.0, height: 80.0 })
```

- `waiting` shows until the picture is there, and `failed` when it does not come. Both are pictures of the app.
- `fade` is a time in thousandths of a second. A picture that is still in memory is there at once and does not fade.
- `v.on_picture` belongs right behind its picture and sends one message for each address: true when it is there, false when it does not come.
- `blur` is in points.
- A GIF stands still without `moving`. With it, it repeats, rests while nobody can see it, and stays still for people who asked their phone for less motion. A GIF from an address moves only when its server allows
  the phone to keep it (no `Cache-Control: no-store`), and a blurred one never does.
- On Android a stand-in goes at once when the picture begins to fade in. An iPhone fades from one to the other.

## An icon that is a picture

```blood
v.picture_icon("star", "asset:star.png", 24.0, bone.rgb(0xE5484D))
```

Only the shape of the picture counts, so one white or black file does for every color. The same is `tint` in `bone.Picture`.

## Other colors

```blood
v.picture("old", "asset:photo.png", bone.Picture { filter: bone.Filter { color: 0.0 } }, bone.Style { height: 80.0 })
```

`color` 0 makes it grey and 2 stronger, `contrast` 1 leaves it as it is, and `light` goes from -1, which is black, to 1, which is white.

## Loading ahead

```blood
v.pictures_ahead([("https://example.com/8.jpg", 120.0, 80.0), ("https://example.com/9.jpg", 120.0, 80.0)])
```

These pictures are loaded for the width and height that they will have, and are there at once when they are shown. In `on` it is `cmds.picture_ahead(url, 120.0, 80.0)`. A few screens ahead are enough: when the memory for pictures is full, the oldest go first.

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

Subtitles and a small window belong to the film just before them:

```blood
v.video_words(bone.VideoWords { on: s.words, link: "asset:film.vtt" })
v.video_small { on => .Said(if on { "small window" } else { "film is back" }) }
```

- `link` is a WebVTT file of the assets or of the app's files. Text that came from the internet goes into `text`. With neither, the film's own subtitles in `language` show. The iPhone has those of
  every film and stream, Android only plain timed text in an MP4.
- `v.video_small` needs `<key>BoneSmallVideo</key><true/>` in `Info.plist`. `cmds.video_small("page/film", true)` begins it. On the iPhone the command is for films with `bare: true`: the phone's
  own controls have a button for it, which an app cannot press. On Android the whole app becomes the small window, with only the film in it, and our subtitles show there too. On the iPhone
  they do not.

## A canvas to draw on

`v.sketch` is an empty area that you draw on yourself: for a chart, a gauge, a signature. The phone draws it, and only again when something in it or its size changed.

```blood
v.sketch("chart", "Sales rise over five months", bone.Style { height: 170.0 }) { mut c =>
    c.stroke(bone.soft_trace(line), BLUE, bone.SketchLine { width: 3.0 })
    c.circle(120.0, 60.0, 6.0, .Plain(RED))
    c.text(c.width / 2.0, 22.0, "Sales", bone.Style { font_size: 15.0, text_align: .Center })
}
```

- The text after the key is what a screen reader says. Say what the drawing shows. For one that means nothing give `""`.
- `c.width` and `c.height` are the size that the canvas got from the page. All numbers are points from the upper left corner.
- `c.line`, `c.stroke`, `c.fill`, `c.fill_holes`, `c.circle`, `c.box`, `c.text` and `c.image("asset:star.png", ..)` draw. Shapes come from `bone.trace`, `bone.soft_trace`,
  `bone.round_path`, `bone.box_path`, or a `bone.Trace` with `move_to`, `line_to`, `curve_to` and `close`.
- A filling is `.Plain(color)`, `.Down(a, b)`, `.Across(a, b)`, `.Line { .. }` or `.Round { .. }`.
- `c.clip(path) { mut c => .. }` shows what is inside only within the shape. `c.moved(bone.SketchMove { x, y, turn, scale, opacity }) { mut c => .. }` moves, turns and fades all of it as one.
- `v.sketch_with(.., draw, more)` has a second block for gestures on the canvas.

In your tests `t.size("page/chart", 320.0, 170.0)` tells how large the canvas is, and `t.drawn("page/chart")` lists what is on it.

## Shaders

A shader is a small program that says the color of every dot. `v.shade` fills an area with one, and with `runs: true` the phone draws it again for every frame without asking the app.

```blood
v.shade("waves", "", bone.Shader {
    code: "float w = sin(at.x / 24.0 + time * 2.0) * 0.5 + 0.5; return float4(0.1, w * n[0], 0.9, 1.0);"
    numbers: [0.6], runs: true, instead: BLUE
}, bone.Style { height: 100.0, radius: 12.0 })
```

- The code knows `at` (the dot, in points), `size`, `time` in seconds, and your numbers `n[0]` to `n[7]`. It returns red, green, blue and how solid, each from 0 to 1.
- The iPhone reads it as Metal, Android from version 13 as AGSL. Where the two differ, give Android its own text in `android`.
- An older Android shows the color `instead`. So does every phone when the code has a mistake, and then the phone's log says which.
- `v.shade_with(.., body)` puts views in front of it. When the person wants less motion, it stands still.

