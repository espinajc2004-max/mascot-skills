# When something looks wrong

| What you see | Why | What to do |
| --- | --- | --- |
| The eyes are half covered with hair | the fur is long for the size of the face | shorter `length`, or `size=1.15` for the face |
| The eyes look stuck on | they stand on a steep part of the body | move the face down, or make the body flatter in front |
| It looks angry or bored | the lids or brows are low | `drop=0`, or no `lid`; mood `cheer` instead of `calm` |
| It has no form, only colour | root and tip are too close, or it is nearly white or black | a lighter tip, `low=(root, tip)` for the feet, a dark blue instead of black |
| The fur is darker or more orange than its hex | light goes from hair to hair and gets deeper | take the root lighter than the colour you want |
| Dark specks in a patch | hair is very short there and the skin shows | a longer `length`, or `skin="#hex"` |
| A hat floats, or cuts into the head | it was placed with a size of your own | `m.wear(hat, body, z)` measures it; change only `z` and `lean` |
| `NOTE hat: the head comes through` | the rim is too low on a wide head | a higher `z`, less `lean` |
| A button or a badge sinks in the fur | it lies on the skin, below the hair | `p + n * length * 0.6` from `body.at()`, and `bare=True` |
| You see a line where the arm meets the body | it is a shape of its own with its own fur | `body = m.limb(body, ...)` before `m.fur(body, ...)`, and a wide `soft` |
| Arms look like sticks | too thin or too long | a radius of 0.23 or more, at most 0.9 long, the hand as thick as the arm |
| The body has a seam or a dent | parts are joined too hard | a bigger `soft` in `join()`: 0.3 to 0.5 for bodies |
| It stands on a point | nothing cut it off | `.flat()` at the end of the body |
| A part is missing | it is behind something, or outside its own box | for a Shape of your own, make `lo` and `hi` bigger |
| `nothing of the shape is at x=..., z=...` | `front()` and `at()` were asked for a place beside the body | go closer to the middle; the message says how far the body goes |
| `RecursionError` | a Shape whose function uses the name that it is given to: `body = Shape(lambda ...: body.fn(...))` | `body = body.shaped(lambda d, X, Y, Z: ...)` |
| Glass is grainy | few samples, and much behind it | `--samples 40` for this picture; without fur that stays fast |
| It looks like plastic, or like a toy that nobody made | one smooth look all over | a second one on the same body: cloth on vinyl, metal on clay, a bit of fur |
| It stands like a figure on a shelf | it is straight | `m.tip(lean=10, spin=-15)`, one foot off the ground, the arms not alike |
| A floater looks as if it fell short of the ground | it hangs too low | 0.3 to 0.5 of air under it, and `--ground` for the shadow that shows it |
| The picture is empty or crashes at once | an old Blender | 4.2 or later; `python scripts/doctor.py` says which one is used |
| Puppet: headphones or a scarf lie on top of everything | they go round the body on both sides | `m.part("headphones", pin=..., cut=True)` |
| Puppet: an arm drags something along that it does not hold | it passes in front of it | another pose for the arm, or that thing in a `part` |
| Puppet: the hand is in the wrong place when it waves | the limb was rendered all the way up or down | render it out to the side, in the middle of what it has to do |
| Fingers hide the lettering | the hand is too far toward the center | place the palm behind the side edge and curl the fingertips forward, as in [the sign grip](hands.md) |
| A handle floats beside the fist | a bad grip point or too much depth offset | adjust `by` in prop space and reduce `out`, then check the side view |
| A face in a costume cannot smile | the hood reacts instead of the wearer | give the hood eyes a fixed mood and let the inner face use the requested mood |
