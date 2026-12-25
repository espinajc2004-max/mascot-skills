"""How a part that was rendered again is laid into the picture, without Blender."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest

import numpy as np

STUDIO = Path(__file__).resolve().parents[1] / "skills/mascot-maker/scripts/mascot/studio.py"


def studio():
    """The studio as a module, with an empty stand-in for Blender where there is none."""
    stand_ins = {"bpy": types.ModuleType("bpy"), "mathutils": types.ModuleType("mathutils")}
    stand_ins["mathutils"].Matrix = stand_ins["mathutils"].Vector = object
    keep = {k: sys.modules.get(k) for k in stand_ins}
    sys.modules.update(stand_ins)
    try:
        spec = importlib.util.spec_from_file_location("studio_for_tests", STUDIO)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        for k, v in keep.items():
            if v is None:
                del sys.modules[k]
            else:
                sys.modules[k] = v


class FadeTest(unittest.TestCase):
    def setUp(self):
        self.faded, self.v = studio().faded, np.linspace(-0.99, 0.99, 100)

    def test_a_change_as_big_as_the_picture_covers_all_of_it(self):
        # A rope that goes round him fills the picture from side to side.
        k = self.faded(self.v, -1, 1, -1, 1, 0.09)
        self.assertEqual(k.shape, self.v.shape)
        self.assertTrue((k == 1).all())

    def test_a_smaller_change_fades_out_only_where_the_picture_goes_on(self):
        k = self.faded(self.v, -0.5, 1, -1, 1, 0.09)
        self.assertEqual(k[self.v < -0.5].max(), 0)
        self.assertEqual(k[-1], 1)
        self.assertTrue((np.diff(k) >= 0).all())

    def test_two_parts_next_to_each_other_leave_nothing_of_the_old_picture_between_them(self):
        # A thing that was wide at rest: its two halves are rendered again as two parts that meet at 0.
        left, right = self.faded(self.v, -1, 0.09, -1, 1, 0.09), self.faded(self.v, -0.09, 1, -1, 1, 0.09)
        self.assertEqual(((1 - left) * (1 - right)).max(), 0)


class StepTest(unittest.TestCase):
    def line(self, shade, frm=0, to=100):
        a = np.ones((100, 4)) * 0.8
        a[:, 3] = 1
        a[frm:to, :3] -= shade / 255
        return a

    def test_a_shadow_along_the_edge_is_a_step(self):
        step = studio().step
        self.assertAlmostEqual(step(self.line(19), self.line(0), 126), 19, places=4)
        self.assertEqual(step(self.line(0), self.line(0), 126), 0)

    def test_a_few_hairs_or_clear_air_are_not(self):
        step, new, old = studio().step, self.line(60, 40, 43), self.line(0)
        self.assertLess(step(new, old, 126), 8)
        new[:, 3] = 0
        self.assertEqual(step(self.line(60) * [[1, 1, 1, 0]], old, 126), 0)


if __name__ == "__main__":
    unittest.main()
