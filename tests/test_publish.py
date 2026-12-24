"""Publish a mouthless resting expression and a visible smile without running Blender."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

PUBLISH = Path(__file__).resolve().parents[1] / "skills/mascot-maker/scripts/publish.py"


class PuppetTest(unittest.TestCase):
    def test_transparent_mood(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            blank = Image.new("RGBA", (32, 32))
            blank.save(folder / "calm.png")
            body = blank.copy()
            body.paste("#4466ee", (4, 4, 28, 28))
            body.save(folder / "body.png")
            smile = blank.copy()
            smile.paste("#ff6666", (12, 17, 20, 21))
            smile.save(folder / "happy.png")
            parts = {
                "name": "test",
                "size": [32, 32],
                "ground": 90,
                "parts": [{"name": "body", "pin": [50, 90], "file": "body.png", "on": None, "under": False}],
                "face": {"on": "body", "pieces": {"mouth": {"moods": {
                    "calm": "calm.png", "happy": "happy.png", "quiet": "calm.png",
                }}}},
            }
            (folder / "parts.json").write_text(json.dumps(parts), encoding="utf-8")
            subprocess.run([sys.executable, str(PUBLISH), ".", "--to", "out"], cwd=folder, check=True)
            rig = json.loads((folder / "out/test.json").read_text(encoding="utf-8"))
            moods = rig["face"]["pieces"]["mouth"]
            self.assertEqual(moods["quiet"], moods["calm"])
            with Image.open(folder / "out" / rig["src"]) as im:
                alpha = im.convert("RGBA").getchannel("A")
                for mood, expected in [("calm", False), ("happy", True)]:
                    x, y, w, h, *_ = moods[mood]
                    self.assertEqual(bool(alpha.crop((x, y, x+w, y+h)).getbbox()), expected)
            with Image.open(folder / "out" / rig["still"]) as still:
                r, _, b, a = still.convert("RGBA").getpixel((16, 19))
                self.assertGreater(b, r)
                self.assertGreater(a, 240)


if __name__ == "__main__":
    unittest.main()
