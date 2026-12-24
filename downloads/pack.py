"""Packs the skills into the ZIPs that apps take: all of them as one plugin for the Claude app, and one by one for ChatGPT. Run
it after a change in skills/, and commit what comes out.

    python downloads/pack.py
"""
import pathlib
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent


def pack(name, files, base):
    to = HERE / f"{name}.zip"
    with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            # The same skill always gives the same file, so git only sees real changes.
            info = zipfile.ZipInfo(f.relative_to(base).as_posix(), (2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes(), zipfile.ZIP_DEFLATED)
    print(f"{to.name}  {len(files)} files  {to.stat().st_size / 1024:.0f} KB")


def inside(folder):
    return [f for f in sorted(folder.rglob("*")) if f.is_file() and "__pycache__" not in f.parts]


pack("mascot-skills", [ROOT / ".claude-plugin/plugin.json", ROOT / "LICENSE", *inside(ROOT / "skills")], ROOT)
for skill in sorted((ROOT / "skills").iterdir()):
    if (skill / "SKILL.md").exists():
        pack(skill.name, inside(skill), skill.parent)
