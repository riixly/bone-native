# Your own tests

Tests run without a phone, in the file `app_tests.blood`:

```blood
test "a name is saved" {
    let t = bone.Test.open<State, Msg>(State {}, draw, on)
    t.type_text("page/new/draft", "Milk")
    t.tap("page/new/add")
    assert t.app.state.items.len() == 1
    assert t.text("page/items") == "Milk"
}
```

`bone test` runs all of them, `bone test -k "a name"` those with these words in their name.

A path is the name of a view with those of the views around it: `page/new/add`. In a list it has the number of the row: `page/items/3/row/line`. `t.sketch()` gives the whole screen as a text, when you do not find something.

| | |
|---|---|
| `t.tap(path)`, `t.hold(path)` | presses, also long |
| `t.type_text(path, "Ada")`, `t.submit(path)` | types, and presses the return key |
| `t.flip(path, true)`, `t.slide(path, 0.5)` | a switch, a slider |
| `t.back()`, `t.swipe_back(path)`, `t.pull(path)` | going back, pulling down |
| `t.scroll_to(path, 500.0)` | scrolls |
| `t.wait(3000.0)`, `t.settle()` | lets time pass, lets springs come to rest |
| `t.reply("http", 200, "body")`, `t.fail_fetch(.Timeout)` | answers a request, or does not |
| `t.reply("storage", 200, "text")` | what was saved before |
| `t.news("opened tea")` | news of the phone |
| `t.open_link("myapp://song/12")` | a link opens the app, see `read_link` |
| `t.away(60_000.0)`, or `t.leave()` and `t.come_back()` | the person goes to another app for a minute |
| `t.set_clock(2026, 12, 24, 18, 30)`, `t.time_zone(-480)` | date and time, and the minutes east of London |
| `t.large_text(2.0)` | letters twice as large, as chosen in the phone's settings |
| `t.picture_loads(path, false)` | a picture does not load |
| `t.spoken()` | what a screen reader says, stop by stop |
| `t.language("de")` | another language |
| `t.choose("Delete")`, `t.choose_at(0)` | an answer to `cmds.ask`, or a line of a menu, by its words or its place |
| `t.play(text)` | does what `bone dev` has [recorded](developing.md#recording-a-test) |
| `t.text(path)`, `t.has(path)`, `t.called("share", ..)` | what is to be seen, and what the phone was asked for |

After each step a test also draws the page anew and compares: a change that did not reach the screen makes it fail.

It also fails when the app calls something that no phone knows, such as `cmds.call("sound", "plya", "[]")`, and prints which. An app with parts of its own in Swift or Java may use any name for those.

## What a screen reader says

```blood
test "large letters, and what a screen reader says" {
    let t = bone.Test.open<State, Msg>(State {}, draw, on)
    t.large_text(2.0)
    let said = t.spoken()
    assert said[0] == "Shopping, heading"
    for words in said { assert !words.starts_with("(no name)") }
}
```

`spoken` follows the rules by which Bone Native tells the phones what a view is: first the name, then what it is and how it stands. The phones say it in their own words and language. A test does not replace trying VoiceOver and TalkBack once yourself.

## Names for tests on a phone

Tools such as Apple's XCUITest and Android's UiAutomator find a view by a name that does not change with the language, and that no screen reader says:

```blood
v.button("add", "Add", .Add, bone.Style { padding: 8.0 })
v.test_name_of("add", "add button")
```

`v.test_name("title")` names the view that is open. On the iPhone it is the `accessibilityIdentifier`, on Android the resource name: `By.res("add button")`. Your own tests find it too, with `t.tap("#add button")`. The names stay in the finished app, so do not put anything secret there.

## Pressing everything

```blood
test "whoever presses everything finds no mistake" {
    let t = bone.Test.open<State, Msg>(State {}, draw, on)
    t.wander(200)
}
```

`wander` presses 200 times whatever is there, waits, turns the phone and changes to dark. It finds crashes that nobody thought of.
