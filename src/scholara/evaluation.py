"""Reproducible synthetic evaluation. No learner UI or policy imports this module."""

import argparse
import csv
from dataclasses import asdict
from hashlib import sha256
from itertools import combinations
import json
from math import ceil, isfinite
from pathlib import Path
import platform
from random import Random
import subprocess
import tempfile

from scholara.bkt import BKTParameters
from scholara.graph import GRAPH_VERSION, PrerequisiteGraph
from scholara.policies import Policy
from scholara.session import SessionStatus
from scholara.simulator import StudentScenario, run_simulation


ROOT = Path(__file__).resolve().parents[2]
PROTOCOL_PATH = ROOT / "experiments" / "protocol-v1.json"
V1_POLICIES = (Policy.FIXED_ORDER, Policy.WEAKEST_FIRST, Policy.PREREQUISITE_AWARE)
METRICS = (
    "completion_rate", "mean_answers", "completed_mean_answers",
    "true_mastery_fraction", "premature_rate", "premature_given_completion",
)


def read_json(path):
    def invalid(value):
        raise ValueError(f"Non-finite JSON number: {value}")
    return json.loads(Path(path).read_text(encoding="utf-8"), parse_constant=invalid)


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def load_protocol():
    protocol = read_json(PROTOCOL_PATH)
    # Fail if core configuration has drifted away from the frozen specification.
    graph = asdict(PrerequisiteGraph())
    graph = json.loads(json.dumps(graph))
    if (protocol["graph"] != graph or protocol["graph_version"] != GRAPH_VERSION
            or protocol["bkt"] != asdict(BKTParameters())
            or protocol["policies"] != [p.value for p in V1_POLICIES]
            or protocol["target"] != "naive_bayes"
            or protocol["threshold"] != .9 or protocol["question_budget"] != 100
            or protocol["r_values"] != [.25, .5, 1.]):
        raise ValueError("Frozen protocol and implementation configuration differ")
    pilot, final = protocol["pilot_seeds"], protocol["final_seeds"]
    if len(pilot) != 20 or len(final) != 200 or len(set(pilot + final)) != 220:
        raise ValueError("Protocol needs 20 development and 200 disjoint final seeds")
    return protocol


def result_record(seed, r, result):
    session = result.session
    mastered = sum(value for concept, value in result.final_mastery
                   if concept in session.required_concepts)
    completed = session.status is SessionStatus.COMPLETED
    return {
        "seed": seed, "target": session.target, "policy": session.policy.value, "r": r,
        "status": session.status.value, "answers": session.question_count,
        "required_count": len(session.required_concepts),
        "true_mastery_fraction": mastered / len(session.required_concepts),
        "completed": completed, "premature": completed and mastered < len(session.required_concepts),
    }


def run_batch(seeds, r_values=(.25, .5, 1.), policies=V1_POLICIES):
    """Return evaluator records; each policy receives only existing tutor inputs."""
    seeds = list(seeds)
    if not seeds or len(seeds) != len(set(seeds)):
        raise ValueError("Student seeds must be nonempty and unique")
    rows = []
    for seed in seeds:
        scenario = StudentScenario(seed)
        for r in r_values:
            for policy in policies:
                result = run_simulation(scenario, "naive_bayes", policy, r=r)
                rows.append(result_record(seed, r, result))
    return rows


