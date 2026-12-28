# Internet

A request runs while `draw` asks for it:

```blood
if s.loading {
    v.fetch("get", bone.Request { url: "https://example.com/list", timeout: 20.0 }) { move r => .Loaded(r.why, r.status, r.body.clone()) }
}
```

```blood
.Load => { s.loading = true }
.Loaded(why, status, body) => {
    s.loading = false
    if why != .Nothing { s.name = "No answer. Is there internet?" } else if status != 200 { s.name = "The server said $status." } else { s.name = move body }
}
```

- `r.ok` is true when the server answered well. Without any answer `r.why` says why: `.Offline`, `.Timeout`, `.NoHost`, `.Refused`, `.Insecure`, `.BadAddress`, `.TooLarge` or `.Broken`.
- When `draw` leaves the request out, it is stopped. So a page that is closed asks for nothing more.
- For sending: `bone.Request { url: .., method: "POST", body: .., headers: [("Content-Type", "application/json")] }`.
- Put a text of the person into JSON with `bone.quoted(text)`. It adds the quotes.
- Never write a secret key into an app. Whoever has the app can read it.

## Is there internet?

```blood
v.on_net({ n => .Net(n) })
```

```blood
.Net(n) => s.said = if !n.online() { "No internet" } else if n.paid { "Mobile data" } else { "Internet" }
```

- The app hears it once after its start and whenever it changes. `cmds.net_look()` asks for it once more.
- `n.way` is `.None`, `.Wifi`, `.Mobile` or `.Other`. `n.paid` means that it costs something or has a limit, `n.saving` that the person has switched on saving data.
- It needs `<key>BoneOnline</key><true/>` in `Info.plist`. Nobody is asked anything.
- Internet does not mean that your server answers. Ask it anyway, and look at `r.why`.

Reading JSON: Blood's own library has `std.json`.

## A line that stays open

```blood
cmds.sock_open("chat", "wss://example.com/chat")
cmds.sock_send("chat", "hello")
```

What comes back is among the news of the phone:

```blood
v.on_news { move text => .News(move text) }
```

```blood
.News(text) => {
    if bone.read_sock(text) is .Some(n) {
        match n.what {
            .Text(words) => s.names.push(words.clone())
            .Failed(_) => { s.on = false }
            _ => {}
        }
    }
}
```

A line that broke is not opened again by itself, and the phone ends all lines when the app goes to sleep.

### Bytes, and opening it again

```blood
cmds.sock_open("chat", "wss://example.com/chat", bone.SockOptions { again: true })
cmds.sock_send_bytes("chat", [1, 2, 3])
```

```blood
v.on_sock_bytes({ move b => .Bytes(b) })
```

- With `again: true` a line that broke is opened again by itself: after about a second, then after longer and longer pauses up to a minute, each with some chance in it. When the app comes back in front it tries at once.
- The app hears `.Failed` each time it broke and `.Opened` each time it is there again. **What was sent in between is lost, and what the server said meanwhile too.** After `.Opened`, tell the server who you are and what you have already.
- It ends with `cmds.sock_close`, when the server ends it in order, and when the address or the certificate is wrong.
- `read_sock` says nothing about bytes; they come only through `on_sock_bytes`.

## Files, with progress

`v.fetch` is for texts. A photo or a large download is a transfer. It begins in `on` and goes on whatever the page shows:

```blood
cmds.transfer("photo", bone.Transfer { url: "https://example.com/photos", body: .Parts { list: [bone.TransferPart { name: "photo", file: s.name.clone() }] } })
cmds.transfer("map", bone.Transfer { url: "https://example.com/town.zip", into: "maps/town.zip" })
```

```blood
v.on_transfer { move news => .Transfer(move news) }
```

```blood
.Transfer(news) => match move news {
    .Moves { name, sent, of, got, whole } => { if of > 0 { s.level = sent.to_f32() / of.to_f32() } }
    .Done { name, reply } => { s.name = if reply.ok { "Sent" } else { "The server said ${reply.status}" } }
    .Failed { name, why } => { s.name = "No answer: ${why.word()}" }
    .NoFile { name, why } => { s.name = "The file is not there" }
}
```

- The body is `.Text`, `.Bytes`, `.File` for a whole file, or `.Parts` for a form. A photo that the person chose goes in by its link.
- With `into` the answer goes into a file, which is there only when all of it came. For names of files see [Saving](saving.md).
- `cmds.transfer_stop("photo")` stops it.
- When the person leaves the app for long, the phone may cut it off, and the app hears a failure. The next part is about those that go on.

### Going on without the app

A large download, such as the levels of a game, goes on when the person does something else, and also when the phone ends the app:

```blood
cmds.transfer("game", bone.Transfer { url: "https://example.com/levels.zip", into: "packs/levels.zip", background: true, wifi_only: true, title: "Level pack" })
```

The app needs `<key>BoneBackground</key><true/>` in its `Info.plist`. Without it the transfer runs only while the app does.

- The news are the same, in `v.on_transfer`. How one ended is told once. When the app was away, it hears that at its next start, so listen from the first page on. One that still runs is told as `.Moves` with zeros then.
- It waits for the internet. With `wifi_only: true` it also waits for Wi-Fi, or another network that costs nothing.
- A download that broke off goes on where it stopped, when the server allows it: it must send an `ETag` or `Last-Modified` and understand `Range`. Otherwise it begins anew. What is sent always begins anew.
- After a stop, asking for the same address with the same name, file and headers uses the half that is there.
- A file that is sent must stay as it is until the end.
- Something that is sent with `POST` is not sent a second time on Android when nobody knows whether it arrived. The iPhone may repeat it by itself, so let your server notice the same thing twice.

What the phones do differently:

- **iPhone:** iOS does the work and decides about the pace. There is no notification. **Swiping the app away stops all transfers.** The app hears `.Failed` at its next start.
- **Android:** a notification with a bar shows while it runs, with `title` or the name of the app. From Android 13 on the person must allow notifications to see it (`cmds.allow_ask(.Notifications)`), but it runs without that too. **A forced stop in the settings, or switching the phone off, ends the work** until the app is opened again; then it goes on. When the app is out of sight and something has to begin again, Android may give it only a few minutes at a time.
- On Android they go one after the other.

## New things while the app is closed

The phone can load something now and then, so that the app shows it as soon as it opens:

```blood
cmds.refresh_every("news", bone.Refresh { url: "https://example.com/news.json", into: "news.json", hours: 6.0 })
```

```blood
v.on_refresh({ move r => .Fresh(r) })
```

```blood
.Fresh(r) => cmds.file_read(r.file)
```

- It needs `<key>BoneRefresh</key><true/>` in `Info.plist`. Say it at each start, that does no harm. `cmds.refresh_stop("news")` ends it.
- **There is no promise that it runs, or when.** `hours` is the least time between two. The phone looks at the battery, the internet and how often the person opens the app. So ask for what is new when the app opens too.
- **Only the file is loaded. The code of your app does not run for it** when the phone has ended the app. It hears of the new file at its next start, once, also when it was loaded several times.
- There are about 20 seconds for all of them together on the iPhone, so load small things.
- iPhone: nothing runs after the person has swiped the app away, until it is opened again, nor when background refresh is off in the settings.
- Android: it goes on after the phone was switched off, and ends with a forced stop. Some makers of phones stop it earlier.
