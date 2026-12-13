"""
Verification tests (Report Section 4).

Executes the Assignment 3 verification plan:
  Obligation 3 (selected, system level): eligible observations are grouped by
  urgency and proportions are computed from the correct eligible counts.
  Oracle: the controlled dataset from A3 Q9 with hand-calculated expected values
  (routine 8/10 correct = 80%, critical 6/10 = 60%, gap 20 pp, 2 excluded
  observations do not contribute), extended to sensitivity/specificity.
Supporting checks for Obligations 1 and 2 and metamorphic relations.

Run:  pytest -v tests/
"""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import urgency_pipeline as up  # noqa: E402


# ---------------------------------------------------------------------------
# Controlled dataset (A3 Obligation 3).  Hand-calculated expected values:
#   routine:  10 eligible reads, 8 correct  -> accuracy 0.80
#             positives: 4 (3 called yes)    -> sensitivity 3/4 = 0.75
#             negatives: 6 (5 called no)     -> specificity 5/6 = 0.8333
#   critical: 10 eligible reads, 6 correct  -> accuracy 0.60
#             positives: 5 (2 called yes)    -> sensitivity 2/5 = 0.40
#             negatives: 5 (4 called no)     -> specificity 4/5 = 0.80
#   excluded: 2 reads of a finding with no tier (both 'correct', so if they
#             leaked into any tier they would change the numbers)
# ---------------------------------------------------------------------------
def controlled_dataset():
    rows = []
    # routine finding "R": TP x3, FN x1, TN x5, FP x1
    for gt, call, n in [(1, 1, 3), (1, 0, 1), (0, 0, 5), (0, 1, 1)]:
        rows += [("R", gt, call)] * n
    # critical finding "C": TP x2, FN x3, TN x4, FP x1
    for gt, call, n in [(1, 1, 2), (1, 0, 3), (0, 0, 4), (0, 1, 1)]:
        rows += [("C", gt, call)] * n
    # excluded finding "X": 2 correct reads
    rows += [("X", 1, 1), ("X", 0, 0)]
    df = pd.DataFrame(rows, columns=["pathology", "ground_truth", "call"])
    df["probability"] = df["call"].astype(float)
    df["patient_id"] = np.arange(len(df))
    df["correct"] = (df["call"] == df["ground_truth"]).astype(int)
    mapping = {"R": "routine", "C": "critical", "X": None}
    return up.attach_tiers(df, mapping)


EXPECTED = {
    "routine": {"n_reads": 10, "accuracy": 0.80, "sensitivity": 0.75, "specificity": 5 / 6},
    "critical": {"n_reads": 10, "accuracy": 0.60, "sensitivity": 0.40, "specificity": 0.80},
}


# ---- Obligation 3: grouping and proportions (known expected cases) ----------
@pytest.mark.parametrize("tier", ["routine", "critical"])
def test_obligation3_known_values(tier):
    m = up.tier_metrics(controlled_dataset()).set_index("tier")
    for k, v in EXPECTED[tier].items():
        assert m.loc[tier, k] == pytest.approx(v), f"{tier} {k}"


def test_obligation3_accuracy_gap_is_20pp():
    m = up.tier_metrics(controlled_dataset()).set_index("tier")
    assert 100 * (m.loc["routine", "accuracy"] - m.loc["critical", "accuracy"]) == pytest.approx(20)


def test_obligation3_each_eligible_read_counted_once():
    df = controlled_dataset()
    m = up.tier_metrics(df)
    assert m["n_reads"].sum() == df["eligible"].sum() == 20
    assert (m[["TP", "FN", "TN", "FP"]].sum(axis=1) == m["n_reads"]).all()


# ---- Obligation 1: eligibility decision preserves excluded observations -----
def test_obligation1_excluded_kept_with_reason():
    df = controlled_dataset()
    ex = df[~df["eligible"]]
    assert len(ex) == 2 and (ex["pathology"] == "X").all()
    assert ex["exclusion_reason"].str.startswith("no defensible urgency tier").all()
    assert up.exclusion_summary(df)["n_reads"].sum() == 2


# ---- Obligation 2: correct/incorrect classification against the reference ---
def test_obligation2_call_and_correctness():
    df = pd.DataFrame({"probability": [0.0, 0.49, 0.5, 0.9, 0.2, 0.7],
                       "ground_truth": [0, 0, 1, 1, 1, 0]})
    out = up.add_binary_call(df, threshold=0.5)
    assert out["call"].tolist() == [0, 0, 1, 1, 0, 1]
    assert out["correct"].tolist() == [1, 1, 1, 1, 0, 0]


def test_hidden_subquestion_zero_probability_is_no():
    df = pd.DataFrame({"probability": [0.0], "ground_truth": [1]})
    assert up.add_binary_call(df)["call"].iloc[0] == 0


# ---- Metamorphic relations (general properties) ----------------------------
def test_metamorphic_row_order_invariant():
    df = controlled_dataset()
    a = up.tier_metrics(df).set_index("tier")
    b = up.tier_metrics(df.sample(frac=1, random_state=1)).set_index("tier")
    pd.testing.assert_frame_equal(a.sort_index(), b.sort_index(), check_like=True)


def test_metamorphic_duplication_invariant():
    df = controlled_dataset()
    a = up.tier_metrics(df).set_index("tier")
    b = up.tier_metrics(pd.concat([df, df])).set_index("tier")
    for k in ["sensitivity", "specificity", "accuracy"]:
        assert np.allclose(a[k].sort_index(), b[k].sort_index())


def test_metamorphic_swapping_tier_labels_swaps_results():
    df = controlled_dataset()
    swapped = up.attach_tiers(df, {"R": "critical", "C": "routine", "X": None})
    a = up.tier_metrics(df).set_index("tier")
    b = up.tier_metrics(swapped).set_index("tier")
    assert a.loc["routine", "sensitivity"] == pytest.approx(b.loc["critical", "sensitivity"])


# ---- Sensitivity-analysis machinery ----------------------------------------
def test_reassignment_zero_reproduces_nominal():
    df = controlled_dataset().assign(
        tier=lambda d: d["tier"].replace({"critical": "time-sensitive"}))
    units = up.unit_counts(df)
    nominal = up.gap(up._rates_by_tier(units), "sensitivity")
    run = up.reassignment_run(units, 0.0, np.random.default_rng(0))
    assert run["n_moved"] == 0
    assert run["sens_gap_pp"] == pytest.approx(nominal)


def test_reassignment_full_swap_negates_gap():
    df = controlled_dataset().assign(
        tier=lambda d: d["tier"].replace({"critical": "time-sensitive"}))
    units = up.unit_counts(df)
    nominal = up.gap(up._rates_by_tier(units), "sensitivity")
    run = up.reassignment_run(units, 1.0, np.random.default_rng(0))
    assert run["sens_gap_pp"] == pytest.approx(-nominal)


def test_kappa_perfect_and_two_level_count():
    inv = pd.Series(["critical", "routine", "time-sensitive"])
    assert up.tier_agreement(inv, inv)["cohen_kappa"] == pytest.approx(1.0)
    ref = pd.Series(["routine", "routine", "time-sensitive"])
    assert up.tier_agreement(inv, ref)["n_two_level_disagreements"] == 1
