"""Offline compliance-as-code monitor for synthetic AI deployment receipts."""
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

def stamp(s):
    t = datetime.fromisoformat(s)
    if t.tzinfo is None:
        raise ValueError("timestamp requires an offset")
    return t

def load(path):
    return json.loads(path.read_text())

def emit(inventory, observed, controls, now):
    rows = []
    for system, approved in sorted(inventory.items()):
        snapshot = observed.get(system)
        for control in controls:
            field = control["field"]
            actual = snapshot.get(field) if isinstance(snapshot, dict) else None
            expected = approved[field]
            status, reason = "UNKNOWN", "receipt missing or not an object"
            if isinstance(snapshot, dict):
                try:
                    age = (now - stamp(snapshot["captured_at"])).total_seconds() / 3600
                    if age < 0 or age > control["max_age_hours"]:
                        reason = "receipt is stale or future-dated"
                    elif actual is None or type(actual) is not type(expected):
                        reason = "field missing or has wrong type"
                    elif actual != expected:
                        status, reason = "FAIL", "drift from approved baseline"
                    else:
                        status, reason = "PASS", "matches approved baseline"
                except (TypeError, ValueError, KeyError):
                    reason = "invalid or missing receipt timestamp"
            rows.append({"system": system, "control": control["id"],
                         "owner": approved["owner"], "severity": control["severity"],
                         "framework_reference": control["framework_reference"],
                         "status": status, "reason": reason, "expected": expected,
                         "observed": actual, "captured_at": snapshot.get("captured_at") if isinstance(snapshot, dict) else None})
    for system in sorted(observed.keys() - inventory.keys()):
        rows.append({"system": system, "control": "AI-000", "owner": "AI Governance",
                     "severity": "high", "framework_reference": "NIST AI RMF MAP 1",
                     "status": "FAIL", "reason": "observed system not in approved inventory",
                     "expected": None, "observed": None, "captured_at": None})
    return rows

def main():
    root = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", type=Path, default=root/"fixtures/inventory.json")
    p.add_argument("--observed", type=Path, default=root/"fixtures/observed.json")
    p.add_argument("--controls", type=Path, default=root/"controls.json")
    p.add_argument("--as-of", type=stamp, default=datetime.now(timezone.utc))
    p.add_argument("--out", type=Path, default=Path("out"))
    args = p.parse_args()
    try:
        inventory, observed, controls = (load(x) for x in (args.inventory, args.observed, args.controls))
        if not isinstance(inventory, dict) or not inventory or not isinstance(observed, dict) or not isinstance(controls, list) or not controls:
            raise ValueError("expected nonempty inventory and controls, plus observed object")
        rows = emit(inventory, observed, controls, args.as_of)
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out/"evidence.json").write_text(json.dumps({"as_of": args.as_of.isoformat(), "mode": "offline snapshots", "results": rows}, indent=2) + "\n")
        fields = list(rows[0])
        with (args.out/"evidence.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows({k: ("'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v) for k, v in row.items()} for row in rows)
        counts = {key: sum(r["status"] == key for r in rows) for key in ("PASS", "FAIL", "UNKNOWN")}
        (args.out/"summary.md").write_text("# AI control assessment\n\n" + "\n".join(f"- {k}: {v}" for k, v in counts.items()) + "\n")
        print(counts)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        p.exit(3, f"Monitor input/output error: {e}\n")
    return 2 if counts["FAIL"] else 1 if counts["UNKNOWN"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
