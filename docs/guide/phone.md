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
| `BoneMail` | on the iPhone, mails and messages inside the app | |
| `BoneReview` | on the iPhone, Apple's question for a review | |
| `BoneSave` | saving pictures and films to the phone's library | `NSPhotoLibraryAddUsageDescription` |
| `BonePhotos` | reading the whole library | `NSPhotoLibraryUsageDescription` |
| `BoneAddress` | on the iPhone, addresses and their places | |
| `BoneScreenshots` | on Android, news of screenshots | |
| `BoneTrack` | Apple's question about tracking | `NSUserTrackingUsageDescription` |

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

## Cutting, turning and saving photos

```blood
cmds.photo_edit(bone.PhotoEdit { file: "file:picked/1.jpg", most: 1600, turn: 90, cut: bone.PhotoCut { x: 0.1, y: 0.1, width: 0.8, height: 0.8 } })
cmds.save_photo("file:picked/1.jpg")
```

```blood
v.on_photo({ move p => .Photo(move p) })
```

```blood
.Photo(p) => {
    match move p {
        .Edited { file, to, wide, high } => s.photo = to
        .Saved { file } => s.said = "Saved."
        .Denied => s.said = "Not allowed."
        _ => {}
    }
}
```

- A photo is put upright first, then cut, turned and mirrored. `most` is the longest side in dots. `form: .Png` keeps what can be seen through, `quality` is for JPEG.
- The work is done off the main thread. The new file has nothing in it of what the camera noted. With `keep_place` the place stays in a JPEG.
- Without `to` the result is in a file that the phone may delete later.
- `save_photo` and `save_film` need `BoneSave`. The iPhone asks for a permission that only lets the app add. Android asks nobody from Android 10 on.
- `cmds.photo_list(0, 60)` and `cmds.photo_get(id, 400)` read the library itself. They need `BonePhotos` and the permission for it, for which both stores want a good reason. `pick_photos` needs neither.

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

## Mail, messages, paper and reviews

```blood
cmds.write_mail(bone.Mail { to: ["help@example.com"], subject: "A question", text: s.typed.clone() })
cmds.write_sms(["+4912345"], "Hello")
cmds.print_text("Notes", s.typed)
cmds.print_picture("Photo", "file:picked/1.jpg")
cmds.print_pdf("Bill", "bill.pdf")
cmds.ask_review()
cmds.open_store("1234567")
```

```blood
v.on_out({ move o => .Out(move o) })
```

- The pages are filled in, and the person sends or prints. So none of this needs a permission.
- `o.what` is `.Mail`, `.Sms`, `.Print` or `.Review`. `o.how` is `.Sent`, `.Saved` or `.Cancelled` on the iPhone; Android tells only `.Opened`, that the page is there. `.Missing` means that the phone or the `Info.plist` lacks something.
- Without `BoneMail` a mail opens in the person's mail app, and a message is `.Missing` on the iPhone.
- `ask_review` shows Apple's question, when Apple thinks it is time. Call it after something went well, not from a button. On Android it opens the app's page in the store, because Google's question needs a library that is not built in. So there it belongs behind a button: ask `v.env.platform`.

## Links that open the app

An app that is opened by links lists its own scheme under `CFBundleURLTypes`. `bone.read_link(text)` then has `path` and `questions`.

## The menu on the app's icon

A long press on the icon opens a menu. Entries that never change stand in `Info.plist` and are there before the app was ever opened:

```xml
<key>BoneIconMenu</key><array>
  <dict><key>id</key><string>new</string><key>title</key><string>New note</string><key>symbol</key><string>square.and.pencil</string></dict>
</array>
```

`cmds.icon_menu` sets those that change. `v.on_icon_menu` hears which one was chosen, also when that started the app:

```blood
cmds.icon_menu([bone.IconEntry { id: "last", title: "Last note", detail: "Shopping", symbol: "clock" }])

v.on_icon_menu { id => .Said("icon menu: $id") }
```

`symbol` is one of the iPhone's own drawings. For Android give `picture: "asset:clock.png"`.

## What other apps share

```xml
<key>BoneReceive</key><array><string>text</string><string>link</string><string>image</string><string>file</string></array>
```

With this the app stands in the share sheet of other apps, and `v.on_shared` gets what the person sent:

```blood
v.on_shared { move it => .Got(move it) }
```

`it.text` and `it.link` are words, and `it.files` are copies in the app's own folder, as from `cmds.pick_file`.

