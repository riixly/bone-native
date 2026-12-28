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
- **What is allowed:** `cmds.allow_look`, `allow_ask` and `open_settings` for the camera, the place and notifications.
- **Dates, numbers and money:** `v.date_text`, `time_text`, `ago_text`, `number_text`, `percent_text` and `money_text` write them as the person does, `cmds.read_number` and `read_money` read them back, and `v.sort_names` and `find_names` go by the language. Money is counted in whole coins.
- **Mail, messages, paper and reviews:** `cmds.write_mail`, `write_sms`, `print_text`, `print_picture`, `print_pdf`, `ask_review` and `open_store`. On Android `ask_review` opens the store's page.
- **Notifications:** `cmds.notice` plans them for chosen days of the week, with a picture, buttons and an answer that is typed in the notification. `notice_plans` lists those to come, `notice_channel` makes Android's channels, `notice_badge` sets the number on the iPhone's icon.
- **Photos:** `cmds.photo_edit` cuts, turns, mirrors and shrinks a photo and writes JPEG or PNG, without the place it was taken unless asked. `save_photo` and `save_film` put files into the phone's library, `photo_list` and `photo_get` read it for apps that switch that on.
- **Battery and phone:** `cmds.battery_now`, `battery_follow`, `brightness_now` and `device_facts`, with nothing that follows a person.
- **Addresses:** `cmds.find_address` gives the place of an address, `address_at` the address of a place.
- **Screenshots:** `v.hide_page` keeps a page out of recordings and the app switcher, and on Android out of screenshots. `v.on_screenshot` hears of them.
- **Tracking:** `cmds.track_ask` asks Apple's question, `track_look` only looks.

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
