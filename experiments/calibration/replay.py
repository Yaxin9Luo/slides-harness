"""Paired static recapture for one V3.3 record. No new Judge calls or writes to the source run."""
import argparse
import copy
import csv
import json
from pathlib import Path
import sys
import tempfile

import aesthetic_facts
import l3_slides_facts
import l3_v31
import severity


def replay(record, deck, shots, layout):
    params = json.loads(Path(__file__).with_name("scheme-b.json").read_text())
    original = record["visual"]["v33"]["aesthetic_facts"]
    if record.get("l3_status") != "completed" or record.get("l3_mode") != "v33":
        raise ValueError("requires a completed v33 evaluation")
    if not (deck / "index.html").is_file() or not shots.is_dir():
        raise ValueError("missing raw deck or original stills")
    n = int(layout.get("slides") or layout.get("sections") or 0)
    if n != original["sections"] or n != len(list(shots.glob("*.png"))):
        raise ValueError("layout, original evaluation and still counts must match")
    results = []
    server, base = l3_v31._serve(deck)
    try:
        for profile in (None, l3_v31.SLIDES_EVAL_B):
            with tempfile.TemporaryDirectory() as root:
                packet = Path(root)
                (packet / "1920x1080").symlink_to(shots.resolve(), target_is_directory=True)
                dom_file = packet / "dom_facts.json"
                l3_v31.capture_dom_facts(base + "index.html", layout, dom_file, {"capture_profile": profile})
                dom = json.loads(dom_file.read_text())
                if dom.get("capture_profile") != profile:
                    raise ValueError("capture profile mismatch")
                if l3_slides_facts._dom_looks_stuck(dom):
                    if profile:
                        raise ValueError("stuck navigation during corrected capture")
                    # A live run may fall back to measure. Do not reconstruct that from PNGs.
                    print("stuck default DOM, omitting recaptured_default", file=sys.stderr)
                    continue
                facts = aesthetic_facts.analyse(packet, profile="slides_v33")
                results.append((profile or "recaptured_default", facts, dom.get("recovered_fade", False)))
    finally:
        server.shutdown()
        server.server_close()
    for source, facts, recovered in [("saved", original, None), *results]:
        r = copy.deepcopy(record)
        r["visual"]["v33"]["aesthetic_facts"] = facts
        old = severity.score(r)
        new = severity.score(r, scoring="continuous_scalar", params=params)
        if old["masked"] or new["masked"]:
            raise ValueError("masked record")
        yield dict(source=source, recovered_fade=recovered, tiered=old["R"], scheme_b=new["R"],
                   static_b=new["v33"]["S_static"], motion_b=new["v33"]["S_motion"],
                   equal_boxes=facts["composition"]["equal_boxes"],
                   changed_fields="|".join(sorted(k for k in facts if facts[k] != original.get(k))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("record", "deck", "shots", "layout"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    rows = list(replay(json.loads(args.record.read_text()), args.deck, args.shots, json.loads(args.layout.read_text())))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
