# Icons

```blood
v.icon("delete", bone.ICON_TRASH, 24.0, bone.CLEAR)
v.icon_button("star", bone.ICON_STAR, "Star", .Save, bone.Style {})
```

There are MORE_UPRIGHT icons, all drawn in one style: lines two points thick on a field of 24 by 24. Only those that your app names are in it.

`v.icon` takes a size and a color; `bone.CLEAR` is the color of the letters. A screen reader passes over it. `v.icon_button` is 44 points wide and high, and its third argument is what a screen reader says.

The names also go wherever a drawing in lines goes: `bone.MenuItem { icon: bone.ICON_COPY, .. }`, `bone.BarButton { icon: bone.ICON_PLUS, lines: true, label: "New" }`. Your own drawing is a text of the same kind, the `d` of an SVG path.

Each name begins with `ICON_`:

**Arrows and signs:** `BACK`, `FORWARD`, `UP`, `DOWN`, `CHEVRON_LEFT`, `CHEVRON_RIGHT`, `CHEVRON_UP`, `CHEVRON_DOWN`, `PLUS`, `MINUS`, `CLOSE`, `CHECK`, `MORE`, `MORE_UPRIGHT`, `MENU`, `REFRESH`, `UNDO`, `REDO`, `SWAP`, `EXPAND`, `EXTERNAL`

**What one does:** `SEARCH`, `PENCIL`, `TRASH`, `SHARE`, `COPY`, `DOWNLOAD`, `UPLOAD`, `SAVE`, `LINK`, `SEND`, `REPLY`, `FILTER`, `SORT`, `SLIDERS`, `LOG_OUT`, `LOG_IN`, `SCAN`, `PIN`

**Places and things:** `HOME`, `SETTINGS`, `PERSON`, `PEOPLE`, `BELL`, `CALENDAR`, `CLOCK`, `MAIL`, `MESSAGE`, `PHONE`, `CAMERA`, `IMAGE`, `FILE`, `FOLDER`, `BOOK`, `CART`, `BAG`, `CARD`, `GIFT`, `TAG`, `MAP`, `PLACE`, `GLOBE`, `KEY`, `LOCK`, `UNLOCK`, `SHIELD`, `GRID`, `LIST`, `CHART`, `WALLET`

**States and media:** `HEART`, `STAR`, `EYE`, `EYE_OFF`, `INFO`, `HELP`, `WARNING`, `DONE`, `BLOCKED`, `PLAY`, `PAUSE`, `STOP`, `NEXT`, `PREVIOUS`, `VOLUME`, `MUTE`, `MIC`, `MUSIC`, `SUN`, `MOON`, `CLOUD`, `BOLT`, `WIFI`, `BATTERY`, `FLAG`
