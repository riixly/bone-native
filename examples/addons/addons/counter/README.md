# counter

The phone's own control for counting up and down, as a view: a `UIStepper` on the iPhone, a `NumberPicker` on Android. In Blood alone, and it needs no permission.
It is also the example of an add-on that makes a view.

    v.own_view("many", "counter.stepper", "[${s.many},0,10]", bone.Style {}) { move n => .Counted(n) }

`args` are the number, the least and the most. The news are the new number, `[4]`: `n.numbers()` reads it. Without a size in the style it is as large as the phone
makes it.
