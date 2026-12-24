"""Packs every skill into the ZIP that the Claude app and ChatGPT take. Run it after a change in skills/, and commit what comes out.

    python downloads/pack.py
"""
import pathlib
import zipfile

HERE = pathlib.Path(__file__).resolve().parent

for skill in sorted((HERE.parent / "skills").iterdir()):
    if not (skill / "SKILL.md").exists():
        continue
    to = HERE / f"{skill.name}.zip"
    with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(skill.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                # The same skill always gives the same file, so git only sees real changes.
                info = zipfile.ZipInfo(f.relative_to(skill.parent).as_posix(), (2026, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                z.writestr(info, f.read_bytes(), zipfile.ZIP_DEFLATED)
    print(f"{to.name}  {to.stat().st_size / 1024:.0f} KB")
