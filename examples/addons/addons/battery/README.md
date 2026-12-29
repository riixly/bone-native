# battery

How full the battery is. An add-on in Swift and Java, to show how code goes in that is already written in them. An app with it needs a Swift compiler,
which Xcode has, and a JDK with `javac`. In Blood alone it would need neither.

| Question | Answer |
| --- | --- |
| `battery.get` | `[0.8,true]`: how full, and whether it is being charged. The simulator does not know it |
| `battery.changed` | the same, as news whenever it changes, after the first question |
