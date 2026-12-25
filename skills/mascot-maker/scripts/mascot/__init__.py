"""Furry 3D mascots, made with Blender. In a recipe: from mascot import *"""
from .shapes import *  # noqa: F401,F403
from .shapes import Mesh, Shape, swing, turning
from .look import LOOKS, blend
from .fur import Patch, cheeks
from .face import MOODS
from .wardrobe import *  # noqa: F401,F403
from .wardrobe import HATS, board, bubble
from .things import *  # noqa: F401,F403
from .things import THINGS, Thing
from .build import Mascot
