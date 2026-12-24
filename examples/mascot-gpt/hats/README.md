# 12 hats and accessories

The first image in each pair is the accessory on its own. The second shows how it sits on a plush mascot. Choose either image for a transparent PNG.

[Wardrobe recipe](../wardrobe.py) · [Fitting guide](../../../skills/mascot-maker/references/library.md#hats) · [Full gallery](../)

| Cap | Beanie | Chef |
| :---: | :---: | :---: |
| <a href="cap.png"><img src="cap.png" width="160" alt="Cap" /></a> | <a href="beanie.png"><img src="beanie.png" width="160" alt="Beanie" /></a> | <a href="chef.png"><img src="chef.png" width="160" alt="Chef" /></a> |
| <a href="worn/cap.png"><img src="worn/cap.png" width="160" alt="Cap on a mascot" /></a> | <a href="worn/beanie.png"><img src="worn/beanie.png" width="160" alt="Beanie on a mascot" /></a> | <a href="worn/chef.png"><img src="worn/chef.png" width="160" alt="Chef on a mascot" /></a> |

| Hard hat | Sun hat | Party hat |
| :---: | :---: | :---: |
| <a href="hardhat.png"><img src="hardhat.png" width="160" alt="Hard hat" /></a> | <a href="sunhat.png"><img src="sunhat.png" width="160" alt="Sun hat" /></a> | <a href="party.png"><img src="party.png" width="160" alt="Party hat" /></a> |
| <a href="worn/hardhat.png"><img src="worn/hardhat.png" width="160" alt="Hard hat on a mascot" /></a> | <a href="worn/sunhat.png"><img src="worn/sunhat.png" width="160" alt="Sun hat on a mascot" /></a> | <a href="worn/party.png"><img src="worn/party.png" width="160" alt="Party hat on a mascot" /></a> |

| Crown | Graduate | Nightcap |
| :---: | :---: | :---: |
| <a href="crown.png"><img src="crown.png" width="160" alt="Crown" /></a> | <a href="graduate.png"><img src="graduate.png" width="160" alt="Graduate" /></a> | <a href="nightcap.png"><img src="nightcap.png" width="160" alt="Nightcap" /></a> |
| <a href="worn/crown.png"><img src="worn/crown.png" width="160" alt="Crown on a mascot" /></a> | <a href="worn/graduate.png"><img src="worn/graduate.png" width="160" alt="Graduate on a mascot" /></a> | <a href="worn/nightcap.png"><img src="worn/nightcap.png" width="160" alt="Nightcap on a mascot" /></a> |

| Headphones | Flowers | Leaves |
| :---: | :---: | :---: |
| <a href="headphones.png"><img src="headphones.png" width="160" alt="Headphones" /></a> | <a href="flowers.png"><img src="flowers.png" width="160" alt="Flowers" /></a> | <a href="leaves.png"><img src="leaves.png" width="160" alt="Leaves" /></a> |
| <a href="worn/headphones.png"><img src="worn/headphones.png" width="160" alt="Headphones on a mascot" /></a> | <a href="worn/flowers.png"><img src="worn/flowers.png" width="160" alt="Flowers on a mascot" /></a> | <a href="worn/leaves.png"><img src="worn/leaves.png" width="160" alt="Leaves on a mascot" /></a> |

## Render a matching pair

Run from the repository root with Blender available as a Python module. Use the same hat name twice. The `only-` prefix renders the accessory by itself.

```bash
python skills/mascot-maker/scripts/render.py examples/mascot-gpt/wardrobe.py --pose only-cap --up 14 --size 448
python skills/mascot-maker/scripts/render.py examples/mascot-gpt/wardrobe.py --pose cap --up 8 --size 448
```
