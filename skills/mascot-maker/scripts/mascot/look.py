"""Colours and materials."""
import bpy
import numpy as np


def lin(h):
    """A "#rrggbb" as the linear light that a renderer counts in."""
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    c = np.array([int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def blend(a, b, t):
    """A colour between two others, as "#rrggbb"."""
    c = lin(a) * (1 - t) + lin(b) * t
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return "#" + "".join(f"{round(float(np.clip(v, 0, 1)) * 255):02x}" for v in c)


# How the hard things look. Every one of them can be changed by name: m.add(shape, "#hex", "clay", rough=0.3).
LOOKS = dict(
    clay=dict(rough=0.5, sss=0.12, sheen=0.2, bump=0.35, grain=2.6),
    soft=dict(rough=0.6, sss=0.16, sheen=0.12, bump=0.12, grain=2.2),
    cloth=dict(rough=0.78, sheen=0.35, bump=0.35, grain=9),
    gloss=dict(rough=0.32, sss=0.06, coat=0.35, bump=0.06, grain=3),
    vinyl=dict(rough=0.4, sss=0.16, coat=0.28, coat_rough=0.2, bump=0.05, grain=2),
    rubber=dict(rough=0.45, coat=0.1, sheen=0.1),
    wet=dict(rough=0.17, coat=1.0, coat_rough=0.02),
    metal=dict(rough=0.24, metal=0.5, coat=0.6, glow=0.09),
    flat=dict(rough=0.9),
    glass=dict(rough=0.12, coat=1.0, coat_rough=0.02, clear=0.88),
    jelly=dict(rough=0.18, coat=0.8, coat_rough=0.05, sss=0.55, deep=0.45, clear=0.3, pale=0.4),
    light=dict(rough=0.9, glow=1.0),
)


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name, color, look="clay", spots=(), **more):
    """`color` is one "#hex", or several of them from the bottom of the thing to its top. `spots` are soft patches of
    another colour on it: (point, radius, "#hex"), for cheeks."""
    k = {**dict(rough=0.5, coat=0.0, coat_rough=0.16, sss=0.0, sheen=0.0, bump=0.0, grain=3.0, metal=0.0, glow=0.0, clear=0.0, pale=0.86, deep=0.12), **LOOKS[look], **more}
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L, b = nt.nodes.new, nt.links.new, _bsdf(m)
    colors = [color] if isinstance(color, str) else list(color)
    b.inputs["Base Color"].default_value = (*lin(colors[0]), 1)
    for key, v in (("Roughness", k["rough"]), ("Metallic", k["metal"]), ("Coat Weight", k["coat"]), ("Coat Roughness", k["coat_rough"])):
        b.inputs[key].default_value = v
    if k["sss"]:
        b.inputs["Subsurface Weight"].default_value = k["sss"]
        b.inputs["Subsurface Radius"].default_value = (1, 0.5, 0.7)
        b.inputs["Subsurface Scale"].default_value = k["deep"]
    if k["sheen"]:
        b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = k["sheen"], 0.45
    if k["glow"]:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*lin(colors[-1]), 1), k["glow"]
    co = N("ShaderNodeTexCoord")
    if len(colors) > 1:
        sep, ramp = N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB")
        L(co.outputs["Generated"], sep.inputs[0])
        L(sep.outputs["Z"], ramp.inputs[0])
        e = ramp.color_ramp.elements
        while len(e) < len(colors):
            e.new(0.5)
        for i, c in enumerate(colors):
            e[i].position, e[i].color = i / (len(colors) - 1), (*lin(c), 1)
        L(ramp.outputs[0], b.inputs["Base Color"])
    for p, r, c in spots:
        way, far, mix = N("ShaderNodeVectorMath"), N("ShaderNodeMapRange"), N("ShaderNodeMix")
        way.operation, mix.data_type, far.interpolation_type = "DISTANCE", "RGBA", "SMOOTHERSTEP"
        way.inputs[1].default_value = tuple(map(float, p))
        far.inputs[1].default_value, far.inputs[2].default_value, far.inputs[3].default_value, far.inputs[4].default_value = 0, r, 0.85, 0
        was = b.inputs["Base Color"].links
        if was:
            L(was[0].from_socket, mix.inputs["A"])
        else:
            mix.inputs["A"].default_value = b.inputs["Base Color"].default_value
        mix.inputs["B"].default_value = (*lin(c), 1)
        L(co.outputs["Object"], way.inputs[0])
        L(way.outputs["Value"], far.inputs[0])
        L(far.outputs[0], mix.inputs["Factor"])
        L(mix.outputs["Result"], b.inputs["Base Color"])
    if k["bump"]:
        # Made by hand: soft dents, and a finer grain over them.
        last = None
        for scale, detail, deep in ((k["grain"] * 0.34, 1, 0.05), (k["grain"] * 9, 3, 0.006)):
            t, d = N("ShaderNodeTexNoise"), N("ShaderNodeBump")
            t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
            d.inputs["Strength"].default_value, d.inputs["Distance"].default_value = 1, deep * k["bump"]
            L(co.outputs["Object"], t.inputs["Vector"])
            L(t.outputs[0], d.inputs["Height"])
            if last:
                L(last.outputs["Normal"], d.inputs["Normal"])
            last = d
        L(last.outputs["Normal"], b.inputs["Normal"])
    if k["clear"]:
        # Thin: what is behind it shows through in the middle, and its edges are there. Nothing is bent, so it stays clean
        # with few samples, and the page shows through it as well.
        way, much, see, mix = N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader")
        way.inputs["Blend"].default_value, much.interpolation_type = 0.42, "SMOOTHSTEP"
        much.inputs[1].default_value, much.inputs[2].default_value, much.inputs[3].default_value, much.inputs[4].default_value = 0.1, 1, 1 - k["clear"], min(1, 1.45 - 0.7 * k["clear"])
        see.inputs[0].default_value = (*lin(blend(colors[-1], "#ffffff", k["pale"])), 1)
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        L(way.outputs["Facing"], much.inputs[0])
        L(much.outputs[0], mix.inputs[0])
        L(see.outputs[0], mix.inputs[1])
        L(b.outputs[0], mix.inputs[2])
        L(mix.outputs[0], out.inputs["Surface"])
        m["clear"] = True
    return m


