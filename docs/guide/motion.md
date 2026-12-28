# Motion

## A spring

`v.spring` gives a number that runs after another one. Use it in a style:

```blood
let x = v.spring("mark", if s.on { 1.0 } else { 0.0 }, bone.SNAPPY)
v.space("dot", bone.Style { width: 40.0, height: 40.0, radius: 20.0, background: RED, move_x: x * 120.0, opacity: 0.4 + x * 0.6 })
```

When `s.on` changes, the dot springs to the other side. `bone.SMOOTH`, `bone.SNAPPY` and `bone.BOUNCY` are ready, and `bone.Motion { stiffness: 300.0, damping: 20.0 }` makes your own. `v.spring_from` begins at another number, for something
that has just come.

These parts of a style are made for moving: `move_x`, `move_y`, `scale`, `rotate` and `opacity`.

## A change of layout

`cmds.animate()` in `on` lets everything that has another place or size after this message slide there. `cmds.animate_bouncy()` does it with a swing.

## Time

```blood
v.every("second", 1000.0, .Tick)
if s.sheet { v.after("hide", 3000.0, .Sheet(false)) }
```

Times are in thousandths of a second. Both run while `draw` has them, and stop when it leaves them out. In `on` there is `cmds.after(500.0, .Tick)`.

`v.on_open(.Load)` sends one message when its box is first drawn.

## Less of it

Some people get dizzy. When `v.env.reduce_motion` is true, leave out what is only for show.

<!-- new: after joining -->
## How far something is

`v.progress("load", bone.Style {}, value: 0.4, color: RED)` is a bar, and `v.progress_ring("ring", 48.0, value: 0.4)` a ring. Without a value they move, for work whose end nobody knows.

## Out of sight

`v.on_leave(.Left)` is sent when the person leaves the app, and `v.on_return(.Back)` when they come back.