def validate_records(rows, policies=V1_POLICIES):
    """Require a complete rectangular design and internally consistent outcomes."""
    fields = {"seed", "target", "policy", "r", "status", "answers", "required_count",
              "true_mastery_fraction", "completed", "premature"}
    if not isinstance(rows, list) or not rows:
        raise ValueError("Results must be a nonempty list")
    keys = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError("Invalid result fields")
        seed, answers, fraction = row["seed"], row["answers"], row["true_mastery_fraction"]
        if type(seed) is not int or seed < 0 or type(answers) is not int or not 8 <= answers <= 100:
            raise ValueError("Invalid seed or answer count")
        if (row["target"] != "naive_bayes" or type(row["required_count"]) is not int
                or row["required_count"] != 8 or row["policy"] not in [p.value for p in policies]
                or type(row["r"]) not in (int, float) or row["r"] not in (.25, .5, 1.)):
            raise ValueError("Invalid experimental configuration")
        if type(fraction) not in (int, float) or not isfinite(fraction) or fraction not in [i / 8 for i in range(9)]:
            raise ValueError("Invalid true mastery fraction")
        if type(row["completed"]) is not bool or type(row["premature"]) is not bool:
            raise ValueError("Outcome flags must be boolean")
        if row["status"] not in ("completed", "budget_exhausted"):
            raise ValueError("Unexpected terminal status for repeatable opportunities")
        if (row["completed"] != (row["status"] == "completed")
                or row["premature"] != (row["completed"] and fraction < 1)
                or (not row["completed"] and answers != 100)):
            raise ValueError("Inconsistent terminal outcome")
        key = (seed, row["r"], row["policy"])
        if key in keys:
            raise ValueError("Duplicate student/setting/policy result")
        keys.add(key)
    expected = {(seed, r, p.value) for seed in {row["seed"] for row in rows}
                for r in (.25, .5, 1.) for p in policies}
    if keys != expected:
        raise ValueError("Missing paired student outcomes")


def metrics(rows):
    """Ratios use explicit student/completion denominators; empty ratios are null."""
    n = len(rows)
    complete = sum(row["completed"] for row in rows)
    premature = sum(row["premature"] for row in rows)
    return {
        "n": n, "completed": complete, "noncompleted": n - complete,
        "premature": premature, "total_answers": sum(row["answers"] for row in rows),
        "completion_rate": complete / n if n else None,
        "mean_answers": sum(row["answers"] for row in rows) / n if n else None,
        "completed_mean_answers": sum(row["answers"] for row in rows if row["completed"]) / complete if complete else None,
        "true_mastery_fraction": sum(row["true_mastery_fraction"] for row in rows) / n if n else None,
        "premature_rate": premature / n if n else None,
        "premature_given_completion": premature / complete if complete else None,
    }


def quantile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = ceil(position)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def paired_intervals(groups, *, seed, resamples):
    """Aligned lists contain the same student order for every policy."""
    if type(resamples) is not int or resamples < 1:
        raise ValueError("Resamples must be a positive integer")
    policies = list(groups)
    ids = [[row["seed"] for row in groups[p]] for p in policies]
    if not ids[0] or any(other != ids[0] for other in ids):
        raise ValueError("Bootstrap groups must have aligned student IDs")
    pairs = list(combinations(policies, 2))
    draws = {(a, b, metric): [] for a, b in pairs for metric in METRICS}
    observed = {p: metrics(groups[p]) for p in policies}
    rng = Random(seed)
    for _ in range(resamples):
        indices = rng.choices(range(len(ids[0])), k=len(ids[0]))
        sampled = {p: metrics([groups[p][i] for i in indices]) for p in policies}
        for a, b in pairs:
            for metric in METRICS:
                left, right = sampled[a][metric], sampled[b][metric]
                if left is not None and right is not None:
                    draws[a, b, metric].append(left - right)
    results = []
    for (a, b, metric), values in draws.items():
        left, right = observed[a][metric], observed[b][metric]
        difference = left - right if left is not None and right is not None else None
        defined = difference is not None and len(values) >= ceil(.95 * resamples)
        results.append({
            "policy_a": a, "policy_b": b, "metric": metric, "difference_a_minus_b": difference,
            "lower_95": quantile(values, .025) if defined else None,
            "upper_95": quantile(values, .975) if defined else None,
            "valid_resamples": len(values), "resamples": resamples,
        })
    return results


def analyze(rows, bootstrap, policies=V1_POLICIES):
    validate_records(rows, policies)
    summaries, comparisons = [], []
    for r in (.25, .5, 1.):
        groups = {p.value: sorted((row for row in rows if row["r"] == r and row["policy"] == p.value),
                                 key=lambda row: row["seed"]) for p in policies}
        summaries.extend({"r": r, "policy": p, **metrics(group)} for p, group in groups.items())
        comparisons.extend({"r": r, **comparison} for comparison in paired_intervals(
            groups, seed=bootstrap["seed"], resamples=bootstrap["resamples"]))
    return summaries, comparisons


