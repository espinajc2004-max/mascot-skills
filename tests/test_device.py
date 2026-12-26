"""The app lies exactly on the glass, and the glass becomes a window. Needs the Blender module; without it these are skipped."""
import importlib.util
from pathlib import Path
import re
import unittest

DEVICE = Path(__file__).resolve().parents[1] / "skills/mascot-props/scripts/device.py"
try:
    import bpy  # noqa: F401
    import numpy as np
except ImportError:
    device = None
else:
    spec = importlib.util.spec_from_file_location("device", DEVICE)
    device = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(device)

CORNERS = [(151.5, 251.6), (433.5, 234.8), (433.5, 910.5), (151.5, 887.1)]


def at(css, x, y):
    """Where a point of the app lands on the page, the way a browser works it out."""
    m = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", css.split("(")[1])]
    u, v, w = (m[r] * x + m[4 + r] * y + m[12 + r] for r in (0, 1, 3))
    return u / w, v / w


@unittest.skipIf(device is None, "Blender is not here")
class DeviceTest(unittest.TestCase):
    def test_the_app_lies_on_the_four_corners(self):
        css = device.lay(CORNERS, 390, 844, under=0)
        for (x, y), c in zip(((0, 0), (390, 0), (390, 844), (0, 844)), CORNERS):
            np.testing.assert_allclose(at(css, x, y), c, atol=0.01)

    def test_it_goes_a_little_under_the_frame(self):
        css = device.lay(CORNERS, 390, 844, under=2)
        (x0, y0), (x1, y1) = at(css, 0, 0), at(css, 390, 844)
        self.assertTrue(x0 < CORNERS[0][0] and y0 < CORNERS[0][1] and x1 > CORNERS[2][0] and y1 > CORNERS[2][1])

    def test_the_glass_becomes_a_window_and_the_rest_stays(self):
        seen, glass = np.ones((40, 40, 4), np.float32) * 0.5, np.zeros((40, 40, 4), np.float32)
        seen[..., 3] = glass[..., 3] = 1
        glass[10:30, 10:30, :3] = 1
        clear, lit = device.window(seen, glass, 0), device.window(seen, glass)
        self.assertEqual(clear[20, 20, 3], 0)
        self.assertEqual(clear[2, 2, 3], 1)
        np.testing.assert_allclose(clear[2, 2, :3], 0.5, atol=1e-5)
        # A little light stays on the glass, but the app has to be readable through it.
        self.assertTrue(0 < lit[20, 20, 3] < 0.35)

    def test_only_what_changes_is_cut_out(self):
        a = np.ones((80, 80, 4), np.float32)
        b = a.copy()
        self.assertIsNone(device.changed(a, b))
        b[30:42, 50:62, 0] = 0
        x0, y0, x1, y1 = device.changed(a, b)
        self.assertTrue(x0 <= 50 and y0 <= 30 and x1 >= 62 and y1 >= 42)
        self.assertTrue(all(v % 2 == 0 for v in (x0, y0, x1, y1)))
        self.assertLess((x1 - x0) * (y1 - y0), 1200)


if __name__ == "__main__":
    unittest.main()
