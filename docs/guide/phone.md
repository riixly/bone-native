# The phone's features

Most of these answer with news: one text for `v.on_news`, which a function such as `bone.read_pick` turns into something to match. It gives `.None` for news of another kind.

```blood
v.on_news { move text => .News(move text) }
```

What needs a permission or a library is switched on in `Info.plist`, so an app without it stays small and asks for nothing. The full list is in the [README](../../README.md#your-own-app).

| Key | For | Also needed |
|---|---|---|
| `BoneCamera` | camera, and photos on the iPhone | `NSCameraUsageDescription`, for films `NSMicrophoneUsageDescription` |
| `BoneLocation` | where the phone is | `NSLocationWhenInUseUsageDescription` |
| `BoneFace` | face, finger or PIN | `NSFaceIDUsageDescription` |
| `BoneWeb`, `BoneMaps`, `BoneVideo` | web pages, maps, films | |
| `BoneShop` | purchases | your products in the stores |

The long names are Apple's. Their text tells the person why you ask.

## Photos and the camera

```blood
cmds.pick_photos(5)
cmds.take_photo()
```

```blood
.News(text) => {
    if bone.read_pick(text) is .Some(picked) {
        match picked {
            .Photos { files } => { for f in files { s.names.push(f.link.clone()) } }
            .Taken { file } => s.names.push(file.link.clone())
            .Denied => { s.name = "The camera is switched off for this app." }
            _ => {}
        }
    }
}
```

`v.image` shows a link like that. `v.camera` is the live picture of the camera.

## Where the phone is

```blood
cmds.where_now()
```

`bone.read_place(text)` has `latitude`, `longitude` and `accuracy`, `bone.read_place_trouble(text)` says why there is none. `cmds.where_follow(50.0)` tells again after every 50 metres, until `cmds.where_stop()`.

## Face, finger or PIN

```blood
cmds.unlock("Open your diary")
```

`bone.read_unlock(text)` gives `.Yes`, `.No`, `.Cancelled`, `.Unset` or `.Missing`.

## Sharing, links, the clipboard

```blood
cmds.share("A walk along the harbour")
cmds.open_url("https://example.com")
cmds.copy_text("4 km")
```

An app that is opened by links lists its own scheme under `CFBundleURLTypes`. `bone.read_link(text)` then has `path` and `questions`.

## Web pages and maps

```blood
v.web("help", "https://example.com/help", bone.WebLook {}, bone.Style { flex: 1.0 }) { move news => .Web(move news) }
v.map("town", bone.MapLook { lat: 48.8584, lon: 2.2945, zoom: 14.0 }, bone.Style { flex: 1.0 }) { move news => .Map(move news) }
```

## The screen

`cmds.keep_awake(true)` keeps it on, `cmds.dim(0.1)` makes it dark, and `cmds.dim(-1.0)` gives back what the person had.

## Purchases

```blood
cmds.shop_open([bone.Ware { id: "pro" }])
cmds.buy("pro")
```

`bone.read_shop(text)` gives `.Products` with the prices of the person's country, `.Bought`, `.Owned` and more. After `.Bought`, give the person what they paid for, then call `cmds.delivered(purchase.id)`. Apple wants a button for `cmds.shop_restore()`.

<!-- new: after joining -->
## Add-ons

What Bone Native does not have can come from an add-on. `bone add` takes a folder or `github:owner/repo@tag`, `bone addons` lists them, `bone remove` takes one out, and `bone new-addon` begins your own.

```blood
v.ask_addon("light", "brightness.get", "[]") { move r => .Bright(move r) }
cmds.ask_addon("brightness.set", "[0.5]")
```