def trace_examples(rows, policies=V1_POLICIES):
    examples = []
    for r in (.25, .5, 1.):
        for policy in policies:
            group = sorted((row for row in rows if row["r"] == r and row["policy"] == policy.value),
                           key=lambda row: row["seed"])
            categories = {
                "true_completion": lambda row: row["completed"] and not row["premature"],
                "premature_completion": lambda row: row["premature"],
                "budget_exhausted": lambda row: row["status"] == "budget_exhausted",
            }
            for category, matches in categories.items():
                row = next((row for row in group if matches(row)), None)
                example = {"r": r, "policy": policy.value, "category": category, "record": row}
                if row:
                    result = run_simulation(StudentScenario(row["seed"]), row["target"], policy, r=r)
                    if result_record(row["seed"], r, result) != row:
                        raise ValueError("Trace replay differs from exported outcome")
                    example.update(
                        initial_mastery=dict(result.initial_mastery), final_mastery=dict(result.final_mastery),
                        answers=[asdict(answer) for answer in result.session.answer_history],
                        hidden_transitions=[asdict(step) for step in result.trace],
                    )
                examples.append(example)
    return examples


def source_manifest(protocol_path=PROTOCOL_PATH):
    files = sorted((ROOT / "src" / "scholara").glob("*.py"))
    files += [ROOT / "pyproject.toml", ROOT / "data" / "prerequisite_graph_v1.json", protocol_path]
    try:
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True))
    except (OSError, subprocess.CalledProcessError):
        revision, dirty = None, None
    return {"python": platform.python_version(), "implementation": platform.python_implementation(),
            "git_revision": revision, "working_tree_dirty": dirty,
            "source_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in files}}


def write_csv(path, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def report(phase, summaries, comparisons):
    lines = [f"# {phase.capitalize()} synthetic simulation evaluation", "",
             "All rates are proportions. Differences are policy A minus policy B. "
             "Intervals are marginal paired-student 95% percentile intervals.", "",
             "| r | Policy | Completed / N | Failures | Mean answers, all | Mean answers, completed | True mastery fraction | Premature / all | Premature / completed |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    def number(value):
        return "undefined" if value is None else f"{value:.4f}"
    for row in summaries:
        lines.append(f'| {row["r"]} | {row["policy"]} | {row["completed"]}/{row["n"]} | {row["noncompleted"]} | '
                     f'{number(row["mean_answers"])} | {number(row["completed_mean_answers"])} | '
                     f'{number(row["true_mastery_fraction"])} | {row["premature"]}/{row["n"]} | '
                     f'{row["premature"]}/{row["completed"]} |')
    lines += ["", "Completed-only means use different policy-dependent groups of students. "
              "Interpret them alongside failure counts and all-session answers. A lower answer count can accompany premature completion.",
              "", "| r | A | B | Metric | Difference | Lower 95% | Upper 95% | Valid replicates |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for row in comparisons:
        lines.append(f'| {row["r"]} | {row["policy_a"]} | {row["policy_b"]} | {row["metric"]} | '
                     f'{number(row["difference_a_minus_b"])} | {number(row["lower_95"])} | '
                     f'{number(row["upper_95"])} | {row["valid_resamples"]}/{row["resamples"]} |')
    lines += ["", "Undefined conditional estimates are JSON null and blank CSV cells. "
              "Intervals require a defined point estimate and at least 95% valid resamples. "
              "Intervals have no multiple-comparison adjustment.",
              "", "Traces select the smallest seed within each outcome category for each policy and r. "
              "A null record means the category was absent. Trace hidden states are evaluator-only.",
              "", "These outcomes describe the specified synthetic environment. Initialization remains "
              "prerequisite-structured even at r=1. Parameters and prerequisite relationships are assumptions. "
              "Human learning benefits require separate evidence.", ""]
    return "\n".join(lines)


def export_analysis(directory, phase, rows, protocol, policies=V1_POLICIES):
    summaries, comparisons = analyze(rows, protocol["bootstrap"], policies)
    write_json(directory / "summary.json", summaries)
    write_json(directory / "comparisons.json", comparisons)
    write_csv(directory / "summary.csv", summaries)
    write_csv(directory / "comparisons.csv", comparisons)
    (directory / "report.md").write_text(report(phase, summaries, comparisons), encoding="utf-8")


def verified_bundle(directory):
    manifest = read_json(directory / "manifest.json")
    for name, digest in manifest["artifact_sha256"].items():
        if Path(name).name != name or sha256((directory / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Bundle integrity check failed for {name}")
    return manifest


def freeze_pilot(directory, output):
    protocol = load_protocol()
    manifest = verified_bundle(directory)
    rows = read_json(directory / "records.json")
    validate_records(rows)
    if (manifest["phase"] != "pilot" or len(rows) != 180
            or {row["seed"] for row in rows} != set(protocol["pilot_seeds"])
            or read_json(directory / "protocol.json") != protocol
            or manifest["source_sha256"] != source_manifest()["source_sha256"]):
        raise ValueError("Freeze requires a complete pilot from the current sources and protocol")
    freeze = {
        "protocol_sha256": sha256(PROTOCOL_PATH.read_bytes()).hexdigest(),
        "source_sha256": manifest["source_sha256"],
        "pilot_manifest_sha256": sha256((directory / "manifest.json").read_bytes()).hexdigest(),
        "pilot_path": str(directory),
        "statement": "Development pilot passed validation; protocol frozen before final evaluation.",
    }
    with output.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(freeze, indent=2) + "\n")


def check_final_freeze():
    freeze = read_json(ROOT / "experiments" / "freeze-v1.json")
    if (freeze["protocol_sha256"] != sha256(PROTOCOL_PATH.read_bytes()).hexdigest()
            or freeze["source_sha256"] != source_manifest()["source_sha256"]):
        raise ValueError("Frozen protocol or sources changed; use a new version for a changed experiment")
    return freeze


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "summarize", "freeze"))
    parser.add_argument("--phase", choices=("pilot", "final"), default="pilot")
    parser.add_argument("--input", type=Path, help="Existing result directory for summarize or freeze")
    parser.add_argument("--output", type=Path, required=True,
                        help="New bundle directory, or new freeze JSON file for freeze")
    args = parser.parse_args(argv)
    try:
        if args.output.exists():
            raise ValueError(f"Output already exists: {args.output}")
        if args.command in ("summarize", "freeze") and args.input is None:
            raise ValueError("--input is required for summarize and freeze")
        if args.command == "freeze":
            freeze_pilot(args.input, args.output)
            print(f"Protocol frozen in {args.output}")
            return
        protocol = load_protocol() if args.command == "run" else read_json(args.input / "protocol.json")
        phase = args.phase
        provenance = source_manifest()
        if args.command == "run":
            if phase == "final":
                provenance["freeze"] = check_final_freeze()
            seeds = protocol["pilot_seeds" if phase == "pilot" else "final_seeds"]
            rows = run_batch(seeds)
            if {row["seed"] for row in rows} != set(seeds):
                raise ValueError("Batch student IDs differ from the protocol")
        else:
            manifest = verified_bundle(args.input)
            rows = read_json(args.input / "records.json")
            phase = manifest["phase"]
        # Construct a complete bundle first, then publish it with one directory rename.
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".evaluation-", dir=args.output.parent) as temporary:
            bundle = Path(temporary) / "bundle"
            bundle.mkdir()
            export_analysis(bundle, phase, rows, protocol)
            write_json(bundle / "protocol.json", protocol)
            write_json(bundle / "records.json", rows)
            write_csv(bundle / "records.csv", rows)
            if args.command == "run":
                write_json(bundle / "traces.json", trace_examples(rows))
            provenance.update(phase=phase, sessions=len(rows), protocol_sha256=sha256(
                (bundle / "protocol.json").read_bytes()).hexdigest(),
                artifact_sha256={path.name: sha256(path.read_bytes()).hexdigest() for path in sorted(bundle.iterdir())})
            if args.command == "summarize":
                provenance["original_manifest"] = manifest
            write_json(bundle / "manifest.json", provenance)
            bundle.rename(args.output)
        print(f"{phase.upper()} synthetic evaluation: {len(rows)} sessions saved to {args.output}")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f"Evaluation failed: {exc}\n")


if __name__ == "__main__":
    main()
