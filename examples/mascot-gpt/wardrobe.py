"""Twelve tiny plush coconut drops from the same mold, each with a different hat."""

from mascot import *

POSE = "plain"
LOOKS = {
    "cap": ("#f56826", "#ffc180", lambda: cap("#1b54d8"), 1.42, -6, "calm"),
    "beanie": ("#039e90", "#7bffca", lambda: beanie("#f63e5d", "#d51c46", "#fff8dd"), 1.43, 5, "happy"),
    "chef": ("#df2642", "#ff8b8f", lambda: chef(), 1.49, -4, "wow"),
    "hardhat": ("#3169cc", "#76cbff", lambda: hardhat(), 1.41, 6, "wink"),
    "sunhat": ("#da4f96", "#ffbcde", lambda: sunhat("#ffc647", "#ff7d38"), 1.45, -5, "cheer"),
    "party": ("#7039c1", "#cb9efa", lambda: party("#ff7c4b"), 1.733, 11, "wow"),
    "crown": ("#34a532", "#b6ed67", lambda: crown(), 1.694, -6, "cheer"),
    "graduate": ("#ffa022", "#ffe970", lambda: graduate(), 1.451, 6, "happy"),
    "nightcap": ("#f37a6d", "#ffd092", lambda: nightcap("#4857ed"), 1.46, 5, "sleepy"),
    "headphones": ("#7781bc", "#d0dcff", lambda: headphones("#ff621e", "#273047", "#fff3dc"), 1.10, 1, "wink"),
    "flowers": ("#319ec6", "#a5eaff", lambda: flowers(), 1.673, -6, "happy"),
    "leaves": ("#ea691a", "#ffc66d", lambda: leaves(), 1.72, 3, "wow"),
}


def build(m, pose):
    # Reuse the same colors for the standalone accessory and the dressed character.
    if pose.startswith("only-"):
        key = pose.removeprefix("only-")
        _, _, hat, rim, lean, _ = LOOKS[key]
        m.put(worn(hat(), tall=1.956 - rim), size=2, spin=-16, lean=lean)
        return
    root, tip, hat, z, lean, mood = LOOKS["cap" if pose == "plain" else pose]
    body = (
        ball((0, 0, 1.04), (0.893, 0.816, 0.916)).join(ball((0, 0, 0.621), (0.975, 0.882, 0.631)), soft=0.52).flat()
    )
    m.fur(body, root, tip, length=0.089, patches=cheeks(body, 0.535, 0.871, root="#ee605e", tip="#ffbda6"))
    m.face(body, 1.026, apart=0.54, size=1.14, mood=mood, glow="#ffbc34", mouth_z=0.766)
    with m.part("hat", pin=(0, 0, z), cut=pose == "headphones"):
        m.wear(hat(), body, z, lean=lean, size=0.79 if pose in ("party", "crown") else 1)
