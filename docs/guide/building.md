# Building and publishing

Run these in the app's folder:

```sh
bone doctor                    # what this computer lacks
bone dev                       # shows every change at once
bone test                      # the tests, without a phone
bone build android             # an .apk
bone build ios                 # on a Mac: for the simulator
bone build ios --phone         # on a Mac: for a real iPhone
```

`bone` is in the folder `bin` of Bone Native. What each phone's tools are, and where they come from, is in the [README](../../README.md#build-it).

## `Info.plist`

It is the app's card for both phones:

| Key | |
|---|---|
| `CFBundleName`, `CFBundleDisplayName` | the name below the icon |
| `CFBundleIdentifier` | the id in the stores, such as `com.example.shopping`. It cannot change after the first release |
| `CFBundleShortVersionString` | the version that people see in the App Store, such as `1.2`. The number of the build is made by `tools/testflight.sh` |
| `Bone...` | switches parts on, see [The phone's features](phone.md) |

## The App Store

You need a Mac, an Apple developer account, an entry for the app in App Store Connect, and an API key from there with the role Admin.

```sh
TEAM=.. ASC_KEY_ID=.. ASC_ISSUER_ID=.. tools/testflight.sh ../shopping
```

This builds the app, signs it and sends it to TestFlight. In App Store Connect you then write the description, add pictures and send it to review. Dozewave went into the App Store with Bone Native.

## Google Play

Make a key of your own once, keep it in a safe place, and name it when you build:

```sh
BONE_KEY=my.keystore BONE_KEY_PASS=.. bone build android
```

Without these the build signs with a test key, which no store takes.

No app made with Bone Native has been through Google Play yet, and two things are missing for it: the build makes an `.apk`, while Google Play asks for an `.aab` with new apps, and the version on Android is always 0.1 with the number 1,
whatever `Info.plist` says.

## Smaller or faster

Apps are built for size. If yours calculates a lot, put `BONE_OPT=3` before the command: it gets faster and larger.

<!-- new: after joining -->
What a crash on somebody's phone tells you: see the board of the part `data` until this page has it.
