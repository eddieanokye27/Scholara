"""Deterministic checks of evaluation arithmetic, pairing and output integrity."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from scholara import evaluation as ev
from scholara.policies import Policy
from scholara.simulator import RandomStreams


def records():
    rows = []
    for seed in (1, 2):
        for r in (.25, .5, 1.):
            for p in ev.V1_POLICIES:
                completed = seed == 1
                rows.append(dict(seed=seed, target="naive_bayes", policy=p.value, r=r,
                                 status="completed" if completed else "budget_exhausted",
                                 answers=50 if completed else 100, required_count=8,
                                 true_mastery_fraction=.875 if completed else .75,
                                 completed=completed, premature=completed))
    return rows


def test_metrics_have_explicit_denominators_and_empty_groups():
    rows = records()[:1] + records()[9:10]
    result = ev.metrics(rows)
    assert result == dict(n=2, completed=1, noncompleted=1, premature=1, total_answers=150,
                         completion_rate=.5, mean_answers=75, completed_mean_answers=50,
                         true_mastery_fraction=.8125, premature_rate=.5,
                         premature_given_completion=1)
    assert ev.metrics(rows[1:])["completed_mean_answers"] is None
    assert ev.metrics(rows[1:])["premature_given_completion"] is None
    assert ev.metrics([])["mean_answers"] is None


def test_exact_percentile_interpolation():
    assert ev.quantile([3, 1, 2, 0], .025) == pytest.approx(.075)
    assert ev.quantile([3, 1, 2, 0], .975) == pytest.approx(2.925)
    assert ev.quantile([5], .5) == 5


def test_bootstrap_retains_pairing_and_reports_undefined_replicates(monkeypatch):
    draws = iter([[0, 0], [0, 1], [1, 0], [1, 1]])
    class ScriptedRandom:
        def __init__(self, seed):
            pass
        def choices(self, population, k):
            assert list(population) == [0, 1] and k == 2
            return next(draws)
    monkeypatch.setattr(ev, "Random", ScriptedRandom)
    first = records()[:1] + records()[9:10]
    second = deepcopy(first)
    for row in second:
        row["answers"] += 2
    comparisons = ev.paired_intervals({"a": first, "b": second}, seed=1, resamples=4)
    all_answers = next(row for row in comparisons if row["metric"] == "mean_answers")
    assert all_answers["difference_a_minus_b"] == -2
    assert all_answers["lower_95"] == all_answers["upper_95"] == -2
    conditional = next(row for row in comparisons if row["metric"] == "completed_mean_answers")
    assert conditional["valid_resamples"] == 3
    assert conditional["lower_95"] is None  # < 95% defined.


def test_bootstrap_reproducible_symmetric_and_alignment_checked():
    first = records()[:1] + records()[9:10]
    second = deepcopy(first)
    second[0]["answers"] = 60
    a = ev.paired_intervals({"a": first, "b": second}, seed=9, resamples=80)
    assert a == ev.paired_intervals({"a": first, "b": second}, seed=9, resamples=80)
    reverse = ev.paired_intervals({"b": second, "a": first}, seed=9, resamples=80)
    for left, right in zip(a, reverse):
        assert left["difference_a_minus_b"] == -right["difference_a_minus_b"]
        if left["lower_95"] is not None:
            assert left["lower_95"] == pytest.approx(-right["upper_95"])
    with pytest.raises(ValueError, match="aligned"):
        ev.paired_intervals({"a": first, "b": second[::-1]}, seed=1, resamples=2)
    with pytest.raises(ValueError, match="positive"):
        ev.paired_intervals({"a": first}, seed=1, resamples=0)


@pytest.mark.parametrize("mutate", [
    lambda rows: rows.pop(),
    lambda rows: rows.append(rows[0]),
    lambda rows: rows[0].update(true_mastery_fraction=float("nan")),
    lambda rows: rows[0].update(answers=True),
    lambda rows: rows[0].update(premature=False),
    lambda rows: rows[0].update(completed=False),
    lambda rows: rows[0].update(required_count=7),
    lambda rows: rows[0].update(status="active"),
    lambda rows: rows[0].update(r=True),
])
def test_reject_inconsistent_or_unpaired_records(mutate):
    rows = records()
    mutate(rows)
    with pytest.raises(ValueError):
        ev.validate_records(rows)


def test_analysis_independent_of_input_order_and_zero_completions():
    rows = records()
    bootstrap = dict(seed=1, resamples=10)
    assert ev.analyze(rows, bootstrap) == ev.analyze(rows[::-1], bootstrap)
    for row in rows:
        row.update(completed=False, premature=False, status="budget_exhausted", answers=100)
    summary, comparisons = ev.analyze(rows, bootstrap)
    assert all(row["completed_mean_answers"] is None for row in summary)
    assert all(row["difference_a_minus_b"] is None for row in comparisons
               if row["metric"] in ("completed_mean_answers", "premature_given_completion"))


def test_batch_shares_scenarios_draws_and_keeps_hidden_state_out_of_policy(monkeypatch):
    import scholara.session as session_module
    original_run = ev.run_simulation
    original_select = session_module.select_concept
    seen, calls, initial = {}, [], []
    def inspect_select(policy, order, mastery, graph, threshold):
        assert all(type(value) is float for value in mastery.values())
        calls.append(policy)
        return original_select(policy, order, mastery, graph, threshold)
    def inspect_run(scenario, target, policy, r):
        result = original_run(scenario, target, policy, r)
        initial.append((id(scenario), result.initial_mastery))
        assert not hasattr(result.session, "final_mastery")
        assert not hasattr(result.session, "trace")
        for step in result.trace:
            key = (step.concept, step.opportunity)
            value = step.response_draw, step.learning_draw
            assert seen.setdefault(key, value) == value
        return result
    monkeypatch.setattr(session_module, "select_concept", inspect_select)
    monkeypatch.setattr(ev, "run_simulation", inspect_run)
    rows = ev.run_batch([913])
    assert calls and len(rows) == 9
    assert len(set(initial)) == 1
    assert rows == ev.run_batch([913])
    ev.validate_records(rows)
    with pytest.raises(ValueError):
        ev.run_batch([913, 913])


@pytest.mark.parametrize("learning, expected_status, premature", [
    (.99, "completed", True), (0, "completed", False),
])
def test_completion_metrics_follow_final_hidden_transition(monkeypatch, learning, expected_status, premature):
    def uniform(self, concept, channel, opportunity):
        return .99 if channel == "initial" else 0 if channel == "response" else learning
    monkeypatch.setattr(RandomStreams, "uniform", uniform)
    rows = ev.run_batch([3])
    assert all(row["status"] == expected_status and row["premature"] == premature for row in rows)
    assert all(row["answers"] == 24 for row in rows)


def test_budget_failure_is_not_premature_completion(monkeypatch):
    monkeypatch.setattr(RandomStreams, "uniform", lambda *args: .99)
    rows = ev.run_batch([3])
    assert all(row["status"] == "budget_exhausted" and row["answers"] == 100 for row in rows)
    assert not any(row["premature"] for row in rows)


def test_protocol_disjoint_seeds_frozen_parameters_and_trace_selection():
    protocol = ev.load_protocol()
    assert len(protocol["final_seeds"]) == 200
    assert not set(protocol["final_seeds"]) & set(protocol["pilot_seeds"])
    rows = ev.run_batch([10, 9])
    examples = ev.trace_examples(rows)
    assert len(examples) == 27
    for example in examples:
        matching = [row for row in rows if row["r"] == example["r"] and row["policy"] == example["policy"]
                    and (row["premature"] if example["category"] == "premature_completion"
                         else row["completed"] and not row["premature"] if example["category"] == "true_completion"
                         else row["status"] == "budget_exhausted")]
        assert (example["record"]["seed"] if example["record"] else None) == min(
            (row["seed"] for row in matching), default=None)
        if matching:
            assert len(example["answers"]) == len(example["hidden_transitions"]) == example["record"]["answers"]


def test_bundle_exports_and_reanalysis(tmp_path, monkeypatch):
    protocol = ev.load_protocol()
    protocol["bootstrap"]["resamples"] = 8
    protocol["pilot_seeds"] = [1, 2]
    monkeypatch.setattr(ev, "load_protocol", lambda: protocol)
    monkeypatch.setattr(ev, "run_batch", lambda seeds: records())
    monkeypatch.setattr(ev, "trace_examples", lambda rows: [])
    out = tmp_path / "pilot"
    ev.main(["run", "--phase", "pilot", "--output", str(out)])
    assert ev.read_json(out / "records.json") == records()
    assert len((out / "records.csv").read_text().splitlines()) == 19
    manifest = ev.read_json(out / "manifest.json")
    for name, digest in manifest["artifact_sha256"].items():
        assert ev.sha256((out / name).read_bytes()).hexdigest() == digest
    assert "src/scholara/simulator.py" in manifest["source_sha256"]
    again = tmp_path / "analysis"
    ev.main(["summarize", "--input", str(out), "--output", str(again)])
    for name in ("summary.json", "comparisons.json", "report.md"):
        assert (again / name).read_bytes() == (out / name).read_bytes()
    before = (out / "records.json").read_bytes()
    with pytest.raises(SystemExit):
        ev.main(["run", "--output", str(out)])
    assert before == (out / "records.json").read_bytes()


def test_failed_bundle_write_never_publishes_partial_results(tmp_path, monkeypatch):
    monkeypatch.setattr(ev, "load_protocol", lambda: {"pilot_seeds": [1, 2]})
    monkeypatch.setattr(ev, "run_batch", lambda seeds: records())
    monkeypatch.setattr(ev, "export_analysis", lambda *args: (_ for _ in ()).throw(OSError("disk full")))
    out = tmp_path / "failed"
    with pytest.raises(SystemExit):
        ev.main(["run", "--output", str(out)])
    assert not out.exists()
    assert list(tmp_path.iterdir()) == []


def test_freeze_and_tampered_bundle_rejected(tmp_path, monkeypatch):
    protocol = ev.load_protocol()
    bundle = tmp_path / "pilot"
    bundle.mkdir()
    rows = records()
    ev.write_json(bundle / "records.json", rows)
    ev.write_json(bundle / "protocol.json", protocol)
    manifest = {"phase": "pilot", "source_sha256": ev.source_manifest()["source_sha256"],
                "artifact_sha256": {"records.json": ev.sha256((bundle / "records.json").read_bytes()).hexdigest()}}
    ev.write_json(bundle / "manifest.json", manifest)
    # Incomplete pilot cannot create a freeze.
    with pytest.raises(ValueError, match="complete pilot"):
        ev.freeze_pilot(bundle, tmp_path / "freeze.json")
    (bundle / "records.json").write_text("[]")
    with pytest.raises(ValueError, match="integrity"):
        ev.verified_bundle(bundle)
    with pytest.raises(SystemExit):
        ev.main(["summarize", "--input", str(bundle), "--output", str(tmp_path / "bad")])


def test_final_rejects_source_drift(monkeypatch):
    import builtins
    real_read = ev.read_json
    def read(path):
        if Path(path).name == "freeze-v1.json":
            return {"protocol_sha256": ev.sha256(ev.PROTOCOL_PATH.read_bytes()).hexdigest(),
                    "source_sha256": {"different.py": "wrong"}}
        return real_read(path)
    monkeypatch.setattr(ev, "read_json", read)
    with pytest.raises(ValueError, match="sources changed"):
        ev.check_final_freeze()
