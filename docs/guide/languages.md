# Languages

Put a folder `words` into the app, with one text file for each language: `en.txt`, `de.txt`, `pt-br.txt`.

```text
# words/en.txt
language = English
title = Shopping
hello = Hello, {name}!
items.one = {n} thing to buy
items.other = {n} things to buy
```

```blood
let w = v.words()
v.text("title", w.say("title"), bone.TITLE)
v.text("hello", w.say_with("hello", [("name", "Ada")]), bone.BODY)
v.text("items", w.count("items", s.count), bone.BODY)
```

- What stands before the first `=` is the name, what stands behind it is shown. `\n` begins a new line.
- `say_with` fills in what is in braces. Whoever translates may put it anywhere in the sentence.
- `count` takes the plural that the language has: English needs `one` and `other`, Polish `one`, `few` and `many`, Japanese only `other`. A file that lacks one is a mistake when building, and the message says which.
- `w.number(1234.5, 1u32)` writes a number as the language does: `1,234.5` or `1.234,5`.
- `cmds.words()` is the same in `on`.
- A name that is misspelled in the code stops the build. A text that is not translated yet is shown in the main language.

The main language is `CFBundleDevelopmentRegion` in `Info.plist`, else English.

## Which one is shown

The app begins in the first language of the person that it has. Android 13 and the iPhone also have a setting for each app, and your app may have one:

```blood
for l in bone.languages() { v.button(l.tag, l.name, .Speak(l.tag.clone()), bone.Style { padding: 10.0, color: v.ink() }) }
```

```blood
cmds.choose_language("de")
```

The phone remembers it. `cmds.choose_language("")` follows the phone again.

For Arabic, Hebrew and others that run from the right, begin `draw` with `v.rtl(v.env.rtl)`.

## Names and questions of the phone

Two kinds of names are for the phone itself: `CFBundleDisplayName` is the name below the icon, and `NSCameraUsageDescription` and its like are what the iPhone says when it asks for something. Write them into the same files.

[`examples/words`](../../examples/words/app.blood) speaks English, Arabic, Spanish and Polish. `python tools/words.py check my-app` looks for mistakes without building.
