"""Prepare an empty run outside the repository. Generation and scoring are separate."""
from pathlib import Path
import argparse
import json
import shlex
import shutil

p = argparse.ArgumentParser()
p.add_argument("run", type=Path)
p.add_argument("reward", type=Path)
p.add_argument("runtime", type=Path)
args = p.parse_args()
template = Path(__file__).resolve().parent
parent, reward, runtime = [x.expanduser().resolve(strict=True) for x in (args.run.parent, args.reward, args.runtime)]
run = parent / args.run.name
assert (reward / "scripts/reward.py").exists()
assert (runtime / "node_modules/.bin/dsh").exists()
assert (runtime / ".venv/bin/python3").exists()
run.mkdir(mode=0o700, exist_ok=False)
registry = {}
for task in "ab":
    brief = run / f"brief-{task}"
    checklist = run / f"check-{task}.json"
    shutil.copytree(template / brief.name, brief)
    (brief / "material").mkdir(exist_ok=True)
    shutil.copyfile(template / checklist.name, checklist)
    registry[task] = {"brief": str(brief), "checklist": str(checklist),
                      "slide_count": {"min": 4, "max": 4, "source": "brief"}}
    for prefix in ("h", "s", ""):
        (run / f"run-{prefix}{task}" / "output").mkdir(parents=True)
judge = shlex.quote(str(reward / "scripts/dsh_judge.sh")) + " {prompt} {out}"
judges = {"text": judge, "visual": judge,
          "v33": {"backend": "official", "tries": 1, "part_timeout": 300, "timeout": 480}}
for name, data in (("registry", registry), ("judges", judges)):
    (run / f"{name}.json").write_text(json.dumps(data, indent=2))
(run / "runtime").symlink_to(runtime, target_is_directory=True)
for name in ["generate.sh", "grade.sh"]:
    contents = (template / name).read_text().replace("REWARD_CHECKOUT", shlex.quote(str(reward)))
    (run / name).write_text(contents)
print(run)
