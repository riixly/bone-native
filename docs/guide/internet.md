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

<!-- new: after joining -->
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
- When the person leaves the app for long, the phone may cut it off, and the app hears a failure.
