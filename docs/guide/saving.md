# Saving

## A text under a name

```blood
cmds.save("name", s.name)
```

```blood
v.call("load", "storage", "get", "[\"name\"]") { move r => .Name(r.body.clone()) }
```

It stays on the phone until the app is removed. The answer comes once, when `draw` first has the call. It is an empty text when nothing was saved. [The first lesson](first-app.md) saves a whole list like this.

## Open where it was

The phone may end an app that is out of sight. This brings back the page, the tab and a half written text:

```blood
v.keep_state("letters 1", s, to_text, from_text)
```

`to_text` makes a text of the state, `from_text` a message of that text. Change the name `letters 1` when the form of the text changes. [`examples/reach`](../../examples/reach/app.blood) shows all of it. What must never be lost belongs into
`cmds.save`.

## Secrets

Passwords and tokens go into the phone's safe store:

```blood
cmds.keep_secret("token", s.name)
```

```blood
v.secret("token", "token") { move found => .Secret(move found) }
```

`found` is `.Found { text }`, `.Empty`, `.Shut` or `.Failed`. With `cmds.keep_secret("token", s.name, true)` only a face, a finger or the PIN gets it out again, with `v.locked_secret`. That needs `BoneFace`, see
[The phone's features](phone.md). `cmds.forget_secret("token")` throws it away.

## Files

```blood
cmds.keep_text("notes.txt", s.name)
cmds.export_text("Notes.txt", s.name)
cmds.pick_file(["txt", "csv"])
```

`keep_text` writes into the app's own folder, `export_text` asks the person where to put a file, and `pick_file` lets them choose one. The answers are news, which `bone.read_pick` reads.

<!-- new: after joining -->
A database for many entries: see the board of the part `data` until this page has it.
