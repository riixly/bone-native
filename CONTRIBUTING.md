# Contributing to Bone Native

Bug reports, ideas and pull requests are welcome, also small ones such as a typo.

## Report a bug

[Open an issue](https://github.com/tuancookiez-hub/bone-native/issues) with what you did, what you expected and what happened instead. Please add:

- what `bone version` and `bone doctor` say
- iPhone or Android, a real phone or a simulator, and its version
- the smallest `app.blood` that shows it

Take passwords, keys and private things out of logs and screenshots first.

Found a security hole? Not in an issue, please: see [SECURITY.md](SECURITY.md).

## Before a big change

Open an issue first, so that we agree on it before you spend your time. Small fixes can come straight as a pull request.

**Good places to help:** trying it on real phones. It has run on one iPhone and on no real Android phone. The README lists [what is not there yet](README.md#not-yet).

## Build it

You need Blood, Clang and Python 3.9 or later. `bin/bone doctor` says what is missing, and `bash tools/get-blood.sh` fetches the right Blood on Linux and Macs. No phone is needed
for the tests.

```sh
bin/bone doctor
bin/bone test examples/hello           # the framework's tests and those of this app
bin/bone test examples/parts           # the example that uses the most
bin/bone build android examples/hello  # needs the Android SDK and NDK
bin/bone build ios examples/hello      # needs a Mac with Xcode
```

Cannot build for one of the phones? GitHub builds for both when you open a pull request.

## Where things are

| | |
|---|---|
| `bone` | the framework, see [below](#which-file-is-for-what). `*_tests.blood` are its tests |
| `droid`, `entry` | where an app begins, on Android and on the iPhone |
| `ota` | updates without a store |
| `kits` | what few apps need: contacts, Bluetooth, widgets and others, each an add-on |
| `examples` | small apps, one for each kind of thing. `check` is an app that checks itself on a phone |
| `docs/guide` | for people who make apps |
| `tools` | the command `bone`, and what builds the apps |
| `bench` | how size and speed were measured |

[How Bone Native is built](docs/architecture.md) tells the way from a touch to a changed pixel, who owns what, and which thread does what. Read it before you change the framework.

### Which file is for what

A name in `bone` is a topic. Alone it has what an app calls and what both phones share. With `phone` or `droid` at its end (`menuphone`, `reuse_phone`, `menudroid`) it is one phone's side. The heads of the files say more.

| Files | For |
|---|---|
| `view`, `cmds`, `style`, `env`, `icons`, `phone` | what every app calls: views, commands, looks, what is known of the phone, icons by name |
| `controls*`, `form*`, `fill*`, `menu`, `toast`, `progress`, `theme` | ready-made parts and their look |
| `list*`, `grid`, `follow`, `zoom` | lists, grids, headings that stay, zoom |
| `nav*`, `tabs`, `bar`, `bars*`, `fold*` | pages, sheets, drawers, headers, tabs, the phone's own bars, phones that fold |
| `looks*`, `ink*`, `svg`, `path`, `sketch*`, `shade*`, `picture*`, `pic*` | text and boxes with more than a plain look, drawings, canvas, shaders, pictures |
| `moves*`, `touches*`, `pointer*`, `keys*`, `drop*` | fingers, pencil, mouse, real keys, dragging between apps |
| `spring`, `glide*`, `fly`, `looks_comes*` | movement |
| `net*`, `sock*`, `cookies*`, `netsend*`, `later*`, `refresh*`, `work`, `droidwork` | the internet: requests, lines that stay open, files, also without the app |
| `files*`, `db*`, `hash*`, `keep*`, `crash*`, `backup_phone` | what stays on the phone. `off*` is the line in which files and the database wait |
| `person*`, `sight`, `icon_menu*` | the place, secrets, faces, links; leaving and coming back; the menu on the icon |
| `allow*`, `device*`, `photo*`, `pick*`, `notes*`, `droidnotes`, `shop*`, `sign*` | permissions, the phone itself, photos, camera, notifications, purchases, signing in |
| `sound`, `night`, `droidnight`, `droidsound`, `player*`, `record*`, `blip*`, `wake`, `droidalarm` | sound, also with the screen off. The last two are also the alarm |
| `frame*` | films, web pages, maps |
| `words*`, `money*`, `rtl*` | languages, dates and money, from right to left |
| `voice`, `looks_reader*` | screen readers |
| `runtime`, `tree`, `layout`, `wire`, `cut`, `props`, `names`, `news`, `id`, `args`, `clock`, `task` | the middle: messages, comparing, layout, and the numbers between the shared part and the phones |
| `kept`, `reuse*`, `flat*`, `speed` | what need not be drawn or made again |
| `heavy*`, `away` | the app's own code beside the page and without one |
| `host`, `hostphone`, `morephone`, `start`, `kit`, `block` | the iPhone: its views, its other parts, how an app begins, the calls |
| `droid`, `droidphone`, `moredroid`, `droidkit`, `java`, `start_droid` | the same for Android |
| `addon*`, `own_view*`, `inside*` | add-ons, their views, a page inside another app |
| `ota_*`, `live*`, `look_in`, `replay`, `left_out` | updates without a store, and what `bone dev` needs |
| `testing*`, `test_name*` | the pretend phone for tests, and names of views for automatic tests |
| `package`, `parts`, `wordbook` | written by `tools/names.py`. Do not change them by hand |

## Rules

- **Pure Blood.** An app needs no Swift, Java, Kotlin or JavaScript file.
- **An app pays only for what it uses.** A feature that needs a permission or a library is switched on by a key in `Info.plist`.
- **Both phones,** or say in the README which one is missing.
- After adding a call to `kit.blood` or `java.blood`, run `python tools/names.py` and commit what it writes. It also stops at a number that is used twice; `python tools/numbers_twice.py free` says which are free.
- A new call or view gets a step in [`examples/check`](examples/check/README.md).
- No number without a measurement. Say on what it was measured, and call a simulator a simulator.

## Before you send it

- [ ] `bin/bone test` passes for the examples you touched.
- [ ] `git status` shows only files you meant to change.
- [ ] What users will notice is in [CHANGELOG.md](CHANGELOG.md).
- [ ] The pull request does one thing, and says what changed, why, and how you tried it.

By contributing, you agree that your work is shared under this project's licence, the [MIT License](LICENSE).
