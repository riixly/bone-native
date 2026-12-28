# Saving

Both phones copy what an app keeps into the person's own backup, at Google or in iCloud, unless the app says no. An app about health or money may want to, with `BoneNoBackup`: see [below](#no-backup).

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

## Files of the app's own

```blood
cmds.file_write("notes/today.txt", s.name)
cmds.file_read("notes/today.txt")
cmds.share_file("notes/today.txt", "Today.txt")
```

```blood
v.on_files { move news => .File(move news) }
```

```blood
.File(news) => match move news {
    .Text { name, text } => { s.name = move text }
    .Failed { did, name, why } => { s.name = "$name could not be used" }
    _ => {}
}
```

There are also `file_add`, `file_list`, `file_look`, `file_delete`, `file_rename` and `file_copy`, and `file_read_bytes` for what is not text. The work does not hold up the screen, and the answers come in the order in which you asked.
Files stay until the app deletes them. A name from `bone.temp_file("map.png")` is for what the phone may throw away when it needs room.

## A database

For many entries that you search or sort. It is SQLite, which both phones have.

```blood
cmds.db_open("notes", ["create table note (id integer primary key, text text not null)"])
cmds.db_run("notes", "add", "insert into note (text) values (?)", [.Text(s.name.clone())])
cmds.db_query("notes", "all", "select id, text from note order by id limit 200", [])
```

```blood
v.on_db { move news => .Db(move news) }
```

```blood
.Db(news) => match move news {
    .Rows { name, tag, rows } => {
        s.names = []
        for i in 0..rows.len() { s.names.push(rows.text(i, "text")) }
    }
    .Failed { name, tag, why, text } => cmds.log(text)
    _ => {}
}
```

- The list in `db_open` leads from an empty database to the present one. For a new version of the app add a step at the end, and never change one that people have.
- Values always stand for a `?`. Never write what a person typed into the statement itself.
- The second word, such as `"all"`, comes back as `tag`, so you know the answer again.
- `cmds.db_all` does several changes, all of them or none.

## Hashes and encryption

```blood
let sum = bone.sha256_hex("abc")
let sign = bone.hmac_sha256("key", "data")
```

`bone.same_bytes(a, b)` compares two of them without telling anybody how far they were the same.

To lock something so that only somebody with the key can read it, ask the phone for a key once, and keep it with `cmds.keep_secret`:

```blood
cmds.random("key", 32)
```

```blood
v.on_random({ move r => .Random(r) })
v.on_sealed({ move x => .Sealed(x) })
```

```blood
.Random(r) => cmds.seal("note", r.bytes, "for nobody else")
```

`x.sealed` can go into a file or to a server. `bone.open_sealed(key, x.sealed)` gives the bytes back, or `.None` when the key is another one or anything was changed.

- **A key has 32 random bytes. A password is not a key**, also not its SHA-256: those are guessed quickly. With a key of another length `x.sealed` comes empty.
- Whoever loses the key loses what was locked with it. Nobody can bring it back.
- `seal` and `open_sealed` take a last text `about`. It is not stored, and must be the same both times. With the name of the person in it, nobody can put a note of one into the place of another.
- It is AES-256-GCM: 12 bytes nonce, the locked bytes, 16 bytes for noticing changes. The nonce is fresh each time and comes from the phone.
- Everything is in memory meanwhile, so use it for some megabytes at most.
- An app with encryption may have to answer a question about it in the stores.

## No backup

```xml
<key>BoneNoBackup</key><true/>
```

in `Info.plist` keeps what the app saves out of Android's backup and out of iCloud's. After a new installation or on a new phone the app then begins empty, so say so to the person, or keep the data on a server of yours.

- Android may still copy the data straight from the old phone to a new one, when the person sets that up.
- On the iPhone the app marks its folders for files, databases and settings. For files and databases that is Apple's documented way. Apple promises nothing for the settings, where `cmds.save` writes, so put what must never leave the phone into a file.
- Secrets of `cmds.keep_secret` need none of this: another phone cannot read them.

Nobody has tried this with a real backup yet.
