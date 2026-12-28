# Kits

Bone Native has a core and kits. The core has what most apps need. A kit has what few apps need: it is an add-on that we make ourselves, and an app without it carries
nothing of it, neither code nor a permission that a store would ask about.

| Kit | What it does | Why a kit and not the core |
| --- | --- | --- |
| [contacts](contacts) | choosing a person without a permission; reading, searching, adding and changing | contacts are of other people, and few apps need them |
| [calendar](calendar) | offering an event without a permission; reading, adding, changing and deleting; reminders on the iPhone | few apps, three permissions |
| [motion](motion) | acceleration, turning, gravity, compass, steps, air pressure, light | games and sport only, and it costs battery |
| [speech](speech) | reading aloud with the word it is at; understanding speech on the phone | few apps, and it needs the microphone |
| [widgets](widgets) | widgets on the home and lock screen, Live Activities with the Dynamic Island, a notification that stays on Android | a program of its own beside the app |
| [receive](receive) | texts, links, pictures and files that other apps share, on the iPhone; Android has it in the core | a program of its own beside the app |
| [bluetooth](bluetooth) | low energy: searching, connecting, reading, writing, hearing of changes | for things that few apps speak with |
| [away](away) | areas that are entered and left, and rough movement, also while the app is closed | the stores look at such an app closely |
| [nfc](nfc) | reading and writing tags | few apps, and an entitlement |
| [siri](siri) | shortcuts for Siri, Spotlight and the app's icon | a list that belongs to the app |
| [health](health) | steps, sleep, pulse, weight and training | the most private data there are |
| [genuine](genuine) | a proof for your server that the app is real | of use only with a server, and Google's library |


## Adding one

    bone add github:tuancookiez-hub/bone-native/kits/contacts@vX.Y.Z      from GitHub, with the tag of a version that has the kit
    bone add ../bone-native/kits/contacts                                 from a folder

`bone add` shows the permissions and libraries that a kit brings, and asks. It copies the kit into `addons/` of your app and notes its SHA-256 in `addons/lock.json`; put
both into your repo. Take the kits from the same version as Bone Native. `bone addons` lists what the app has, and `bone remove contacts` takes one out.

Then the kit is a namespace of its own, with types:

```blood
contacts.pick(mut cmds, .Phone)                                    // in `on`
contacts.on_picked(mut v) { move one => .Picked(move one) }        // in `draw`
```

Each kit's README has a whole sample, its permissions, and what one of the phones lacks. A permission comes into the app only when you write its reason into the app's
Info.plist, so an app that just lets people choose a contact asks for nothing. A kit sends nothing anywhere.

What the person allows is a `bone.AddonMay` in all of them: `.Yes`, `.Partly`, `.Ask`, `.No`, or `.Missing` when the app has no reason in its Info.plist or the phone has no
such thing. After `.No` the phone does not ask again; offer `cmds.open_settings()`.

## Making your own

`bone new-addon NAME` begins one. A kit is nothing special: yours can do all that ours do, and lives in a folder or a repo of your own with a tag. The parts are explained in
[examples/addons](../examples/addons/README.md), and [contacts](contacts) is a good one to read. What makes it pleasant to use:

- Functions with types on top of `ask_addon` and `on_addon`, so nobody writes names and JSON by hand. `bone.addon_out()` and `bone.addon_in(text)` write and read the fields.
- A function that writes an answer for tests, as `contacts.found_text`.
- One file for each phone, and slow work on another thread.
- `"optional": true` for a permission that only a part of it needs, and a refusal in plain words when it is missing.
- A README with a sample that compiles, the permissions, and what one phone lacks.
