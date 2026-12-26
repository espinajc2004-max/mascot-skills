# Mascot rules

These rules are corrections. One mascot was made for a whole app, more than sixty screens, and its owner looks closely. Every
rule here is something that was sent back, written down so that nobody has to say it twice.

Read them before you design. Go through the [last check](#the-last-check) before you show anything.

## The twelve that matter most

1. **One place, one picture.** Every screen gets a pose of its own. Never the same picture twice, not mirrored, not recoloured.
2. **He stays himself.** Body, colours, markings, proportions and material are the same in all of them. Only the pose, the face
   and what he holds are new.
3. **Movement comes out of Blender.** Every moment of it is the whole body, rendered. Never a cut-out arm, tail or prop that
   turns on top of a finished picture.
4. **A hand really holds.** The thing goes through the hand. It never floats in front of it.
5. **Short arms.** Bring the thing to the hand. Never stretch the arm to the thing.
6. **The eyes of a costume are fixed.** Open, straight at the viewer, the same everywhere. The one inside makes the faces.
7. **No live text or numbers on a 3D thing that moves.** They always look stuck on.
8. **Places are rendered too,** in the same light as he is. No code gradients or flat shapes behind a 3D mascot.
9. **People come first, he comes second.** Their list, their words and their buttons get the room. He can be put away.
10. **He holds a thing the way a person does.** Ask how you would hold it, standing like that, and only then write the angle. Not across the
    picture because there is room, not aimed at us like a needle. And he has a front of his own: when he is turned, all of him is, hands, tool,
    knees, toes, and the one on the screen. See [turned.md](turned.md).
11. **Shown together means made together.** Light and dark, left and right, phone and desktop: the same outfit, the same things, the same
    pose. Only the light changes.
12. **Look at it yourself, big and small, before you say it is done.** One fault found means: look for the same fault everywhere.

## Before you make anything

| Sent back | Right |
| --- | --- |
| The same waving picture on three screens | Keep a table: screen, what happens there, pose, what he holds, face, movement. A line that is already in it is taken |
| A pose that has nothing to do with the screen | Start with what the person does there, and let him do the same or answer it: the clock is running, so he drifts in a swim ring; it did not save, so he holds the two ends of a cable |
| A reference copied line by line | A reference shows the *kind* of thing. Take one idea from it and make it from your own product. "Like that running app" means: something that people want to share. It does not mean a map with a route |
| A stick in one hand and a phone in the other | One thing per picture. If there have to be two, they belong together, like the two ends of one cable |
| A success, but no failure | Every flow needs its good end, its bad end, its empty state and the "you missed it". Each with a pose of its own |

## The character

| Sent back | Right |
| --- | --- |
| He looks past the person who uses the app | In an app he faces the viewer: no turn, the camera about 6 degrees above. He is turned when what he sits on, drives or stands next to is turned, and in posters |
| A tail or an ear stuck on, with a line where it starts | Everything that is part of him grows out of him: one shape, one fur, soft where they meet. Look at the seam big |
| Sticky notes, badges and buttons that hover over the fur | They lie on the skin and lean with it |
| His head as an app icon, small and with a border | The whole head from the front, so big that it fills the tile. No body, no text, readable at 16 pixels |
| "Unique" that became another character | Unique is the pose, not the species. If two pictures next to each other could be two mascots, it is wrong |
| His fin, his ears or a scarf lean over his face | What trails leans back, away from where he looks. When he looks the other way it is on the other side |
| A hat that hides what he is known by | The fin, the ears or the horns come out at its top, or the hat sits behind them |

## Arms and hands

| Sent back | Right |
| --- | --- |
| Long arms, to reach a sign, a medal or a cord | For a body 2 wide: about 0.7 from the shoulder to the wrist, at most 1.25 to the tip of the hand. Make the prop smaller, or move it closer to the body |
| A small arm next to a big sign: also looks long | The size of the prop changes how long an arm looks. A board is at most as wide as his body |
| The bell, the pencil and the telescope lay in front of an open paw | A plush hand closes: a fist with a small thumb, and the thing goes in on one side and comes out on the other |
| The handle was hidden, the thing seemed to grow out of his belly or his mouth | You can see all three: a piece of the thing, the hand, and the thing again |
| Both hands somewhere near the board | They hold its lower corners, from the front. On a rim or an edge they lie over it |
| A thin cord or chain in a big paw | Give it a ring or a loop that a paw can hold, and hang the cord on that |
| The prop hid his eyes or his smile | Nothing in front of a face, ever |
| He faces us, his rod lies across the picture | It goes up in front of him, `aim(up=64, across=16)`. Or all of him is turned, and it goes ahead, `aim(up=20)` |
| He faces us, and his pencil is aimed at us like a needle, "because he looks there" | A rule taken to the letter. Nobody holds a pencil at somebody. Beside him, tip up and leaning out, or its tip down on the paper |
| The coin he shows us was behind his hand | What he shows is in front: thumb on its face, palm behind it |
| White fur next to the glove, where no palm is | The pale palm is only on the inside of the hand. The edge of the hand has the colour of the arm |
| The bell looked stabbed into his fist | Seen from its end, a handle in a fist looks like that, also when it is right. Turn the hand until you see the handle on both sides. Still not convincing? Take the thing away and let him wave. An empty hand is better than a doubtful grip |

Test every grip from the front, from the side (30 degrees) and at 64 pixels.

## Eyes and faces

| Sent back | Right |
| --- | --- |
| The eyes of the suit looked left, up and at the prop, another way on every screen | It is a costume, it does not look around. Same lids, same direction, same size in every picture and on the icon. When he is turned they turn with the head, like buttons on a coat |
| The same smile twenty times | The one inside shows what is going on, and differently each time: proud, sleepy, one eye closed, tongue out, stars, worried |
| Everybody blinks at the same moment | Each has his own rhythm. A blink lasts 100 ms and never falls on the big move |

## Turned to the side

Most of what was sent back on the day of the landing page had to do with this, so it has a page of its own: [turned.md](turned.md).

| Sent back | Right |
| --- | --- |
| The head was turned, then the body, then the hands and the rod, then the feet, then the soles: one round for each | One number turns all of him. Write down the angle of everything that has a front, before you build |
| Soles like two faces that look at us | A sole is under the foot. You see it because the toes go up |
| The phone is turned, the mascot on its screen is not | He is on the glass, and the glass is turned |
| Three phones, and one of the outer ones looks out of the picture | They look at the one in the middle |

Never flip a picture to get the other side. Build him the other way round: the light stays in the upper left.

## Shown together

| Sent back | Right |
| --- | --- |
| Sunglasses in the light theme, none in the dark one | One recipe with a switch for the light. Outfit, things, pose, size and place are the same to the pixel |
| Two of him left and right of a film, and both fins lean the same way | Each leans back from where he looks, so the two are opposite in shape and the same in everything else |
| Next to the cards he is higher than they are | His feet are on the line of their lower edge |

Put the two next to each other and go from one to the other: hat, glasses, hands, thing, fin, feet, words, buttons. A difference that is not
light is a mistake, also when each of them alone is lovely. [How to make a pair](../../mascot-motion/references/page.md#shown-together-made-together)

## Things and numbers

| Sent back | Right |
| --- | --- |
| Dates painted on the round windows of a submarine. When it moved, they slid | The page keeps its own numbers, in one straight, quiet row. He goes *to* the number: he sails under the day that you pick and lifts it with his fin |
| A submarine that was simply mirrored to turn round | Render the turn. Light and lettering must not change sides |
| A person standing on the vehicle like a sticker | In it: the far side, then he, then the near side, then his hands on the rim. All out of the same render |
| Words on his sign that wobble | If words from the page lie on something he holds, that thing does not move at all |
| Words on a rendered button that are soft | Render the button without them. The page writes them on it, and both swing as one |
| A phone that nobody took for a phone | How thick its metal edge is, keys, camera, a thin black frame. See [screens.md](../../mascot-props/references/screens.md) |
| Things that hang in the air | They stand in something, with a heap round the foot, a shadow and a place behind them |
| He swims, and nothing carries him | A swim ring, a board, a boat. Or people think that he drowns |
| A lamp whose light is a triangle with sharp sides | Soft at the sides, and weaker on its way |

## Movement

| Sent back | Right |
| --- | --- |
| "It looks as if another picture was laid on top, and only that one moves" | Every moment is the whole of him, rendered: one body, one fur, one shade. In mascot-skills: `--film` |
| The bell swung, the hand did not | Hand and thing are one: one joint, one number, in every moment |
| The hands did not meet when he clapped | Things that touch are rendered at the moment when they touch, and they stay there for a quarter of a second |
| Fur that shimmered from picture to picture | Hair is scattered once, at rest, and carried along. Same camera, same light |
| On the way up the gum of the mouth showed through his hand, for a tenth of a second | The hand goes round the face: out to the side, or towards the viewer. Look at every single moment big, also those that last 70 ms |
| It moved, but it was dull | Get ready, act, stay, spring back. Then the whole body answers the hit |
| A fin and an arrow that swam backwards | Whatever has a front points the way things go: to the right for "next" |
| The light went on before he had pulled the cord | The world reacts at the moment of contact, not when the film starts |
| Everybody moved the same way | Each pose has a movement that only makes sense for it |

The one that was liked at once, a pair of cymbals: ready (the arms go back a little) 300 ms, rest 70, two moments on the way of 70 each,
**hit** 230 with the eyes shut and small lines of noise, springs back 95, hits again 230, and home. At each hit the whole body goes
up by 1.4 % and leans 1.4 degrees, then 1.2 to the other side, then it is still.

## Places and colour

| Sent back | Right |
| --- | --- |
| Gradients and flat hills behind a furry 3D figure | Render the place with the same lights: clay hills, water, sand. A calm part where the words go |
| A big sun in the corner | It says "clip art" and takes the eye. Light comes from the sky |
| Every colour everywhere | 60 % quiet, 30 % from his body, 10 % from the accent that he carries. A warning colour only for what went wrong |
| A dark mode that was the light one with a black page | The place at night, and he a little darker with it |

## On a screen

| Sent back | Right |
| --- | --- |
| He took a third of the screen, the list got the rest | At most a quarter for him at the top of a working screen. Full size only for a moment: done, missed, welcome |
| Lovely with three things in the list, a mess with thirty | Design the full one as well: 24 todos, 80 ahead, long names. Then group, count and fold |
| No way to get him out of the way | One pull or one press puts him away, and a small sign of him stays: a fin at the edge |
| Icons and a font out of the standard box next to a figure like him | A round, heavy font that fits his shape, and icons out of his world: a submarine for what is ahead, a fish for the week |
| Dates in a clever form that somebody has to work out | Name and number of the day in one straight row, today marked. He may play with it, he may not hide it |
| Settings as one more tab at the bottom | The bar is for what people do every day. Settings are behind the button at the top |
| A picture to share with the tail cut off | Everything inside, with air round it, in every format |

## Words

- Few. A title of one to three words, one line below it. The picture says the rest.
- What it says is what it does: "Try again", not "Oops! Something went wrong".
- Success, error and empty states in the same short voice. He is the feeling, the words are the fact.

## When you are corrected

1. **Fix what was named, first.** Then look for the same fault in everything else, without being asked. Somebody who has to
   point at the second one has lost trust.
2. **What was liked is closed.** Do not touch it, also not to make it better.
3. **Send it as soon as one is right,** and say which ones are still coming.
4. **Never explain a fault away.** If you have to say why it looks odd, it looks odd.
5. **Write the new rule down here,** with what was wrong and what is right.

## The last check

Look at each picture and each film, big and as small as it will be.

- [ ] Is this pose on any other screen? Would the picture still make sense on another one? Then it is not special enough.
- [ ] Next to the first picture of him: is it the same one?
- [ ] Cover the prop with your thumb. Does the arm look right without it, or was it stretched to get there?
- [ ] Follow the thing through the hand: in, held, out.
- [ ] Would you hold it like that, standing there? Do we see at least half of it?
- [ ] `--around`, the view from above: nose, hands and toes go the same way, and what he uses is on that side of him. No `NOTE` is left.
- [ ] What trails leans back, soles are under the feet, neighbours look to the middle.
- [ ] Shoulders, tail, ears: any edge where two furs meet?
- [ ] The eyes of the suit: straight at you?
- [ ] In a film: only what moves changes, and nothing comes apart at the widest moment. (`check.png`)
- [ ] Anything cut off? Fin, tail, confetti, a word?
- [ ] Is there a number or a word on something that moves?
- [ ] The place: rendered, calm behind the words, no sun, light from the same side?
- [ ] Light and dark, left and right, phone and desktop next to each other: is the light the only difference?
- [ ] Thirty things in the list, a long name, dark mode, the smallest phone.
- [ ] Would its owner say "that looks stuck on" anywhere? Then it is not finished.