**On the iPhone only pictures and files arrive by themselves,** from apps that offer "open in". For texts and links, and for all other apps, iOS wants a share extension, a second program beside
the app. The kit [receive](../../kits/receive/README.md) brings one:

    bone add ../bone-native/kits/receive

Your code stays as it is. The person sees a small sheet that saves what is shared, and your app hears of it in `v.on_shared` when it is opened next. Apple does not let that sheet open the app.

## Dragging from app to app

```blood
v.col("out", bone.Style { height: 50.0 }) { mut v => v.drags(bone.DragOut { text: "Hello from the box" }) }
v.col("in", bone.Style { height: 70.0 }) { mut v =>
    v.on_drop { move it => .Got(move it) }
    v.on_drop_over { on => .Drop(on) }
}
```

A long press begins to drag. `v.drags` takes a text, a link or a `file` of the app. `v.on_drop` gets the same as `v.on_shared`, on both phones with all four kinds. On Android `v.drags` takes the
place of `v.on_long_press` and `v.hold_menu` on the same view.

In your tests: `t.icon_menu("new")`, `t.shared(bone.Shared { text: "Hi" })` and `t.drop_on("page/in", bone.Shared { text: "Hi" })`.

## Web pages and maps

```blood
v.web("help", "https://example.com/help", bone.WebLook {}, bone.Style { flex: 1.0 }) { move news => .Web(move news) }
v.map("town", bone.MapLook { lat: 48.8584, lon: 2.2945, zoom: 14.0 }, bone.Style { flex: 1.0 }) { move news => .Map(move news) }
```

A map can show more than pins and lines:

```blood
v.map("town", bone.MapLook {
    lat: 48.862, lon: 2.31, zoom: 11.5, pins, join_pins: true
    areas: [bone.MapArea { points: corners }]
    circles: [bone.MapCircle { lat: 48.8584, lon: 2.2945, meters: 900.0 }]
}, bone.Style { height: 300.0 }) { move news => .Map(move news) }
v.on_map_part { p => .Part(p) }
```

- `bone.MapPin { .., picture: "asset:shop.png", size: 44.0 }` shows a picture of yours. The middle of its lower edge stands on the place.
- `join_pins: true` draws pins that are close together as one with their number. A tap on it brings the map nearer. The iPhone joins pins that would touch, Android those in the same square of the
  map, so the two do not join quite the same ones.
- `cmds.map_fit("page/town")` moves the map so that all pins are seen, `cmds.map_fit_spots(path, spots)` does it for places of your own, and `cmds.map_go` goes to one place.
- `v.on_map_part`, just after its map, tells the edges of the part that is seen: once at the beginning, and whenever the map stands still somewhere else.

## The screen

`cmds.keep_awake(true)` keeps it on, `cmds.dim(0.1)` makes it dark, and `cmds.dim(-1.0)` gives back what the person had.

## The battery and the phone

```blood
cmds.device_facts()
cmds.battery_follow(true)
cmds.brightness_now()
```

```blood
v.on_device({ move d => .Device(move d) })
```

```blood
.Device(d) => {
    match move d {
        .Facts { facts } => s.said = "${facts.model}, ${facts.system} ${facts.version}"
        .Power { battery } => s.battery = battery
        .Brightness { level } => s.said = "$level"
    }
}
```

- `battery.level` goes from 0 to 1 and is below 0 when the phone does not know it. `plugged` and `saving` say whether it hangs on power and whether the person saves power. `cmds.battery_now()` asks once.
- `facts` also has the app's version, its number and its id. There is nothing in it that tells one person from another.

## Addresses

```blood
cmds.find_address("office", "Alexanderplatz 1, Berlin")
cmds.address_at("here", 52.5219, 13.4132)
```

```blood
v.on_address({ move a => .Address(move a) })
```

`.Found { id, list }` has the places with `lat`, `lon`, `street`, `number`, `postcode`, `city`, `state` and `country`; the list is empty when nobody knows the address. `.Failed` means no internet or too many questions. No permission is needed, but the text goes to Apple or Google. The iPhone needs `BoneAddress`. An Android phone without Google's services may say `.Missing`.

## Screenshots

```blood
if s.secret { v.hide_page() }
v.on_screenshot({ n => .Shot(n) })
```

```blood
cmds.watch_screenshots(true)
```

