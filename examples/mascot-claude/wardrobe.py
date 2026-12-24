"""Twelve hats on twelve little mascots, no two of the same shape, colour and mood in a row.

    <render command> wardrobe.py --pose cap,crown,graduate       on somebody
    <render command> wardrobe.py --pose only-cap,only-crown      the hat alone
"""
from mascot import *

POSE = "cap"
# Three bodies: how high the cheeks and the eyes are, how far the eyes are apart, and where the top is.
ROUND = (((1.02, 1.04, 0.94, 0.94), (0.5, 1.02, 0.92, 0.5), 0.35), 0.88, 1.06, 0.52, 1.96)
TALL = (((1.28, 0.9, 0.84, 0.86), (0.6, 0.98, 0.9, 0.62), 0.45), 1.02, 1.24, 0.48, 2.14)
WIDE = (((0.9, 1.16, 0.98, 0.84), (0.44, 1.12, 0.96, 0.44), 0.35), 0.76, 0.94, 0.58, 1.74)
# hat, how far its rim is below the top, lean, size, body, fur, cheeks, mouth, mood
WHO = dict(
    cap=(lambda: cap("#2468f5"), 0.48, -6, 1, ROUND, "#f47b20", "#ffd0a3", "#ff5a4a", "smile", "calm"),
    beanie=(lambda: beanie("#ff5d73"), 0.48, 5, 1, TALL, "#12a594", "#a4f2e4", "#ff8f7d", "smile", "happy"),
    chef=(lambda: chef(), 0.48, -5, 1, WIDE, "#e8364f", "#ffb3bd", "#ff9d6b", "laugh", "calm"),
    hardhat=(lambda: hardhat(), 0.48, 6, 1, ROUND, "#2f7df6", "#b9dcff", "#ff8fa0", "smile", "wink"),
    sunhat=(lambda: sunhat(), 0.48, -7, 1, TALL, "#ef5f98", "#ffd0e2", "#ff5a7a", "small", "calm"),
    party=(lambda: party(), 0.27, 6, 0.88, WIDE, "#6a4df0", "#cfc4ff", "#ff8fc0", "laugh", "cheer"),
    crown=(lambda: crown(), 0.3, -4, 0.8, TALL, "#2f9e4f", "#bdf0b4", "#ff9a8a", "smile", "calm"),
    graduate=(lambda: graduate(), 0.48, 4, 1, ROUND, "#f5b81f", "#fff0b0", "#ff8a5a", "laugh", "happy"),
    nightcap=(lambda: nightcap(), 0.48, -5, 1, WIDE, "#f08a62", "#ffdcc7", "#ff6a5a", "small", "sleepy"),
    headphones=(lambda: headphones(), 0.85, 0, 1, ROUND, "#7a8bb0", "#e2e9f8", "#ff9fb0", "cat", "wink"),
    flowers=(lambda: flowers(), 0.35, 0, 1, TALL, "#38a8ee", "#cdefff", "#ff9fb8", "smile", "calm"),
    leaves=(lambda: leaves(), 0.25, 0, 1, ROUND, "#f5871f", "#ffdca0", "#ff6a4a", "o", "wow"),
)


def build(m, pose):
    alone = pose.startswith("only-")
    hat, below, lean, size, (parts, cheek_z, eye_z, apart, top), root, tip, cheek, mouth, mood = WHO[pose.removeprefix("only-")]
    if alone:
        m.put(worn(hat(), tall=0.62), size=2, spin=-20, lean=lean)
        return
    (z, *r), (low, *q), soft = parts
    body = ball((0, 0, z), tuple(r)).join(ball((0, 0, low), tuple(q)), soft=soft).flat()
    m.fur(body, root, tip, length=0.1, patches=cheeks(body, 0.52, cheek_z, root=cheek, much=0.5))
    m.face(body, eye_z, apart=apart, mouth=mouth, mood=mood)
    with m.part("hat", pin=(0, 0, 1.7), cut=pose == "headphones"):
        m.wear(hat(), body, round(top - below, 2), lean=lean, size=size)
