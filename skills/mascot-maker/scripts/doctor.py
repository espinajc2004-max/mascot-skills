"""Finds out what is here and what is missing, and with --install gets it.

    python doctor.py              what works, and the command to render with
    python doctor.py --install    a folder .mascot-env with Blender (as a Python module), numpy and Pillow in it

It only needs Python. Blender as a module is about 400 MB to download and 1 GB on disk; nothing is installed outside that
folder.
"""
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ENV = pathlib.Path.cwd() / ".mascot-env"
WIN = os.name == "nt"
PYTHON = ENV / ("Scripts/python.exe" if WIN else "bin/python")
LOOK = "import sys, json; o = {'python': sys.version.split()[0]}\nfor n in ('bpy', 'numpy', 'PIL'):\n    try:\n        m = __import__(n); o[n] = m.app.version_string if n == 'bpy' else m.__version__\n    except Exception: o[n] = None\nprint('@' + json.dumps(o))"


def has(python):
    """What a Python has: Blender, numpy, Pillow."""
    import json

    try:
        r = subprocess.run([str(python), "-c", LOOK], capture_output=True, text=True, timeout=120)
        return json.loads(next(x for x in r.stdout.splitlines() if x.startswith("@"))[1:])
    except (OSError, StopIteration, subprocess.TimeoutExpired):
        return {}


def blender():
    """Blender itself, when it is installed."""
    found = [os.environ.get("BLENDER"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"]
    base = pathlib.Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Blender Foundation"
    if WIN and base.is_dir():
        found += sorted(base.glob("Blender */blender.exe"), reverse=True)
    for f in filter(None, found):
        if pathlib.Path(f).exists():
            try:
                v = subprocess.run([str(f), "--version"], capture_output=True, text=True, timeout=60).stdout.split()
                n = tuple(int(x) for x in v[1].split(".")[:2])
                return str(f), v[1], n >= (4, 2)
            except (OSError, IndexError, ValueError, subprocess.TimeoutExpired):
                pass
    return None


def install():
    """The module is made for one Python each: 3.13 for Blender 5.1 and later, 3.11 for 4.2 to 5.0."""
    want = ["bpy", "numpy", "pillow"]
    if shutil.which("uv"):
        subprocess.run(["uv", "venv", "--python", "3.13", str(ENV)], check=True)
        subprocess.run(["uv", "pip", "install", "--python", str(PYTHON), *want], check=True)
        return
    ways = [[sys.executable]] if sys.version_info[:2] in ((3, 13), (3, 11)) else []
    ways += [["py", "-3.13"], ["py", "-3.11"]] if WIN else [[p] for p in ("python3.13", "python3.11") if shutil.which(p)]
    for w in ways:
        if subprocess.run([*w, "-m", "venv", str(ENV)]).returncode == 0:
            subprocess.run([str(PYTHON), "-m", "pip", "install", "--disable-pip-version-check", "-q", *want], check=True)
            return
    sys.exit("Blender as a module needs Python 3.13 or 3.11, and neither is here. Either install uv (pip install uv) and run this again, or install Blender 4.2 or later from blender.org.")


def main():
    if "--install" in sys.argv:
        install()
    print(f"cores     {os.cpu_count()}")
    ways = []
    for p in dict.fromkeys([sys.executable, str(PYTHON)]):
        if p != sys.executable and not PYTHON.exists():
            continue
        h = has(p)
        if h:
            print(f"python    {p}  {h['python']}: Blender module {h['bpy'] or 'missing'}, numpy {h['numpy'] or 'missing'}, Pillow {h['PIL'] or 'missing'}")
            if h["bpy"] and h["numpy"]:
                ways.append((bool(h["PIL"]), f'"{p}" "{HERE / "render.py"}" RECIPE --draft', p))
    b = blender()
    if b:
        print(f"blender   {b[0]}  {b[1]}" + ("" if b[2] else "  (too old: 4.2 or later)"))
        if b[2]:
            ways.append((False, f'"{b[0]}" -b -P "{HERE / "render.py"}" -- RECIPE --draft', None))
    print(f"ffmpeg    {shutil.which('ffmpeg') or 'missing (only for films)'}")
    if not ways:
        print("\nBlender is missing. Get it with:\n  python doctor.py --install")
        sys.exit(1)
    pillow, line, python = max(ways, key=lambda w: w[0])
    print(f"\nRender with:\n  {line}")
    if not pillow:
        print(f"\nsheet.py and publish.py need Pillow and numpy:\n  {python or 'python'} -m pip install pillow numpy")


if __name__ == "__main__":
    main()
