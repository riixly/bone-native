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
