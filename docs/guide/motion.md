# Motion

## A spring

`v.spring` gives a number that runs after another one. Use it in a style:

```blood
let x = v.spring("mark", if s.on { 1.0 } else { 0.0 }, bone.SNAPPY)
v.space("dot", bone.Style { width: 40.0, height: 40.0, radius: 20.0, background: RED, move_x: x * 120.0, opacity: 0.4 + x * 0.6 })
```

When `s.on` changes, the dot springs to the other side. `bone.SMOOTH`, `bone.SNAPPY` and `bone.BOUNCY` are ready, and `bone.Motion { stiffness: 300.0, damping: 20.0 }` makes your own. `v.spring_from` begins at another number, for something
that has just come.

`stops: true` in a `Motion` makes a spring that never swings past its target.

## A curve with a length of time

```blood
let y = v.spring("bar", to, bone.Motion { ms: 300.0, ease: .Out })
```

With `ms` it is no spring any more: it takes so many thousandths of a second from wherever it is. `ease` is `.In`, `.Out`, `.InOut` or `.Even`, for slow at the beginning, at the end, at both, or nowhere.

These parts of a style are made for moving: `move_x`, `move_y`, `scale`, `rotate` and `opacity`.

## A change of layout

`cmds.animate()` in `on` lets everything that has another place or size after this message slide there. `cmds.animate_bouncy()` does it with a swing, and
`cmds.animate_for(400.0)` in so many thousandths of a second. On Android places slide and sizes change at once.

## Coming and going

```blood
v.col("letter$n", bone.Style { height: 40.0 }) { mut v =>
    v.comes(bone.Comes { y: -12.0 })
    v.goes(bone.Comes { x: -80.0, ms: 200.0 })
    v.text("name", "Letter $n", bone.Style {})
}
```

A row that is new fades in from 12 points above, and one that `draw` leaves out fades away to the left, while its neighbours slide into the free place. `scale` lets it grow or shrink, and `fade: false` only moves it. The phone does all
this by itself: the app draws only what is there. What comes together with its whole page is simply there. For people who asked for less motion things only fade.

## From page to page

A picture can fly from one page to its place on the next. Give both boxes the same name:

    // in the list
    v.col("cover", bone.Style { width: 72.0, height: 72.0, radius: 12.0, overflow: .Hidden }) { mut v =>
        v.fly("photo-12")
        v.on_press(.Open { id: 12 })
        v.image("i", s.photo, .Cover, bone.Style { flex: 1.0 })
    }
    // on the page above it
    v.col("cover", bone.Style { height: 300.0 }) { mut v =>
        v.fly("photo-12")
        v.image("i", s.photo, .Cover, bone.Style { flex: 1.0 })
    }

It flies back when the page closes. On an iPhone the whole page then also follows the finger that draws it aside from the edge, with the picture in the air; Android tells an app of its gesture only when it is over, so there the picture flies afterwards. When the other page has nothing of this name, such as a list that was scrolled on, or when the person asked for less motion, it only fades.

## Time

```blood
v.every("second", 1000.0, .Tick)
if s.sheet { v.after("hide", 3000.0, .Sheet(false)) }
```

Times are in thousandths of a second. Both run while `draw` has them, and stop when it leaves them out. In `on` there is `cmds.after(500.0, .Tick)`.

`v.on_open(.Load)` sends one message when its box is first drawn.

## Less of it

Some people get dizzy. When `v.env.reduce_motion` is true, leave out what is only for show.

## How far something is

```blood
v.progress("load", bone.Progress { value: s.level, color: RED, label: "Loading" }, bone.Style { width: 200.0 })
v.progress_ring("ring", 48.0, bone.Progress { label: "Loading" })
```

A value goes from 0 to 1. Without one the bar or the ring moves, for work whose end nobody knows.

## Out of sight

```blood
v.on_leave(.Stopped)
v.on_return(.Load)
```

The first is sent when the person leaves the app or locks the phone, the second when they come back. Pulling down the notifications does not count. The phone may end an app that is out of sight at any time, so save before.

## Movements that the phone does alone

`v.spring` asks the app to draw every frame. For moving, turning, growing and fading that is not needed: `v.glide` hands it to the phone, and the app draws once.

```blood
v.col("card", bone.Style { move_x: if s.open { 200.0 } else { 0.0 }, opacity: if s.open { 0.5 } else { 1.0 } }) { mut v => v.glide(bone.BOUNCY) }
```

Whenever `move_x`, `move_y`, `scale`, `rotate` or `opacity` of this view change, it goes there from where it is seen. It takes the same springs and curves as `v.spring`.

A view can also go with a finger, without the app:

```blood
v.col("drag", bone.Style { width: 60.0, height: 60.0, background: RED }) { mut v =>
    v.holds_finger(bone.DragOptions { way: .Sideways })
    v.with_finger("page/drag", .Sideways, [bone.ScrollMove { part: .MoveX, from: -400.0, to: 400.0, start: -400.0, end: 400.0 }], bone.BOUNCY)
}
```

`v.holds_finger` makes it one that can be dragged, and every view that names its path in `v.with_finger` goes along. When the finger leaves, they go back. `v.on_drag` on the same view still
tells the app. `v.with_keyboard(moves)` ties a view to the height of the keyboard, and `v.with_scroll` to a page. A view has one tie to a finger or to the keyboard.

- On the iPhone this goes on while the app's code is busy. Android moves the views on the main thread, so there a long piece of work in `on` holds it up.
- When a new movement interrupts one that is going on, it begins from where the view is, but without its speed.
- With less motion switched on, the iPhone only fades and Android goes there at once.
