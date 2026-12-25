"""The nets of the shapes, without Blender: every side of a thing has to look outwards, also when it lies exactly in the grid."""
import importlib.util
from pathlib import Path
import unittest

import numpy as np

SHAPES = Path(__file__).resolve().parents[1] / "skills/mascot-maker/scripts/mascot/shapes.py"
spec = importlib.util.spec_from_file_location("shapes", SHAPES)
shapes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shapes)


class NetTest(unittest.TestCase):
    def inside_out(self, shape, step):
        """How much of its surface looks the wrong way."""
        m = shape.mesh(step, still=True)
        a, b, c = (m.V[m.F[:, k]] for k in range(3))
        n = np.cross(b - a, c - a)
        size = np.linalg.norm(n, axis=1)
        return float(size[(n * m.N[m.F].mean(1)).sum(1) < 0].sum() / size.sum())

    def test_a_flat_side_that_lies_in_the_grid_of_a_film(self):
        for step in (0.01, 0.0125, 0.02):
            # Half of it is a whole number of steps, so all six sides are in the grid.
            shape = shapes.box((0, 0, 0.5), (0.8, 0.4, 1.0), 0.05)
            self.assertLess(self.inside_out(shape, step), 0.001)

    def test_swing_turns_about_the_joint_and_keeps_the_length(self):
        joint, hand = np.array((0.7, -0.1, 1.3)), np.array((1.5, -0.4, 1.6))
        for up, ahead, across in ((0, 0, 0), (30, 0, 0), (-12, 20, 0), (10, 0, 35)):
            there = shapes.swing(hand, joint, up, ahead, across)
            self.assertAlmostEqual(np.linalg.norm(there - joint), np.linalg.norm(hand - joint), places=6)
        self.assertGreater(shapes.swing(hand, joint, 30)[2], hand[2])
        # Towards you is -y: an arm that hangs comes ahead, one that is out to the side comes across, on both sides.
        self.assertLess(shapes.swing(joint - (0, 0, 1), joint, ahead=30)[1], joint[1])
        for side in (-1, 1):
            shoulder = joint * (side, 1, 1)
            there = shapes.swing(shoulder + (side, 0, 0), shoulder, across=30)
            self.assertLess(there[1], shoulder[1])
            self.assertGreater(there[0] * side, shoulder[0] * side)


if __name__ == "__main__":
    unittest.main()