def lit_eye(name, dark, glow, r):
    """A dark, wet eye with a light in its lower half. It is made round its own middle, `r` high."""
    m = material(name, dark, "wet")
    if glow:
        nt = m.node_tree
        N, L = nt.nodes.new, nt.links.new
        co, sep, mp, ramp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeValToRGB")
        mp.inputs[1].default_value, mp.inputs[2].default_value = -r, r
        L(co.outputs["Object"], sep.inputs[0])
        L(sep.outputs["Z"], mp.inputs[0])
        L(mp.outputs[0], ramp.inputs[0])
        e = ramp.color_ramp.elements
        e[0].color, e[1].color, e[1].position = (*lin(glow), 1), (*lin(dark), 1), 0.52
        L(ramp.outputs[0], _bsdf(m).inputs["Base Color"])
    return m


def iris(name, gaze, color, inner, pupil, ring, dark="#07030f", rim=None):
    """The coloured part of an eyeball round `gaze`: a dark rim at `ring` degrees, `color` going to `inner`, and a pupil
    of `pupil` degrees."""
    m = material(name, color, "wet", rough=0.3)
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    co, nrm, dot, ang, mp, ramp = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeVectorMath"), N("ShaderNodeMath"), N("ShaderNodeMapRange"), N("ShaderNodeValToRGB")
    nrm.operation, dot.operation, ang.operation = "NORMALIZE", "DOT_PRODUCT", "ARCCOSINE"
    g = np.asarray(gaze, float)
    dot.inputs[1].default_value = tuple(g / np.linalg.norm(g))
    mp.inputs[1].default_value, mp.inputs[2].default_value = 0, np.radians(ring)
    L(co.outputs["Object"], nrm.inputs[0])
    L(nrm.outputs[0], dot.inputs[0])
    L(dot.outputs["Value"], ang.inputs[0])
    L(ang.outputs[0], mp.inputs[0])
    L(mp.outputs[0], ramp.inputs[0])
    k = pupil / ring
    stops = [(0, dark), (k - 0.02, dark), (k + 0.02, inner), (k + (1 - k) * 0.35, inner), (0.9, color), (0.95, rim or blend(color, "#10061f", 0.8)), (1, rim or blend(color, "#10061f", 0.8))]
    e = ramp.color_ramp.elements
    while len(e) < len(stops):
        e.new(0.5)
    for x, (p, c) in zip(e, stops):
        x.position, x.color = min(1, max(0, p)), (*lin(c), 1)
    L(ramp.outputs[0], _bsdf(m).inputs["Base Color"])
    return m


def skin(name="skin"):
    """What shows between the hairs: the colour that they have at their roots, from the points of the mesh ("skin")."""
    m = material(name, "#888888", "flat")
    at = m.node_tree.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "skin"
    m.node_tree.links.new(at.outputs["Color"], _bsdf(m).inputs["Base Color"])
    return m


def wool(name="wool", through=0.5, shine=0.05):
    """For fur. Its colours come with every hair (root, tip), and `lift`, a light of its own that keeps white white in the
    shade. Some light goes through it, as through real wool."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    root, tip, lift, info, mix = N("ShaderNodeAttribute"), N("ShaderNodeAttribute"), N("ShaderNodeAttribute"), N("ShaderNodeHairInfo"), N("ShaderNodeMix")
    root.attribute_name, tip.attribute_name, lift.attribute_name = "root", "tip", "lift"
    mix.data_type = "RGBA"
    L(info.outputs["Intercept"], mix.inputs["Factor"])
    L(root.outputs["Color"], mix.inputs["A"])
    L(tip.outputs["Color"], mix.inputs["B"])
    dif, tra, glo, em = N("ShaderNodeBsdfDiffuse"), N("ShaderNodeBsdfTranslucent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeEmission")
    glo.inputs["Roughness"].default_value, glo.inputs["Color"].default_value = 0.62, (1, 1, 1, 1)
    for n in (dif, tra, em):
        L(mix.outputs["Result"], n.inputs["Color"])
    L(lift.outputs["Fac"], em.inputs["Strength"])
    a, b, c, out = N("ShaderNodeMixShader"), N("ShaderNodeMixShader"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial")
    a.inputs[0].default_value, b.inputs[0].default_value = through, shine
    L(dif.outputs[0], a.inputs[1])
    L(tra.outputs[0], a.inputs[2])
    L(a.outputs[0], b.inputs[1])
    L(glo.outputs[0], b.inputs[2])
    L(b.outputs[0], c.inputs[0])
    L(em.outputs[0], c.inputs[1])
    L(c.outputs[0], out.inputs["Surface"])
    return m