- As long as `draw` calls `v.hide_page()`, the app is covered in recordings and in the app switcher.
- Android makes screenshots black as well. **The iPhone does not:** Apple gives apps no way to stop a screenshot, only news after it was taken.
- `.Taken` comes on every iPhone, on Android from 14 on. `.Recorded { on }` comes on Android from 15 on. Android needs `BoneScreenshots` for both.

## Apple's question about tracking

```blood
cmds.track_ask()
```

```blood
v.on_track({ may => .Track(may) })
```

Only an app that joins what it knows with data of other companies for advertising, or passes it on, must ask this. It needs `BoneTrack` and `NSUserTrackingUsageDescription`. Ask while the app is in front, and not in its first moment. The answer is `.Yes`, `.No`, `.Ask`, `.Barred` or `.Missing`, and `.Unknown` on Android, which has no such question.

## Purchases

```blood
cmds.shop_open([bone.Ware { id: "pro" }])
cmds.buy("pro")
```

`bone.read_shop(text)` gives `.Products` with the prices of the person's country, `.Bought`, `.Owned` and more. After `.Bought`, give the person what they paid for, then call `cmds.delivered(purchase.id)`. Apple wants a button for `cmds.shop_restore()`.

## Add-ons

What Bone Native does not have can come from an add-on. `bone add ../brightness` or `bone add github:owner/repo@v1.0.0` puts one into the app: it shows what it brings, and asks first. `bone addons` lists them, `bone remove` takes one out, and
`bone new-addon` begins one of your own.

```blood
cmds.ask_addon("brightness.set", "[0.8]")
```

```blood
v.on_addon("brightness.set") { move r => .Addon(move r) }
v.ask_addon("light", "brightness.get", "[]") { move r => .Addon(move r) }
```

`r.ok` says whether it worked, `r.why` why not, and `r.numbers()` or `r.texts()` read a list. In your app an add-on can do whatever the app can, so read it before you add it.

Some add-ons we make ourselves. They are called [kits](../../kits/README.md): contacts, calendar, motion, speech, widgets, what other apps share on the iPhone, Bluetooth, places while the app is closed, tags, Siri, health data, and a proof that the app is genuine. A kit has functions and types of its own:

```blood
contacts.pick(mut cmds, .Phone)                                    // in `on`
contacts.on_picked(mut v) { move one => .Picked(move one) }        // in `draw`
```

## Signing in

```blood
cmds.sign_in("google", bone.google("YOUR-IPHONE-ID.apps.googleusercontent.com", "YOUR-ANDROID-ID.apps.googleusercontent.com"))
```

```blood
.News(text) => {
    if bone.read_sign(text) is .Some(news) {
        match news {
            .Done(who) => { s.name = who.name.clone() }
            .Failed { name, why } => cmds.log(why)
            _ => {}
        }
    }
}
```

```blood
v.sign_token("token", "google") { move found => .Token(move found) }
```

- `bone.SignSetup` describes any other server that speaks OAuth. The page opens in the phone's browser, so the app never sees a password.
- `v.sign_token` gives `.Ready { text }` with a fresh token for the next request, `.Out` or `.Failed`. Ask for it each time and do not keep it.
- `cmds.sign_apple("apple")` signs in with Apple. It needs `BoneApple` in `Info.plist` and "Sign in with Apple" at the App ID. On Android Apple has only a web page, which needs a server of yours.
- On Android the scheme of the way back must be in `CFBundleURLTypes`, and Google wants "Custom URI scheme" switched on for the id.
- Never put a client secret into an app. Let your server check an ID token before it believes it.

## What the person allows

```blood
v.on_allow({ move a => .May(a) })
```

```blood
cmds.allow_look(.Camera)          // only looks, asks nobody
cmds.allow_ask(.Location)         // asks the person, if that is still possible
cmds.open_settings()              // the app's page in the phone's settings
```

`a.what` is `.Camera`, `.Location` or `.Notifications`, and `a.may` is `.Yes`, `.Partly`, `.Ask`, `.No` or `.Missing`. After `.No` the phone does not ask again, so offer the settings.

Choosing photos needs no permission, because the phone's own page does it.

## Views that bone does not have

`v.own_view` puts a view of the phone into your layout that an add-on made, one of others or one that you keep in your app:

    v.own_view("many", "counter.stepper", "[${s.many},0,10]", bone.Style {}) { move n => .Counted(n) }

The first text is the key, the second the add-on and its view, the third the values. When these change, the same view gets the new ones. `n` is what the view says, or why there is none. How such an add-on is made, in Blood or in Swift and Java, is in [examples/addons](../../examples/addons/README.md).
