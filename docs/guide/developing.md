# Seeing changes, looking inside

```sh
bone dev
```

shows every save at once in what is running: a simulator, an emulator, an Android phone. The state stays as it is. A save that changes only comments or tests builds nothing. Pictures, fonts, `Info.plist` and add-ons need a new installation, which happens by itself.

Keys, each followed by Enter: `r` begins anew, `b` builds and installs again, `t` records, `q` ends.

None of what follows has run on a phone yet.

## A real iPhone

```sh
bone dev phone
```

This needs a Mac, and `BONE_SIGN` and `BONE_PROFILE` for signing: see `python tools/live.py --help`. The first time the app is installed. After that new code comes as a module that runs in an interpreter, as with [updates without a store](updates.md), because iOS allows no machine code that came later. So on a real iPhone:

- After each change the app begins anew. What `v.keep_state` has kept is there again, see [Saving](saving.md).
- Your code runs slower than in the finished app. Judge speed only with a finished one.
- Sound that the app calculates stays as it was installed. `b` brings the new one.
- When your code uses a part of Bone Native for the first time, the app is installed again.

## The inspector

`bone dev` shows an address at the start. In a browser on the same computer you see there:

- the tree of views, each with its size, its place and its style, and the path by which a test finds it
- the state, and the messages that `on` got
- for each drawing how long `draw`, comparing and changing the views took. A development build is slower than a finished one, so compare these numbers only with each other
- what the phone was asked for, and requests with their answer, time and length
- the memory of the app

Only this computer reaches the page, and only with the key in the address, which is new each time. Of requests it shows the names of the headers and never their values, no body, and nothing behind the `?` of an address. The state is shown as it is, so a password that lies in your `State` is to be seen there.

After new code on a real iPhone the views, sizes, styles and the memory go on. State, messages, times and recordings are then those of the installed code only; `b` brings them back.

## Recording a test

1. `r` begins the app anew, as every test does.
2. `t` begins the recording. Use the app. `t` again ends it.
3. `bone replay FILE` makes a test of it in `app_tests.blood`. `bone replay` alone lists the recordings, and `--show` only shows the test.

A recording is a text file in the folder `recordings` of the app, one step in each line:

```
clock 1767258000000 60
screen 390.0 844.0 iphone light 1.0
wait 1200
type "page/new" letters 4
tap "page/add"
answer "http" 200
```

What was typed is not in there, only how many letters. `tt` in the place of `t` records it. Passwords, codes and card numbers are never recorded, provided the field says so with `secure` or `purpose`. The answers of servers stay out too, and you write them into the test. The names of views are in there: when you name a row after a person, so is that person.

Fingers that draw, swipe a row aside or pinch are not recorded yet.

Without `bone replay` a test can also play a recording as it is: `t.play(text)`.

All of this exists only in a development build. A finished app has nothing in it that listens, measures or records.
