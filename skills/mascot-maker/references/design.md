# What makes a mascot good

Learned the slow way: most of the first versions were sent back.

## One of everything

One shape, one colour, one thing. People remember "the strawberry with the chef's hat". They do not remember a creature
with three features and a scarf. When you want to add something, first try to take something off.

Start from what the product does for somebody, not from an animal. "Developers explain their bugs to a rubber duck, so
it is a duck, and it has a magnifying glass" is a mascot. "A cute fox" is clip art.

Give it a name and one trait of character. The trait decides the pose, the eyes and later how it moves: proud, sleepy,
loud, shy, too helpful.

## Explore a brief or keep a character consistent

For a set of new ideas, change the silhouette and how each one acts. Imagine three guides for a language app.

| Guide | Outline and materials | When a word is learned |
| --- | --- | --- |
| A shy hermit crab | Low and wide, smooth shell, two short claws | Peeks out and offers a flashcard |
| A pocket radio | Rounded square, vinyl case and a bright screen | Its antenna springs up and the screen smiles |
| A cloud that collects vowels | Floating tufts of wool with a long ribbon | Unrolls the ribbon to show the new word |

Imagine each one as a shadow. If they look interchangeable, change the biggest mass, where the weight sits
or how the character moves. Adding another accessory rarely fixes the outline.

For a family, share a visual rule such as eye highlights, soft edges and the same studio lighting. Give each
member a different outline and role. For one character in several scenes, preserve the body and face code.
Define a pose table for wrists, feet and props. A useful sequence is greeting, doing the job, then reacting
to the result. See `sindi.py` for a letter delivery and `buko.py` for a wearer inside a costume.

## Which body

Choose the body by what it has to do, not by which animal it is.

| It has to | Body | See |
| --- | --- | --- |
| be small, or one of a set | a lump: one shape, no arms | `presa.py` `balyena.py` |
| have a story and change its face | a furry suit with somebody smooth inside | `itik.py` |
| dance, wave, hold up signs | a creature with arms and feet | `tugtog.py` |
| run, jump, and wear something new every month | a toy: a round smooth body, short legs, suits to change | `kalaro.py` |
| be calm, light, of the night or of the air | no feet: it floats, and its shadow lies under it | `multo.py` `ulap.py` |
| be a sign that is alive: a streak, a score, a drop | one shape without arms or feet | `siga.py` |
| be the product | the thing itself with a face: a parcel, a glass, a book | `kahon.py` `halo.py` |
| answer, work, know things | a hard shell and a face made of light | `telebot.py` |
| do many things at once | many arms, each with something in it | `pugita.py` |
| go slowly, guard, carry | four feet, the head in front | `ipon.py` |
| sit on an edge and wait, with a tool in both hands | legs in three pieces, hands that close, toes and soles that show which way he is turned | `kokak.py` |

Feet are for who goes somewhere. Without them it is gentler, and simpler to put on a page: nothing has to stand on a line.
A floater wants a hem or a flat underside (`shaped()`, `flat(0.7, 0.3)`), and about 0.3 to 0.5 of air below it. On a page it goes
up and down by itself.

A toy is nearly all head. Its suit goes over all of it, with a thick soft edge round the face, and shows with one or two big
things what it is: the husk of the corn, the fin of the shark, the pot of the cactus. Tip it (`m.tip()`): a toy that stands
straight is a figure on a shelf, one that leans 10 degrees is going somewhere.

## Proportions that work

A body is 2 units wide.

| | |
| --- | --- |
| Height | 2.2 to 3.2. A lump is wider than it is high, a creature a little higher |
| Head | half of the whole thing, or all of it |
| Eyes | a little over the middle: 55 to 65 % of the way up, 72 % at most, `apart` 0.45 to 0.6. Higher and wider apart looks like an insect |
| Mouth | close under the eyes and small, unless a big mouth is the point |
| Arms | short and plump: at most 0.9 from the shoulder to the hand, a radius of 0.23 to 0.3, the same all along, plush hands or none. Long thin arms look like sticks, and raised hands stay below the top of the head |
| Feet | big, close together, flat on the ground |
| Hat | as wide as the head (`wear()` measures it), a little crooked (`lean` 4 to 8), never down to the eyes |

## One skin

Arms, legs, ears and tail grow out of the body. The fur runs on from the belly to the hand without a line, as on a plush
toy that was sewn from one piece. Two shapes that touch, each with its own outline, look like a stick man with parts
glued on, however good the fur is. That is what `m.limb()` is for; `join()` with a wide `soft` does the same for a part
that never moves.

## Eyes

They are what people look at. Always in the round, dark, wet, with light in them. Never flat shapes laid on the face, and
no stars or sparkles as pupils: that reads as a machine made it.

- `bead` for lumps and for whoever is inside a costume. `glow` puts a colour in the lower half; take one that is far from
  the face colour (cyan on blue, orange on yellow).
- `goggle` for monsters: a white ball and an iris that is the opposite of the fur.

## Fur

- The tip is much lighter than the root; that is what makes it look soft. Without a tip the library makes one.
- 0.08 to 0.12 long for lumps and costumes, 0.13 to 0.2 for monsters. Longer hides the shape, and turns to mush small.
- White fur needs a tinted lower half (`low`), or it has no form. Black fur has no form at all: take a dark blue.

## Colour

- Decide it on the page where it will live. It has to stand off the background in the light theme and in the dark one.
- Body, one accent for the thing it has, and white. The accent is across the colour wheel: teal and coral, blue and
  yellow, red and green.
- Several mascots for one product each get their own colour and their own silhouette, and share the eyes, the light and
  the length of the fur. That is what makes them a family.
- A round brown lump is always seen as something else. Give it another shape or colour.

## Costumes

- The opening is a wide oval in the middle of the head, with a thick, lighter edge of fur round it.
- Who is inside is smooth and in a colour that the suit does not have.
- The suit has something of its own that says what it is: a beak over the opening, horns, ears, small eyes.

## It has to be yours

Never copy somebody's character, also not "in the style of" one, or with the colours changed. When the person sends a
picture they like, take the kind of thing from it (round, short arms, a costume, a big mouth) and build that from the
product up. Say so if they ask for the character itself, and offer the original one.

Before you show a design, ask whom it reminds you of. Some traits belong together in people's heads: a round green one
with one eye; a tall blue one with purple spots and horns; a yellow capsule with goggles; a red one with an orange nose;
a grey one with a white belly and pointed ears; a smooth bean whose face is a pale plate with two black ovals; pink and white bears on a colour that smells of fruit. Change the shape,
the colour and the thing it has until the answer is nobody.

## Showing it

For a choice of directions, show complete drafts side by side at equal height. Ask which one to refine when
the decision belongs to the user. When they have already chosen or delegated the choice, finish the requested
assets. If the user likes the body and asks for new hands, keep the body and change the grip.
