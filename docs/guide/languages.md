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

## Dates, numbers and money

The phone writes these itself, in the language of the app and with the region and settings of the person.

```blood
v.text("date", v.date_text(s.at), bone.BODY)                  // 28 Dec 2026, 28. Dez. 2026
v.text("time", v.time_text(s.at), bone.BODY)                  // 7:30 PM, 19:30
v.text("ago", v.ago_text(s.at), bone.BODY)                    // 3 days ago
v.text("number", v.number_text(1234.5, 1u32), bone.BODY)      // 1,234.5 or 1.234,5
v.text("part", v.percent_text(0.25), bone.BODY)               // 25%
v.text("price", v.money_text(bone.Money { units: 1299, currency: "EUR" }), bone.BODY)
for i in v.sort_names(names) { v.text("n$i", names[i], bone.BODY) }
for i in v.find_names(names, s.typed) { v.text("f$i", names[i], bone.BODY) }
```

- A moment is in milliseconds since 1970, as `v.time()` gives it. `v.date_text(ms, .Full)` writes the weekday too; `.Short`, `.Long`, `.DayMonth`, `.MonthYear`, `.Month`, `.Weekday` and `.WeekdayShort` are the others. `v.when_text` has date and time, and `v.day_text` takes a `bone.Day`, such as a birthday, which belongs to no time zone.
- Money is counted in the smallest coin and never as a fraction: 1299 is 12.99 euros, but 1299 yen. `plus`, `times` and `split` calculate with it without losing a cent.
- `cmds.read_number(s.typed)` and `cmds.read_money(s.typed, "EUR")` read what somebody typed, and give `.None` when it is no number. `v.number_typed` and `v.money_typed` write one to begin with in a field.
- `sort_names` gives the places of the names in the order of the language, `find_names` those that contain what was typed, without regard to accents.
- `w.number` above needs no phone, but knows only the language and not the person's settings.

In a test the texts are always the same plain English: `28 Dec 2026`, `7:30 PM`, `3 days ago`, `1,234.5`, `25%`, `EUR 12.99`. `t.region(",", ".")` lets a test type numbers as in Germany.

## Names and questions of the phone

Two kinds of names are for the phone itself: `CFBundleDisplayName` is the name below the icon, and `NSCameraUsageDescription` and its like are what the iPhone says when it asks for something. Write them into the same files.

[`examples/words`](../../examples/words/app.blood) speaks English, Arabic, Spanish and Polish. `python tools/words.py check my-app` looks for mistakes without building.
