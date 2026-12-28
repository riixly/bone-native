# Building and publishing

Run these in the app's folder:

```sh
bone doctor                    # what this computer lacks
bone dev                       # shows every change at once
bone test                      # the tests, without a phone
bone build android             # an .apk
bone build android --bundle    # an .aab for Google Play, signed with your key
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

Google Play takes new apps as a bundle, an `.aab`. Make a key of your own once and keep it in a safe place, for every later version needs the same one:

```sh
keytool -genkeypair -keystore my.keystore -alias mine -keyalg RSA -keysize 4096 -validity 10000
```

Then name it when you build. `read -s` asks for the password without showing it:

```sh
read -s BONE_KEY_PASS; export BONE_KEY_PASS
BONE_KEY=my.keystore bone build android --bundle
```

The file is `build/android/NAME.aab` in Bone Native's folder, with the same content as the `.apk`. You upload it yourself in the Play Console: the build sends nothing and makes no key. When the file has several keys, `BONE_KEY_ALIAS` says which.

- It needs a whole JDK, not only a Java that runs programs, for its `jarsigner`.
- Google's `bundletool` puts the bundle together. The first time it is fetched, 32 MB, and checked against a fixed checksum.
- All languages stay in the app, so that a person can choose another one than the phone's.
- A bundle cannot be installed. To try the app on a phone, build the `.apk`: the same command without `--bundle`. Without `BONE_KEY` that one is signed with a test key, which no store takes.

No app made with Bone Native has been through Google Play yet.

The version comes from `Info.plist`, as on the iPhone. Raise `CFBundleVersion` each time: Android takes an update only when that number is higher. `1.2.3` counts as 1002003, so stay with one way of writing it.

## Smaller or faster

Apps are built for size. If yours calculates a lot, put `BONE_OPT=3` before the command: it gets faster and larger.

## When the app stopped

```blood
v.on_crash({ move c => .Crashed(c) })
```

With this line in `draw`, before `v.on_news`, the app hears at its next start what ended it the last time. `c.report()` is the whole report as a text, and `c.kind` is `.Stop` (your own Blood code), `.Signal` or `.Exception`.

- Nothing is sent by itself. Show it, or ask the person whether your server may have it.
- What the person typed is not in it, and the reason of an exception is left out for that.
- A stop in your code then ends the app. Without the line the app stays on the screen and hears nothing any more.
- It does not see when the phone itself ended the app, for example for want of memory.
