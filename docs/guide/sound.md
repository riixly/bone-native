# Sound

## Small sounds

```blood
cmds.blip(.Success)
cmds.haptic(.Light)
```

The sounds are `.Tap`, `.Pop`, `.Success`, `.Error` and `.Whoosh`. A haptic is felt and not heard: `.Light`, `.Medium`, `.Heavy`, `.Select`, `.Success`, `.Warning`, `.Error`.

## Sound that the app calculates

Every app has a `Sound`. Its `step` gives the next left and right value, 48,000 times a second, from -1 to 1:

```blood
pub struct Sound { at: f64 = 0.0 }

pub fn Sound.new() -> Sound { Sound {} }

/// A soft tone. Knob 0 is how loud it is.
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) {
    s.at += 220.0 / 48000.0
    if s.at >= 1.0 { s.at -= 1.0 }
    let x = std.f64.sin(s.at * 6.283185307179586).to_f32() * knobs[0] * 0.3
    (x, x)
}
```

```blood
cmds.knob(0, 0.8)
cmds.sound_info("A tone", "220 hertz")
cmds.play()
```

- The sound runs beside the screen. The 64 knobs are the only way from the app to it. Set them in `on`.
- `step` must be quick, and must not make lists or texts.
- `cmds.pause()` fades out. `cmds.sound_end(1800.0, 30.0)` ends it after half an hour, the last 30 seconds ever softer.
- `cmds.sound_info` is what the lock screen shows.
- The phone may stop the sound by itself, for a call or without headphones. `v.on_sound(.Started, .Stopped)` in `draw` hears of it, so that your button shows the right thing.

[`examples/rain`](../../examples/rain/rain.blood) calculates rain like this.

An app without sound still needs the three lines:

```blood
pub struct Sound {}
pub fn Sound.new() -> Sound { Sound {} }
pub fn Sound.step(mut s: Sound, knobs: [f32; 64]) -> (f32, f32) { (0.0, 0.0) }
```

## Sound files

A list of files, from the app's folder `assets`, from its own files or from the internet:

```blood
cmds.play_files(bone.PlayList { tracks: [
    bone.Track { link: "asset:waves.mp3", title: "Waves", artist: "The sea", picture: "asset:waves.jpg" }
    bone.Track { link: "https://example.com/rain.mp3", title: "Rain" }
], again: .All })
cmds.player_do(.Seek { seconds: 30.0 })
```

```blood
v.on_player({ n => .Player(n) })
```

```blood
.Player(n) => match n {
    .Playing { at, .. } => s.said = "Plays number ${at + 1}"
    .Moves { seconds, long, .. } => s.said = "${seconds.to_i64()} of ${long.to_i64()} seconds"
    .Paused { .. } => s.said = "Rests"
    .Ended => s.said = "Over"
    .Failed { why, .. } => s.said = "It cannot be played: ${why.word()}"
}
```

- `player_do` takes `.Go`, `.Pause`, `.Next`, `.Back`, `.To`, `.Seek`, `.Loud`, `.Speed`, `.Again` and `.End`. There is one player with one list.
- Let your buttons follow the news and not the taps: a call, a pulled out headphone or the lock screen stops the player too. After a call it goes on by itself.
- **With the screen off:** say `<key>BoneAudio</key><true/>` in `Info.plist`. Then it goes on without the app, and the lock screen shows title, artist, picture and buttons. Without the key it rests while the app is out of sight. Apple wants an app with this key to really play sound.
- A picture for the lock screen must be in the app or in a file of it. Load one from the internet with `cmds.transfer` first.
- A file from the internet needs https. For one that should also play without internet, load it into a file.
- MP3, M4A (AAC) and WAV play on both phones, OGG only on Android.
- Between two files, and before one that plays again, there may be a short silence.
- The player and the app's own `Sound` do not play together. Whoever begins last goes on.

## Short sounds

```blood
cmds.play_short("asset:hit.wav", 0.5)
```

Up to eight at the same time, beside everything else. The second number is how loud, a third one how fast. They are kept in memory, so use files of a few seconds. The very first time a sound comes a moment later. On the iPhone they are silent when the phone is, unless the app plays something longer.

## Recording

```blood
cmds.record_start(bone.Record { into: "notes/one.m4a", most: 60.0 })
cmds.record_stop()
```

```blood
v.on_record({ move n => .Record(n) })
```

```blood
.Record(n) => match move n {
    .Runs { .. } => s.said = "Speak"
    .Level { seconds, level } => s.said = "$seconds seconds, $level loud"
    .Rests { .. } => s.said = "Rests"
    .Done { file, .. } => cmds.play_files(bone.PlayList { tracks: [bone.Track { link: move file }] })
    .Failed { why } => { if why == .NotAllowed { cmds.open_settings() } }
}
```

- `Info.plist` needs `<key>BoneMic</key><true/>`, and in `NSMicrophoneUsageDescription` a sentence for the person about why. The person is asked at the first recording, or before that with `cmds.allow_ask(.Microphone)`.
- `cmds.record_rest()` and `cmds.record_go()` make a break in the same file. `cmds.record_drop()` throws it away.
- A call makes it rest. It does not go on by itself, so that nobody is recorded without knowing it: show a button for `record_go`.
- It rests too when the person leaves the app. Only on the iPhone, and only with `BoneAudio`, it goes on.
- The file is M4A (AAC). It has its name only when it was stopped and is whole.
