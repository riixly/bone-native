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
| `t.language("de")` | another language |
| `t.text(path)`, `t.has(path)`, `t.called("share", ..)` | what is to be seen, and what the phone was asked for |

After each step a test also draws the page anew and compares: a change that did not reach the screen makes it fail.

## Pressing everything

```blood
test "whoever presses everything finds no mistake" {
    let t = bone.Test.open<State, Msg>(State {}, draw, on)
    t.wander(200)
}
```

`wander` presses 200 times whatever is there, waits, turns the phone and changes to dark. It finds crashes that nobody thought of.
