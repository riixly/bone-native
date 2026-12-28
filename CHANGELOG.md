# Changes

## Not released yet

None of this has run on a phone, a simulator or an emulator yet. It is only compiled.

- **Languages:** a text file for each in the folder `words`, with values by name and the plurals that each language has. The app begins in the person's own language, and remembers another choice. Mistakes in the files are found when building.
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
- **Rows with keys:** `v.list_by`, `feed_by` and `sort_list_by` know each row by a key of the app's. A row that goes, comes or moves leaves the others with their views and what is typed in them.
- **Lists open lighter:** first only the rows on the screen, the others a moment later. A quick scroll prepares more rows in its direction, before they are missing.
- **Fixed:** on Android a strip ended at its last view and forgot the space behind it, and a list that was moved while it glided jumped back. After Android made the page anew, lists stay where they were.
- **Chats:** `v.chat` opens at its end, follows new rows only while the person is there, and lets older rows come in above without a jump. `v.on_near_top` and `v.on_near_end` say when it is time to load more.
- **Grids:** `v.grid` with a number of columns or a least width, and `v.mosaic` for things of different heights. Only what is near the screen exists.
- **Headings that stay:** `v.sections` keeps the heading of the section that is read at the top. The phone moves it by itself, so it never lags behind.
- **Sideways lists and swiped pages:** `v.row_list` draws only what is seen. `v.pages` shows one page at a time, tells which one, and goes to the one you set.
- **Fixed:** `paging`, `snap` and `fast` of a strip did nothing on either phone. Now they do.
- **Where a page is scrolled:** `v.on_scroll` and `v.on_rows` tell the place and the rows that are seen, no more often than you ask. `v.rows_ahead` gives the rows that come next.
- **Going to a place:** `cmds.glide_to_row`, `glide_to_end`, `scroll_at_once` and `scroll_across`. `scroll_to_row` now knows all lists and grids.
- **Zoom:** `v.zoom` makes a photo or anything else larger with two fingers or a double tap and moves it, with limits, also inside `v.pages`.
- **Headers that shrink or fade:** `v.shrink_header`, and `v.with_scroll` for any view that follows a page.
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
