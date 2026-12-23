"""Build and render blockouts from the terminal, without opening Blender.

    blender -b --factory-startup --python blockout.py -- doctor
    blender -b --factory-startup --python blockout.py -- check shots/scene1.toml
    blender -b --factory-startup --python blockout.py -- build shots/scene1.toml
    blender -b --factory-startup --python blockout.py -- video shots/scene1.toml
    blender -b --factory-startup --python blockout.py -- plate shots/scene1.toml 2.5

check takes a second, draws the plan and lists the named spots of the set with their coordinates. plate makes
a grey picture of the empty set, seen by the camera at that second. A picture of the place can be made from it.
After every other command several shot files can follow. This only calls the thomas-blender-blockout skill,
which has to be installed in the same skills folder. Everything lands in output/<name>/ beside shots/.
"""
import os
import sys


def find_library():
    here = os.path.dirname(os.path.abspath(__file__))
    folders = [os.path.join(here, "..", ".."), os.path.join(os.getcwd(), ".claude", "skills"),
               os.path.expanduser("~/.claude/skills")]
    for folder in folders:
        lib = os.path.abspath(os.path.join(folder, "thomas-blender-blockout", "lib"))
        if os.path.isdir(os.path.join(lib, "pill_blockout")):
            return lib
    raise SystemExit("BLOCKOUT the skill thomas-blender-blockout was not found beside this one or in .claude/skills")


def show(result, spots=False):
    """Print what a job answered, one fact per line. Returns True when it worked."""
    ok = result.get("status") != "error"
    for key, value in result.items():
        if key == "next" or (key == "spots" and not spots):
            continue
        if isinstance(value, dict):
            value = [f"{name} {at}" for name, at in value.items()]
        if isinstance(value, (list, tuple)):
            value = "\n    " + "\n    ".join(str(v) for v in value) if value else "none"
        print(f"  {key}: {value}")
    return ok


def main(words):
    if not words or words[0] not in ("doctor", "check", "build", "video", "plate"):
        raise SystemExit("BLOCKOUT say what to do: doctor, check, build, video or plate, then the shot files")
    sys.path.insert(0, find_library())
    from pill_blockout import run

    what, second = words[0], None
    if what == "plate":
        try:
            second = float(words.pop())
        except ValueError:
            raise SystemExit("BLOCKOUT plate needs a shot file and a second, such as shots/scene1.toml 2.5")
    shots = [os.path.abspath(p) for p in words[1:]]
    if what == "doctor":
        return show(run.doctor())
    if not shots:
        raise SystemExit("BLOCKOUT name at least one shot file, such as shots/scene1.toml")
    good = True
    for shot in shots:
        print(f"BLOCKOUT {what} {shot}")
        if not os.path.isfile(shot):
            print("  error: this file does not exist")
            good = False
            continue
        if what == "check":
            good = show(run.check(shot), spots=True) and good
        elif what == "build":
            good = show(run.wait(run.build(shot))) and good
        elif what == "plate":
            good = show(run.wait(run.plate(shot, t=second))) and good
        else:
            done = show(run.wait(run.video(shot)))
            good = done and show(run.wait(run.frames(shot))) and good
    return good


if __name__ == "__main__":
    worked = main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    sys.stdout.flush()
    sys.exit(0 if worked else 1)
