# Changes

## Not released yet

None of this has run on a phone, a simulator or an emulator yet. It is only compiled.

- **Languages:** a text file for each in the folder `words`, with values by name and the plurals that each language has. The app begins in the person's own language, and remembers another choice. Mistakes in the files are found when building.
- **A theme:** `v.theme` gives the whole app its colors for light and dark, corners, distances and kinds of text. The ready-made parts use it. `v.push_button` is a button in its look.
- **Menus:** `v.menu` on a button and `v.hold_menu` on a long press show the phone's own menus, with icons, ticks, groups, menus inside, red lines and lines that are off. `cmds.action_sheet` asks from below.
- **Choices:** `v.checkbox`, `v.choices` for round ones of which one counts, and `v.dropdown`. Screen readers say each as what it is.
- **Short messages and hints:** `v.toast` at the bottom, with an action, and `v.tip` beside a button. Screen readers say both.
- **Sheets:** as high as their content with `fit`, or with several `stops` between which the person drags them; without the small line, and with `open_behind` beside a page that stays usable.
- **Pages:** `v.header_search` puts a search field into the header, `v.hide_status_bar` and `v.lock_direction` count for one page, and `bone.link_pages` finds the pages of a link in a small table.
- **Cards and forms:** `v.card`, `v.divider`, `v.chip`, `v.list_row`, `v.fold` and `v.table`; `v.form_field` with `bone.check` shows what is wrong at the field, and `v.suggest_field` offers texts while typing.
- **Drawer, two pages, colors:** `v.drawer` from the side, `v.side_by_side` for wide screens, and `v.color_picker`.
- **From the right:** page changes, the swipe back on the iPhone and the buttons of `v.swipe_row` turn with `v.rtl`. In such an app the two lists of `v.swipe_row` now change sides.
- **Icons by name:** 95 line icons such as `bone.ICON_TRASH`, with `v.icon` and `v.icon_button`. Only those that an app names are in it.
- **Icons:** one `icon.png` is enough for both phones, and Android cuts it into its own shape. Own layers, icons in one color, and dark and tinted ones for the iPhone are possible.
- **Start screen:** a background for light and dark, and a logo, with keys in `Info.plist`.
- **A guide** in `docs/guide`, which begins with a first app, and an `AGENTS.md` for coding agents in each new app.
- **Fixed:** `bone new` stopped with the Python 3.9 that Apple ships.
- **A database:** `cmds.db_open`, `db_run`, `db_all`, `db_query`. It is the SQLite that both phones have in them. Tables change from version to version in steps, values are never put into the text of a statement, and several changes can be one.
- **Files:** write, read, add to, list, rename, copy, delete and share files of the app's own, off the main thread. A half-written file never stays.
- **Sending and loading:** `cmds.transfer` sends files, forms and bytes and loads into a file, with progress both ways, and can be stopped. The size of a file does not matter to the phone's memory.
- **Crash reports:** with `v.on_crash` an app hears at its next start what ended it. Nothing is sent by itself, and no text that the person typed is in it.
- **Add-ons:** `bone add` brings features of the phone that others made, in Blood alone or with Swift, Objective-C, Java or Kotlin. It shows what an add-on wants before it takes it, and a build stops when one was changed.
- **Signing in:** with Google, with any server that speaks OAuth, and with Apple. On Android Apple needs a server of yours.
- **The screen:** several buttons in a page's header, progress as a bar or a ring, text that can be marked, larger areas to press, filling in passwords and codes, a cross that empties a field.
- **Screen readers:** hints, values, off, open and closed.
- **Leaving and coming back:** `v.on_leave` and `v.on_return`.
- **Fixed:** every Android app had version 0.1 and the number 1. Now both come from `Info.plist`, so that Android takes an update.
- **What is allowed:** `cmds.allow_look`, `allow_ask` and `open_settings` for the camera, the place and notifications.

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
- It has run on one real iPhone with one app, and on no real Android phone. No app made with it had been through App Store review then; [Dozewave](https://apps.apple.com/us/app/dozewave/id6852057073) has since.
- What an app may write can still change between versions.
