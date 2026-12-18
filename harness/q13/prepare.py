"""Verify the frozen Q13 files or stage a new offline Claude Code task. No network calls."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q13 = "fa233655a4ef9c8759b304a2665941a1cd22a439b520285b62975df0c3161177"
SKILLS = ("slides-art", "slides-visual-check")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(data, digest, label):
    if sha(data) != digest:
        raise ValueError(f"Frozen file mismatch: {label}")


def verify():
    spec = json.loads((HERE / "manifest.json").read_bytes())
    meta = spec["components"]
    if spec["digest"] != Q13 or spec["candidate"] != "Q13" or set(meta["skills"]) != set(SKILLS):
        raise ValueError("Not the frozen Q13 bundle")
    check(json.dumps(meta, sort_keys=True).encode(), Q13, "manifest.json")
    systems = {"H0": b"", "B6": (HERE / "comparison/B6.md").read_bytes(),
               "Q13": (HERE / "system.md").read_bytes()}
    check(systems["Q13"], meta["router_sha256"], "system.md")
    check(systems["B6"], spec["b6_digest"], "B6")
    suffix = (HERE / "delivery.txt").read_bytes()
    check(suffix, spec["delivery_sha256"], "delivery.txt")
    skills = {}
    for name in SKILLS:
        body = (HERE / "skills" / name / "SKILL.md").read_bytes()
        check(body, meta["skills"][name]["sha256"], name)
        skills[name] = body
    return systems, skills, suffix


def prepare(brief, out, arm):
    systems, skills, suffix = verify()
    instruction = (brief / "instruction.md").read_text(encoding="utf-8")
    if not instruction.strip():
        raise ValueError("Empty instruction")
    material = brief / "material"
    if material.is_symlink() or any(p.is_symlink() for p in material.rglob("*")):
        raise ValueError("Supply local files in material/, not symlinks")
    if material.resolve() in (out.resolve(), *out.resolve().parents):
        raise ValueError("Output must be outside material/")
    out.mkdir(parents=True, exist_ok=False)
    work = out / "work"
    (work / "output").mkdir(parents=True)
    if material.exists():
        shutil.copytree(material, work / "material")
    if arm == "Q13":
        for name, body in skills.items():
            folder = work / ".claude" / "skills" / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_bytes(body)
    (out / "system.md").write_bytes(systems[arm])
    (out / "input.txt").write_bytes(instruction.encode() + suffix)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brief", type=Path, help="folder containing instruction.md and optional material/")
    parser.add_argument("--out", type=Path, help="new job folder, outside the repository")
    parser.add_argument("--arm", choices=["Q13", "B6", "H0"], default="Q13")
    args = parser.parse_args()
    if (args.brief is None) != (args.out is None):
        parser.error("Use --brief and --out together")
    if args.brief is None:
        verify()
        print("Verified Q13", Q13)
    else:
        prepare(args.brief, args.out, args.arm)
        print("Prepared", args.arm, args.out / "work")
