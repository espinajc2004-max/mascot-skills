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
| In a movement one part looks laid on top of the rest | it is: an arm, a tail or a prop was cut out and turned | render it as a film, [films.md](../../mascot-motion/references/films.md): every moment the whole mascot |
| Fur shimmers while it moves | the moments were rendered one by one with `--pose`, so the hair was scattered anew each time | one `--film`. And no random numbers without a seed in the recipe |
| The thing and the hand come apart when it moves | they turn about different points | the same `swing()` with the same shoulder and number for both, or `m.hold()` |
| `NOTE arm-right runs 0.11 into gum`, or another colour shows through the hand in one moment | on its way the hand goes through the mouth, the hat or a prop | less far, further out, or round the front with `swing(..., across=20)`; then only that moment again, `--only 2` |
| The white of the palm smears, or turns into a dark smudge, in one moment | the hand was slid away, and its arm did not turn with it | elbow, hand and thing all through `swing()`, with one shoulder and one number |
| The hand is open and the handle lies in front of it | a paw with a prop at its wrist | `fist()` at the point where the handle is, see [A fist round it](hands.md#a-fist-round-it) |
| The arm looks far too long | the prop is too far away, or too big | bring it closer to the body and make it smaller; 1.25 at most from the shoulder to the tip |
| A costume that stares at things | the outer eyes got `look_at` or a mood | the same fixed eyes in every pose; only the inner face changes |
| A number or a word looks glued on | it is laid over a 3D thing that moves | let the page show it in a calm place, and let the mascot go to it or point at it |
| `NOTE rod in arm-right points 28 degrees away from where he looks` | it was laid where the picture had room | how would a person hold it? Turned: ahead, `aim(up=20)`. Facing us: up, `aim(up=64, across=16)`. [turned.md](turned.md#first-how-would-you-hold-it). A barbell or a pole to balance with: `m.across = True` |
| `NOTE ... is aimed at the camera like a needle` | "he looks there, so it points there", taken to the letter | lift it, `aim(up=66, across=26)`, or lean it out, `aim(up=14, across=38)`. Or turn all of him, `--turn 40` |
| Turned, he looks right, from the front he looks odd (or the other way round) | the pose was made for one camera | `--around`, and mend what is wrong from above |
| Hands, tool or feet still face us when he is turned | they were placed by looking at the picture | build all of him straight ahead, then one number turns the lot |
| The fin or the ears lean forward | they were built for the other side | `f = -1` on their x when he looks the other way |
| A hand in front of the opening of a costume is bald, with a white edge | up to version 1.4 the fur took it for the edge of the opening | it is mended in 1.5. With your own copy of the library: take the new `build.py` |
| Feet that hang lower than the ground have no fur | what is under `z = 0` is cut | `m.tip()` once, also without numbers |
| The tail or the fin ends in a straight line | the picture is cut there | look at the alpha along all four edges: it has to be 0. Then a wider frame |
| Two of him are seen when he breathes | the second picture does not cover the first | only what grows, or only what is inside his outline, [page.md](../../mascot-motion/references/page.md#he-is-alive) |
| A material of his turned up on another thing | both materials have the same name | a name of its own for each: Blender gives back the first one it finds |
| A film touches the edge of its picture | it jumps higher or reaches further than the frame | the NOTE of `publish.py` says so: less `up` in `play`, or `--film` again with a new moment, which makes the frame bigger |
