# The app that checks itself

It tries the calls and views of Bone Native one after the other, without a person, and writes a line for each. The tests of the framework use a pretend phone. This one runs on the phone's own side.

```sh
bash tools/check_phone.sh android     # on an emulator that runs
bash tools/check_phone.sh ios         # on a Mac, on a simulator that runs
```

It builds the app with all kits, starts it, films it and prints what is not `ok`. Then `build/check/android` or `build/check/ios` has:

| | |
|---|---|
| `report.txt` | all lines |
| `film1.mp4`, ... | the numbered pages. Android begins a new film after three minutes |
| `end1.txt`, ... | the phone's log each time the app ended or hung without being asked, with a picture when it hung |
| `server-report.txt` | the lines once more, as the app sent them |

## The lines

- `ok NAME`
- `wrong NAME: reason`
- `skipped NAME: why`. It needs a person, an account or a real phone
- `asks: ...`. The script does this for the app: a tap, a dark screen, another place
- `done: 210 ok, 0 wrong, 14 skipped`. When this line is missing, the check is not complete

Each step has its time, so one that hangs costs only that. When one ends the app, the script starts it again, and it goes on with the next one. `last.crash` ends it on purpose.

## The pages

What only an eye can judge has a page, with a number, a name and a line that says what one should see. Read that line, and look below it. An `ok page 12` in the report only says that the app went on, unless the page can tell more, as the film, the
map and the web page do.

## By hand

`bone run examples/check` works too. Without the script all steps are skipped that need one, and without `python3 examples/check/server.py build/check/hand` those with the internet.

## Add a step

1. Put a `Step` into the list of its file: `data.blood`, `net.blood`, `phone.blood`, `touch.blood`, or `a_page` in `pages.blood`.
2. Start it in the function `..._begin` of that file.
3. End it where the answer arrives, with `s.pass()`, `s.ends(right, "why not")` or `s.skip("why")`.

The kits are in `kits_plain.txt` and `kits_native.txt`, because the app must also build without them.
