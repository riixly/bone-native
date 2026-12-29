# brightness

Reads and sets how bright the screen is, on the iPhone and on Android, in Blood alone. It needs no permission.

    cmds.ask_addon("brightness.set", "[0.8]")

| Question | Answer |
| --- | --- |
| `brightness.get` | `[0.5]`, from 0 to 1 |
| `brightness.set`, `[0.8]` | `[0.8]` |
| `brightness.own` | Android goes back to what the person has set. An iPhone says that it cannot |
