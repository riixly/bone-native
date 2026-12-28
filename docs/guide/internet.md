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
Sending files, following a download and more: see the board of the part `data` until this page has them.
