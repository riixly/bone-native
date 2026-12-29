# A screen inside another app

An app that exists already, in Swift or Kotlin, can have screens in Blood. You write such a screen as an app of its own, with `bone dev` and tests, and build it as a library:

```sh
bone library ios               # on a Mac: build/library/BoneScreen.xcframework
bone library android           # build/library/BoneScreen.aar. --abis arm64-v8a,x86_64 says for which processors
```

This is new. On an Android emulator a page opened inside a small Kotlin app. On an iPhone simulator one opened inside a small Swift app. Nobody has used either in a real app yet.

## Words in both directions

The two apps talk in texts. Agree on a form, such as JSON.

    // in draw: what the other app says. The words it opened the screen with come first.
    v.on_host({ move text => .Host { text } })
    // in on: what it should know
    cmds.tell_host("done")

In a test, `t.host("hello")` plays the other app, and `t.called("host", "tell")` gives what it was told.

## In Swift

Drag `BoneScreen.xcframework` into the project, with "Do Not Embed". It needs iOS 17.4.

```swift
import BoneScreen

let page = BoneScreenOpen("order 12") { text in
    if text == "done" { self.dismiss(animated: true); BoneScreenClose() }
}
present(page, animated: true)          // or push it, or put it into a tab
_ = BoneScreenSay("a new price")       // while it is open
```

Call `BoneScreenClose()` whenever the screen has left, also when the person swiped it away. If the app has a folder `assets`, take what is in `build/library/assets` into your target.

## In Kotlin

Put `BoneScreen.aar` into `app/libs`, and `implementation(files("libs/BoneScreen.aar"))` into the dependencies. It needs Android 9 (`minSdk` 28).

```kotlin
bone.Screen.open(this, "order 12") { text ->      // this: an Activity
    if (text == "done") bone.Screen.close()
}
bone.Screen.say("a new price")
```

The screen is an activity of its own above yours. The person may also leave it with the back gesture.

## When its code stops

A mistake in the code of the screen does not end your app. Your app hears it with the reason, as a text that begins with `bone stopped: `, and then the screen goes away:

```kotlin
bone.Screen.open(this, "order 12") { text ->
    if (text.startsWith("bone stopped: ")) report(text)
}
```

- On the iPhone it goes back when it was pushed, and down when it was presented. One in a place of its own, such as a tab, becomes empty: take it away yourself. If you already do so when you hear the text, nothing more happens.
- The next `open` begins with a new screen.
- The reason is in the phone's log too.
- A stop in `cmds.work` ends only that work, as always. A crash that is not Blood's own, such as in a library, ends your app as any other.

## One after the other

Each time it opens, the screen begins with a new `State`. Whatever should last, say it to the other app or [save it](saving.md). What `Sound` was doing stays until the next one, but nothing is heard in between.

## What does not go together yet

- One library in an app, and one screen of it at a time. Opening another one closes the first on the iPhone, so do not put two into two tabs.
- On Android the screen fills the window. It is no view in a layout of yours, no fragment and no composable.
- On Android: alarms, notifications, messages from a server, purchases, `BonePins`, sharing files, and add-ons with Java, Kotlin or libraries of their own. The build says so and stops.
- On the iPhone: alarms, and an app with its own `ios/build.sh`. Notifications belong to your app, so the screen does not hear when somebody taps one. Links and purchases come to your app too; tell the screen of them.
- `v.on_crash` and crash reports of your own: use one of the two.
- [Updates without a store](updates.md) inside a library are not thought through.
- The library for Android is called `libapp.so`, as the one of Flutter, so it cannot be in an app with Flutter.
- The texts for the camera, the place and so on belong into the `Info.plist` of the other app, and its privacy file must name what the screen uses. The build prints the first.
- The simulator needs a Mac with Apple's own processor.
