# Notifications

## Planned by the app

They need `<key>BoneNotify</key><true/>` in `Info.plist`. No server is needed.

```blood
cmds.notify("tea", "Tea", "It has drawn long enough.", 240.0)
cmds.notify_daily("walk", "A walk?", "The day is still long.", 18, 30)
```

- The first is shown in 240 seconds, the second every day at 18:30, also when the app is closed. 0 seconds is at once.
- The first one asks the person for permission.
- One with the same name takes the place of the old. `cmds.notify_cancel("tea")` takes it back.
- `v.on_news` hears `opened tea` when it is tapped, and `notify denied` when the person does not want any.
- On Android they may come some minutes late while the phone sleeps.

## Sent by a server

They need `BonePush` in `Info.plist`, on Android `google-services.json` in the app's folder, and on the iPhone push switched on for the App ID.

```blood
cmds.push_on()
```

```blood
.News(text) => {
    if bone.read_push(text) is .Some(news) {
        match news {
            .Address(address) => { s.name = address.clone() }
            .Opened(push) => { s.name = push.title.clone() }
            _ => {}
        }
    }
}
```

Send the address to your server each time it comes, because it may change. `python tools/push.py` sends one message to try it.

## An alarm

An alarm rings also when the phone is silent. It needs `BoneAlarm`, and iOS 26 on the iPhone.

```blood
cmds.alarm_set(7, 0, "Good morning")
```

There is one alarm. `v.on_news` hears `alarm set` when the phone took it, and `alarm denied`, `alarm missing` or `alarm failed` when not. `cmds.alarm_off()` takes it back.
