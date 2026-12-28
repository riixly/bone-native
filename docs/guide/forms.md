# Choices and forms

All parts here take their look from the [theme](theme.md), and every line is at least 44 points high.

## A checkbox

```blood
v.checkbox("terms", "I have read the terms", s.agreed, bone.Style {}) { on => .Agree(on) }
```

## Round choices, of which one counts

```blood
v.choices("size", "Size", ["Small", "Medium", "Large"], .Some(s.size), bone.Style {}) { n => .Size(n) }
```

The second argument tells a screen reader what they are about. `.None` instead of `.Some(..)` means that nothing is chosen yet.

## A line that opens a list

```blood
v.dropdown("land", bone.Dropdown { label: "Country" }, ["Austria", "Malaysia"], s.land, bone.Style {}) { n => .Land(n) }
```

It opens the phone's own menu, with a tick at the present choice. `placeholder` stands there while `s.land` is `.None`.
