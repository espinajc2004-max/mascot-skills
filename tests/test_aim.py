"""He holds a thing the way a person does: not across the picture, and not at the camera like a needle. The renderer says so. Needs
Blender; without it these are skipped."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/mascot-maker/scripts"))
try:
    import bpy
    import numpy as np
    from mascot import Mascot, aim, ball, limb, pencil
    from mascot.studio import camera_at
except ImportError:
    Mascot = None


@unittest.skipIf(Mascot is None, "Blender and numpy are not here")
class AimTest(unittest.TestCase):
    def notes(self, way, turn=40.0, across=False, hand=(0.55, -1.0, 0.9), long=2.4):
        """Somebody plain with a rod in one hand, looked at from `turn` degrees."""
        m = Mascot("calm", False, 0.1)
        body, hand = ball((0, 0, 1.2), (1.0, 0.9, 1.1)), np.array(hand)
        body = m.limb(body, "arm-right", (0.75, -0.1, 1.2), hand, 0.28, 0.22)
        m.add(body, "#44aa66", "vinyl", name="body")
        m.face(body, 1.6)
        with m.holding("arm-right"):
            m.add(limb(hand - np.asarray(way) * 0.3, hand + np.asarray(way) * long, 0.05), "#ffcc44", "gloss", name="rod")
        if across:
            m.across = True
        m.finish(camera_at(turn, 10), 60)
        return " | ".join(m.notes)

    def test_arrow(self):
        np.testing.assert_allclose(aim(), (0, -1, 0), atol=1e-9)
        np.testing.assert_allclose(aim(across=90), (1, 0, 0), atol=1e-9)
        np.testing.assert_allclose(aim(up=90), (0, 0, 1), atol=1e-9)
        self.assertAlmostEqual(float(np.linalg.norm(aim(20, -35))), 1.0)

    def test_turned_it_goes_ahead(self):
        self.assertEqual(self.notes(aim(up=20)), "")

    def test_facing_us_it_is_held_like_a_person_does(self):
        self.assertEqual(self.notes(aim(up=64, across=16), turn=0, hand=(0.86, -0.8, 1.0)), "")
        self.assertEqual(self.notes(aim(up=66, across=26), turn=0, hand=(1.06, -0.62, 1.3), long=0.9), "")
        self.assertEqual(self.notes(aim(up=14, across=38), turn=0, hand=(0.98, -0.8, 1.0), long=0.9), "")
        # Writing: the tip is down on a pad in front of his belly.
        self.assertEqual(self.notes(aim(up=-42, across=-80), turn=0, hand=(0.5, -1.12, 1.2), long=0.8), "")

    def test_across_is_said(self):
        for way, turn in ((aim(up=20, across=-70), 40), (aim(up=30, across=-28), 40), (aim(up=20, across=80), 0), (aim(up=30, across=170), 90)):
            self.assertIn("away from where he looks", self.notes(way, turn))
        self.assertIn("away from where he looks", self.notes(aim(across=-84), turn=0, long=0.9))

    def test_across_on_purpose(self):
        self.assertNotIn("away", self.notes(aim(across=90), across=True))

    def test_upright_is_fine(self):
        self.assertEqual(self.notes((0, 0, 1.0), hand=(1.45, -0.4, 1.2)), "")

    def test_not_like_a_needle(self):
        for long in (0.9, 2.4):
            self.assertIn("like a needle", self.notes(aim(up=10), turn=0, long=long))
            self.assertIn("like a needle", self.notes(aim(up=-8), turn=0, long=long))

    def test_the_tip_is_where_it_works(self):
        m = Mascot("calm", False, 0.1)
        body = m.limb(ball((0, 0, 1.2), (1.0, 0.9, 1.1)), "arm-right", (0.75, -0.1, 1.2), (0.6, -1.36, 1.24), 0.3, 0.24)
        m.add(body, "#44aa66", "vinyl", name="body")
        paper, hand = np.array([-0.02, -1.54, 0.87]), np.array([0.6, -1.36, 1.24])
        m.hold("arm-right", pencil(), 1.3, tip=paper, out=0)
        dots = []
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o.get("part") == "arm-right-holds":
                co = np.empty(len(o.data.vertices) * 3)
                o.data.vertices.foreach_get("co", co)
                M = np.array(o.matrix_world)
                dots.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        dots = np.concatenate(dots)
        way = (hand - paper) / np.linalg.norm(hand - paper)
        # The first point of it is on the paper, and the hand is in the middle of it, not beside it.
        first = dots[((dots - paper) @ way).argmin()]
        self.assertLess(np.linalg.norm(first - paper), 0.08)
        aside = (dots - paper) - np.outer((dots - paper) @ way, way)
        self.assertLess(np.linalg.norm(aside, axis=1).max(), 0.2)

    def test_not_in_front_of_his_face(self):
        self.assertIn("in front of his face", self.notes(aim(up=42), turn=0, hand=(0.05, -1.1, 0.9)))


if __name__ == "__main__":
    unittest.main()
