# Updates without a store

An app can bring its own code up to date: it asks your server, checks the signature, and starts anew into the new version.

```blood
v.updates("update", bone.Updates { now: true, wait: 3.0 }) { move u => .Asked(u.what) }
```

The answer is `.Nothing`, `.Ready`, `.Late` or `.Failed`. With `now` the app starts into an update at once. Without it, the update waits for the next start, or for `cmds.use_update()`.

```sh
bone update keys                                          # once: makes your keys, and says what belongs into Info.plist
bone update publish ../updates --note "Larger buttons"    # builds, signs, and puts it into a folder
```

Any web server with https that shows this folder will do. Its address is `BoneUpdateURL`.

- The private key stays in `~/.bone/keys`. Whoever has it can put code into your app on every phone, and without it you can publish no more updates. Keep a copy in a safe place.
- An update cannot bring new pictures or fonts of the app's folder, another calculated sound, a permission, or a part of Bone Native that the installed app does not use.
- An update that breaks twice at the start ends by itself, and the last good one runs again.
- Both stores have rules about this. Read them before you rely on it.

The [README](../../README.md#updates-without-a-store) has every detail, and [`examples/update`](../../examples/update/app.blood) is a whole app with it.
