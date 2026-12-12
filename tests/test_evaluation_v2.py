"""Checks for the separate exploratory goal-first comparison."""

from scholara import evaluation as v1
from scholara import evaluation_v2 as v2
from scholara.policies import Policy


def test_v2_protocol_keeps_fair_settings_and_new_seeds():
    old, new = v1.load_protocol(), v2.load_protocol()
    assert new["policies"] == [policy.value for policy in v2.POLICIES]
    assert v2.POLICIES == (Policy.GOAL_FIRST, Policy.WEAKEST_FIRST, Policy.PREREQUISITE_AWARE)
    for field in ("target", "graph", "bkt", "threshold", "question_budget", "r_values", "stream_version"):
        assert new[field] == old[field]
    assert not set(new["pilot_seeds"] + new["final_seeds"]) & set(old["pilot_seeds"] + old["final_seeds"])


def test_v2_batch_pairs_three_policies_without_changing_v1_batch():
    seed = 202612150001
    newer = v2.run_batch([seed])
    older = v1.run_batch([seed])
    assert len(newer) == len(older) == 9
    assert {row["policy"] for row in newer} == {policy.value for policy in v2.POLICIES}
    assert {row["policy"] for row in older} == {policy.value for policy in v1.V1_POLICIES}
    v1.validate_records(newer, v2.POLICIES)
    assert newer == v2.run_batch([seed])


def test_v2_analysis_and_trace_replay_use_goal_first():
    rows = v2.run_batch([202612150001, 202612150002])
    summary, comparisons = v1.analyze(rows, {"seed": 9, "resamples": 20}, v2.POLICIES)
    assert len(summary) == 9
    assert len(comparisons) == 54
    traces = v1.trace_examples(rows, v2.POLICIES)
    assert len(traces) == 27
    assert any(trace["policy"] == "goal_first" and trace["record"] for trace in traces)
