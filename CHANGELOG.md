# Changes

## 0.1.0 - 27 December 2026

The first release. Real iPhone and Android apps in Blood: one file, the phone's own views, no Java, Kotlin or JavaScript file. Needs Blood 0.0.24.

New since the first look at Bone Native on 25 December:

**Updates without a store**
- `v.updates` and `bone update`: an app loads a new version of its own code, checks its signature and starts anew into it. Any web server will do.
- When an update breaks, the app goes on with the last good one by itself.
- An update cannot bring new phone features, permissions, pictures of the app's folder or live sound, and it runs a little slower than the version from the store.

**Pictures**
- They are decoded at the size they are shown, and kept in memory and on disk, each with a limit. A list of 60 large photos, scrolled there and back, went from 184 to 72 MB on a simulated Android phone, and to 53 MB
  in a last single check with exact sizes.

**The internet**
- Requests can be cancelled, have a time limit and say why they failed. WebSockets with `cmds.sock_open`.

**The screen**
- Pages that run from right to left with `v.rtl`, and an app that opens where it was with `v.keep_state`.
- Letters with a gradient, an outline or a glow, numbers that roll, titles that arrive, small sounds, and four usual kinds of text.
- Gestures, tabs, date pickers, camera, video, web pages, maps, location, purchases, notifications and links.

**Speed**
- 5,000 views in reverse order: 0.5 ms instead of 58 to 79, on a PC.
- The first drawing of 100 rows on Android asks for 87 classes instead of 500.

**Tools**
- One command: `bone new`, `dev`, `test`, `build`, `update`, `doctor` and `version`.
- The tools run with the Python that Apple ships.

**Know before you start**
- It has run on one real iPhone with one app, and on no real Android phone. No app made with it has been through App Store review yet.
- What an app may write can still change between versions.
