"""Versioned exploratory evaluation with goal-first instead of fixed-order."""

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from scholara import evaluation as base
from scholara.bkt import BKTParameters
from scholara.graph import GRAPH_VERSION, PrerequisiteGraph
from scholara.policies import Policy


ROOT = Path(__file__).resolve().parents[2]
PROTOCOL_PATH = ROOT / "experiments" / "protocol-v2.json"
FREEZE_PATH = ROOT / "experiments" / "freeze-v2.json"
POLICIES = (Policy.GOAL_FIRST, Policy.WEAKEST_FIRST, Policy.PREREQUISITE_AWARE)


def load_protocol():
    protocol = base.read_json(PROTOCOL_PATH)
    graph = json.loads(json.dumps(asdict(PrerequisiteGraph())))
    if (protocol["protocol_version"] != "evaluation-v2"
            or protocol["analysis_status"] != "exploratory_post_v1"
            or protocol["graph"] != graph or protocol["graph_version"] != GRAPH_VERSION
            or protocol["bkt"] != asdict(BKTParameters())
            or protocol["policies"] != [policy.value for policy in POLICIES]
            or protocol["target"] != "naive_bayes"
            or protocol["threshold"] != .9 or protocol["question_budget"] != 100
            or protocol["r_values"] != [.25, .5, 1.]):
        raise ValueError("Evaluation v2 protocol and implementation configuration differ")
    pilot, final = protocol["pilot_seeds"], protocol["final_seeds"]
    if (len(pilot) != 20 or len(final) != 200
            or any(type(seed) is not int or seed < 0 for seed in pilot + final)
            or len(set(pilot + final)) != 220):
        raise ValueError("Evaluation v2 needs 20 pilot and 200 disjoint final seeds")
    if (type(protocol["bootstrap"]["seed"]) is not int
            or type(protocol["bootstrap"]["resamples"]) is not int
            or protocol["bootstrap"]["resamples"] != 2000):
        raise ValueError("Evaluation v2 bootstrap settings differ")
    return protocol


def run_batch(seeds):
    """Pair all three policies on the same simulated student for each setting."""
    return base.run_batch(seeds, policies=POLICIES)


def export_analysis(directory, phase, rows, protocol):
    base.export_analysis(directory, phase, rows, protocol, POLICIES)
    report_path = directory / "report.md"
    report = report_path.read_text(encoding="utf-8")
    heading, body = report.split("\n", 1)
    report_path.write_text(
        f"{heading} — evaluation-v2 exploratory\n\n"
        "Goal-first replaces fixed-order in this separately versioned comparison. "
        "The baseline was chosen after evaluation-v1 outcomes were known; "
        "these results do not supersede that experiment.\n" + body,
        encoding="utf-8",
    )


def freeze_pilot(directory, output):
    protocol = load_protocol()
    manifest = base.verified_bundle(directory)
    rows = base.read_json(directory / "records.json")
    base.validate_records(rows, POLICIES)
    if (manifest["phase"] != "pilot" or len(rows) != 180
            or {row["seed"] for row in rows} != set(protocol["pilot_seeds"])
            or base.read_json(directory / "protocol.json") != protocol
            or manifest["source_sha256"] != base.source_manifest(PROTOCOL_PATH)["source_sha256"]):
        raise ValueError("Evaluation v2 freeze requires a complete pilot from current sources")
    freeze = {
        "protocol_sha256": sha256(PROTOCOL_PATH.read_bytes()).hexdigest(),
        "source_sha256": manifest["source_sha256"],
        "pilot_manifest_sha256": sha256((directory / "manifest.json").read_bytes()).hexdigest(),
        "pilot_path": str(directory),
        "analysis_status": "exploratory_post_v1",
    }
    with output.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(freeze, indent=2) + "\n")


def check_final_freeze():
    freeze = base.read_json(FREEZE_PATH)
    if (freeze["protocol_sha256"] != sha256(PROTOCOL_PATH.read_bytes()).hexdigest()
            or freeze["source_sha256"] != base.source_manifest(PROTOCOL_PATH)["source_sha256"]):
        raise ValueError("Evaluation v2 protocol or sources changed after pilot freeze")
    return freeze


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "summarize", "freeze"))
    parser.add_argument("--phase", choices=("pilot", "final"), default="pilot")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.output.exists():
            raise ValueError(f"Output already exists: {args.output}")
        if args.command in ("summarize", "freeze") and args.input is None:
            raise ValueError("--input is required for summarize and freeze")
        if args.command == "freeze":
            freeze_pilot(args.input, args.output)
            print(f"Evaluation v2 protocol frozen in {args.output}")
            return
        protocol = load_protocol() if args.command == "run" else base.read_json(args.input / "protocol.json")
        if protocol["protocol_version"] != "evaluation-v2" or protocol["policies"] != [p.value for p in POLICIES]:
            raise ValueError("Input is not an evaluation-v2 bundle")
        phase = args.phase
        provenance = base.source_manifest(PROTOCOL_PATH)
        if args.command == "run":
            if phase == "final":
                provenance["freeze"] = check_final_freeze()
            seeds = protocol["pilot_seeds" if phase == "pilot" else "final_seeds"]
            rows = run_batch(seeds)
            if {row["seed"] for row in rows} != set(seeds):
                raise ValueError("Batch student IDs differ from evaluation-v2 protocol")
        else:
            manifest = base.verified_bundle(args.input)
            rows = base.read_json(args.input / "records.json")
            phase = manifest["phase"]
            base.validate_records(rows, POLICIES)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".evaluation-v2-", dir=args.output.parent) as temporary:
            bundle = Path(temporary) / "bundle"
            bundle.mkdir()
            export_analysis(bundle, phase, rows, protocol)
            base.write_json(bundle / "protocol.json", protocol)
            base.write_json(bundle / "records.json", rows)
            base.write_csv(bundle / "records.csv", rows)
            if args.command == "run":
                base.write_json(bundle / "traces.json", base.trace_examples(rows, POLICIES))
            provenance.update(
                phase=phase, sessions=len(rows),
                protocol_sha256=sha256((bundle / "protocol.json").read_bytes()).hexdigest(),
                artifact_sha256={path.name: sha256(path.read_bytes()).hexdigest() for path in sorted(bundle.iterdir())},
            )
            if args.command == "summarize":
                provenance["original_manifest"] = manifest
            base.write_json(bundle / "manifest.json", provenance)
            bundle.rename(args.output)
        print(f"{phase.upper()} exploratory evaluation v2: {len(rows)} sessions saved to {args.output}")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f"Evaluation v2 failed: {exc}\n")


if __name__ == "__main__":
    main()
