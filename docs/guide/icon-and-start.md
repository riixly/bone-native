# Icon and start screen

All of it is pictures in the app's folder and keys in `Info.plist`. The build does the rest, on every computer.

## The icon

Put `icon.png` beside `app.blood`: 1024 by 1024 dots, without round corners. That is enough for both phones. Android cuts it into the shape that the phone uses.

For more, add any of these:

| File | For |
|---|---|
| `icon-front.png` | Android: what stands in front, 1024 by 1024 with a clear background. Only the middle two thirds are sure to be seen |
| `icon-back.png` | Android: what lies behind it. Or a color: `BoneIconColor` in `Info.plist`, such as `#102030` |
| `icon-mono.png` | Android 13: the shape for icons in one color. Without it the build takes the shape from the others, when that is possible |
| `icon-192.png` | the icon for Android 9 |
| `icon-dark.png` | iPhone: the dark look, with a clear background |
| `icon-tinted.png` | iPhone: the look in one color, in greys |

## The start screen

It shows while the app starts, and goes over into your first page. Give it the background of that page, then nothing flashes:

```xml
<key>BoneStartColor</key><string>#FFFFFF</string>
<key>BoneStartColorDark</key><string>#111111</string>
<key>BoneStartLogo</key><string>start.png</string>
<key>BoneStartLogoDark</key><string>start-dark.png</string>
<key>BoneStartLogoWidth</key><integer>128</integer>
```

- Only the first key is needed. Without `BoneStartColorDark` a dark phone has the first color too.
- The logo stands in the middle of the screen, 128 points wide unless you say otherwise. Android 12 and later cut off what does not fit into a circle of 192 points.
- It follows the phone's light and dark, not a setting inside your app.

[`examples/words`](../../examples/words/Info.plist) has all of this.
