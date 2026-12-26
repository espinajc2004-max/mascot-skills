"""What he uses points where he looks, and the renderer says so when it does not. Needs Blender; without it these are skipped."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/mascot-maker/scripts"))
try:
    import numpy as np
    from mascot import Mascot, aim, ball, limb
    from mascot.studio import camera_at
except ImportError:
    Mascot = None


@unittest.skipIf(Mascot is None, "Blender and numpy are not here")
class AimTest(unittest.TestCase):
    def notes(self, way, turn=40.0, across=False, hand=(0.55, -1.0, 0.9)):
        """Somebody plain with a rod in one hand, looked at from `turn` degrees."""
        m = Mascot("calm", False, 0.1)
        body, hand = ball((0, 0, 1.2), (1.0, 0.9, 1.1)), np.array(hand)
        body = m.limb(body, "arm-right", (0.75, -0.1, 1.2), hand, 0.28, 0.22)
        m.add(body, "#44aa66", "vinyl", name="body")
        m.face(body, 1.6)
        with m.holding("arm-right"):
            m.add(limb(hand - np.asarray(way) * 0.3, hand + np.asarray(way) * 2.4, 0.05), "#ffcc44", "gloss", name="rod")
        if across:
            m.across = True
        m.finish(camera_at(turn, 10), 60)
        return " | ".join(m.notes)

    def test_arrow(self):
        np.testing.assert_allclose(aim(), (0, -1, 0), atol=1e-9)
        np.testing.assert_allclose(aim(across=90), (1, 0, 0), atol=1e-9)
        np.testing.assert_allclose(aim(up=90), (0, 0, 1), atol=1e-9)
        self.assertAlmostEqual(float(np.linalg.norm(aim(20, -35))), 1.0)

    def test_ahead_is_right(self):
        self.assertEqual(self.notes(aim(up=20)), "")

    def test_across_is_said(self):
        for way in (aim(up=20, across=-70), aim(up=30, across=28), aim(across=180)):
            self.assertIn("away from where he looks", self.notes(way))

    def test_across_on_purpose(self):
        self.assertNotIn("away", self.notes(aim(across=90), across=True))

    def test_upright_is_fine(self):
        self.assertEqual(self.notes((0, 0, 1.0), hand=(1.45, -0.4, 1.2)), "")

    def test_only_its_end_is_seen(self):
        self.assertIn("straight at the camera", self.notes(aim(up=10), turn=0))

    def test_not_in_front_of_his_face(self):
        self.assertIn("in front of his face", self.notes(aim(up=42), turn=0, hand=(0.05, -1.1, 0.9)))


if __name__ == "__main__":
    unittest.main()
