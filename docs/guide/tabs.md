# Tabs

```blood
let list: Vec<bone.Tab> = [
    bone.Tab { label: "Home", icon: HOME }
    bone.Tab { label: "Letters", icon: LINES, lines: true, badge: "3" }
]
v.tabs("tabs", s.tab, list, bone.TabLook { tint: RED }, { n => .Tab(n) }) { mut v, n =>
    if n == 0 { v.text("home", "Home", bone.TITLE) }
    if n == 1 { v.text("letters", "Letters", bone.TITLE) }
}
```

- `s.tab` is the number of the chosen tab, from 0. The message tells which one the person wants.
- An icon is the path of an SVG drawing on a field of 24 by 24, filled, or as lines with `lines: true`. `picture` takes a picture instead, such as `"asset:home.png"`.
- A tab that was opened keeps its place and what was typed. Give each its own [`v.stack`](pages-and-sheets.md) when it has more than one page.
- A tap on the chosen tab goes back to its first page or scrolls to the top. You do nothing for that.
- A page that shall cover the tabs belongs into a stack around them.
- `badge: " "` is a red spot without letters.

## A row of choices

```blood
v.segments("span", ["Day", "Week", "Month"], s.tab, bone.SegmentLook {}, bone.Style { margin: 16.0 }, { n => .Tab(n) })
```

## The phone's own bar

`bone.TabLook { system: true }` lets an iPhone draw the bar, which from iOS 26 on is a piece of glass that floats above the page. The pages then take the whole screen, and `v.env.bottom` in them is as high as the bar: give it to the last thing in a list as `padding_bottom`. A `Tab` can name one of Apple's symbols (`symbol: "house.fill"`). A `picture` works from the app's assets only, not from the internet.

On Android the bar stays bone's and takes the colors that the person chose for the phone, from Android 12 on.
