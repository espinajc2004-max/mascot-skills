"""Publish a mouthless resting expression, a visible smile and a film, without running Blender."""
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


class FilmTest(unittest.TestCase):
    """A blue body with a red arm that goes up, in three moments."""

    def make(self, folder, play, **more):
        for i, top in enumerate((60, 40, 20)):
            im = Image.new("RGBA", (120, 120))
            im.paste("#4466ee", (40, 30, 80, 110))
            im.paste("#ff3322", (80, top, 100, top + 16))
            im.save(folder / f"{i:02d}.png")
        info = dict(name="test-wave", size=[120, 120], px=30, ground=[60, 110], pose="idle", mood="calm", moments=[{}, {"right": 10}, {"right": 20}],
                    files=["00.png", "01.png", "02.png"], play=play, hit=2, loop=True)
        (folder / "film.json").write_text(json.dumps({**info, **more}), encoding="utf-8")

    def publish(self, folder, *more):
        return subprocess.run([sys.executable, str(PUBLISH), ".", "--to", "out", *more], cwd=folder, check=True, capture_output=True, text=True).stdout

    def test_steps_time_and_hit(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.make(folder, [[0, 300], [1, 80], [2, 150], [1, 70]])
            self.publish(folder)
            rig = json.loads((folder / "out/test-wave.json").read_text(encoding="utf-8"))
            self.assertEqual((rig["ms"], rig["hits"]), (600, [380]))
            with Image.open(folder / "out/test-wave.webp") as im:
                self.assertEqual((im.n_frames, list(im.size)), (4, rig["frame"]))
                # The arm is up in the third step and down in the first, and the body does not move.
                W, H = im.size
                red = []
                for i in range(4):
                    im.seek(i)
                    a = im.convert("RGB")
                    red.append(min(y for y in range(H) if a.getpixel((W - 8, y))[0] > 180 and a.getpixel((W - 8, y))[2] < 120))
                self.assertLess(red[2], red[1])
                self.assertLess(red[1], red[0])
            self.assertTrue((folder / "out/test-wave-still.webp").exists())
            self.assertTrue((folder / "check.png").exists())

    def test_one_clock_for_the_page(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.make(folder, [[0, 300], [1, 100, 0.1], [2, 200]], loop=False)
            self.publish(folder, "--strip")
            css = (folder / "out/test-wave.css").read_text(encoding="utf-8")
            self.assertIn("--hit: 400ms", css)
            self.assertIn(".test-wave.go", css)
            self.assertIn("prefers-reduced-motion", css)
            with Image.open(folder / "out/test-wave-strip.webp") as im:
                rig = json.loads((folder / "out/test-wave.json").read_text(encoding="utf-8"))
                self.assertEqual(im.width, rig["frame"][0] * 3)

    def test_says_when_something_is_cut_off(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.make(folder, [[0, 300], [2, 200, 3]])
            self.assertIn("touches the edge", self.publish(folder))


if __name__ == "__main__":
    unittest.main()
