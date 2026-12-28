# Quick and light

None of this has run on a phone yet.

## Heavy work beside the page

A long calculation in `on` or `draw` holds the page still. Put it into a function of its own, beside them:

```blood
pub fn work(job: bone.Work) -> str {
    if job.name == "primes" { return count_primes(job) }
    ""
}
```

Ask for it from `draw`, for as long as the page wants it:

```blood
v.work("found", "primes", "${s.most}") { move w => .Found(w) }
```

or from `on`, whatever page shows:

```blood
cmds.work("primes", "${s.most}")
```

```blood
v.on_work({ move w => .Found(w) })
```

- `job.input` is the text that you gave, and the answer is a text. `work` sees nothing of the state, because `on` and `draw` run at the same time.
- With `v.work` another input stops the old work and begins anew, and so does leaving the page. `cmds.work_stop("primes")` stops the other kind. The same name again does so too.
- Nobody can end it from outside. A long loop asks `job.stopped()` now and then and returns.
- Two run at once, the others wait.
- `w.ok` is false when a fault of Blood ended it, such as a place behind the end of a list. The app goes on, and `w.why` says what it was.
- In an update without a store, `work` stays the one that was installed.

In a test, `t.works(work)` once after opening, and all work is done at once.

## Parts that are drawn only when they change

`draw` runs from top to bottom after each message. That is quick, but a page with very much in it can leave parts out:

```blood
v.keep_drawn("row", (mail.id, mail.read, s.dark)) { mut v => mail_row(mail, mut v) }
```

While the value in the middle is the same, what was drawn before is taken over and the code is not run. The value is a number, a text, several of them in brackets, or a struct with `@derive(Hash)`.

**Everything that the part shows must be in the value**, also what its messages carry. What is forgotten shows old. A test fails when that happens in a state that it comes through.

- The size of the screen, light and dark, the language, the theme, and a finger or the keyboard in the part need not be in it.
- A part with something that moves, a field, a list or a page that scrolls, tabs or a menu runs each time. It is right, but saves nothing.
- `v.redraws()` inside a part makes it run each time.

## What happens by itself

- Rows that leave the screen give their views to those that come.
- A box that only arranges others, without a color, a border or a press, needs no view of the phone.
- A list makes the rows around the screen a few at a time, and waits while a finger is down.

Each has a constant in `bone/speed.blood`, to measure an app with and without it.
