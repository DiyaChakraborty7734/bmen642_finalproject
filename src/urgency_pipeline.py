"""
urgency_pipeline.py
Core functions for the BMEN 642 final project:
"Clinical urgency and interpretation accuracy" - computational realization.

Pipeline (see README for the full workflow):
  raw reads -> eligible reads (scope + participants) -> binary calls
  -> urgency tier attached from a mapping -> eligibility decision
  -> per-tier sensitivity / specificity / accuracy
  -> case-clustered bootstrap confidence intervals
  -> label-reassignment sensitivity analysis

All functions are deterministic given their inputs (and a seed where random).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------
# The 14 findings that received an AI prediction in the source experiment.
# '106_abnormal' also has an AI prediction but is a summary yes/no, not a
# finding type, so it is out of scope.
SCOPE_FINDINGS = [
    "10_consolidation", "11_bacterial_pneumonialobar_pneum", "12_atelectasis",
    "13_lesion", "24_pneumothorax", "28_pleural_effusion", "2_airspace_opacity",
    "3_edema", "34_cardiomediastinal_abnormality", "41_cardiomegaly",
    "58_fracture", "68_fracture", "78_support_device_hardware", "105_pleural_other",
]
TIERS = ["critical", "time-sensitive", "routine"]   # ordered most -> least urgent
TIER_RANK = {t: i for i, t in enumerate(TIERS)}
GROUND_TRUTH_COL = "gt_binary_simple_all"
RAW_COLUMNS = [
    "experiment_id", "patient_id", "pathology", "treatment", "with_ai", "with_ch",
    "visible", "probability", "alg_pred", "group_ground_truth", GROUND_TRUTH_COL,
]


# --------------------------------------------------------------------------
# 1. Data preparation
# --------------------------------------------------------------------------
def load_raw(path: str) -> pd.DataFrame:
    """Read the public read-level file (data_public.txt.gz) with needed columns."""
    return pd.read_csv(path, sep="\t", usecols=RAW_COLUMNS, low_memory=False)


def select_eligible_reads(raw: pd.DataFrame) -> pd.DataFrame:
    """Keep experimental participants' scored reads of in-scope findings.

    Removes: ground-truth panel reads (they define the reference),
    warm-up rounds (not part of the experimental design), out-of-scope findings.
    """
    keep = (
        (~raw["group_ground_truth"].astype(bool))
        & (raw["treatment"] != "warmup")
        & (raw["pathology"].isin(SCOPE_FINDINGS))
    )
    out = raw.loc[keep, [
        "experiment_id", "patient_id", "pathology", "treatment", "with_ai",
        "with_ch", "visible", "probability", GROUND_TRUTH_COL,
    ]].copy()
    out = out.rename(columns={GROUND_TRUTH_COL: "ground_truth"})
    out["ground_truth"] = out["ground_truth"].astype(int)
    return out.reset_index(drop=True)


def add_binary_call(reads: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame:
    """Convert the reported probability into a yes/no call.

    Hidden sub-questions (visible == False) carry probability 0 in the source
    data because the interface skipped them after a 'no' on the parent
    question; they therefore become a 'no' call.
    """
    out = reads.copy()
    out["call"] = (out["probability"] >= threshold).astype(int)
    out["correct"] = (out["call"] == out["ground_truth"]).astype(int)
    return out


# --------------------------------------------------------------------------
# 2. Urgency tiers and eligibility
# --------------------------------------------------------------------------
def mapping_from_csv(df: pd.DataFrame, tier_col: str) -> dict:
    """Build {finding_code: tier or None} from a mapping table."""
    m = {}
    for code, tier in zip(df["finding_code"], df[tier_col]):
        m[code] = tier if isinstance(tier, str) and tier in TIERS else None
    return m


def attach_tiers(reads: pd.DataFrame, mapping: dict, status: dict | None = None,
                 source: str = "") -> pd.DataFrame:
    """Attach the urgency tier to each read and make the eligibility decision.

    A read is eligible for the primary comparison only if its finding has a
    defensible tier (critical / time-sensitive / routine). Otherwise it is kept
    in the table with an exclusion reason (A3 Obligation 1: unresolved
    observations retain their reason and provenance and are not silently dropped).

    status : optional {finding_code: information status}, e.g. documented,
             contested, documented-conditional, no-reference, unknown.
    source : name of the mapping file the tier came from (provenance).
    """
    out = reads.copy()
    out["tier"] = out["pathology"].map(lambda p: mapping.get(p))
    out["eligible"] = out["tier"].notna()
    st = status or {}
    out["tier_status"] = out["pathology"].map(lambda p: st.get(p, "assigned" if mapping.get(p) else "unassigned"))
    out["tier_source"] = source
    out["exclusion_reason"] = np.where(
        out["eligible"], "", "no defensible urgency tier (" + out["tier_status"].astype(str) + ")")
    return out


def status_from_csv(df: pd.DataFrame, status_col: str = "status") -> dict:
    """{finding_code: information status} from a mapping table."""
    return dict(zip(df["finding_code"], df[status_col]))


def run_provenance(inputs: dict, parameters: dict, outputs: list, activity: str) -> dict:
    """Record one execution (PROV: activity, used entities, generated entities, agent, software).

    inputs  : {label: path} files read (SHA-256 recorded)
    outputs : list of paths written
    """
    import datetime, hashlib, platform, sys
    import matplotlib, sklearn

    def sha(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    return {
        "activity": activity,
        "ended_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "agent": "investigator (notebook execution)",
        "software": {"python": sys.version.split()[0], "platform": platform.platform(),
                     "pandas": pd.__version__, "numpy": np.__version__,
                     "scikit-learn": sklearn.__version__, "matplotlib": matplotlib.__version__},
        "used": {k: {"path": v, "sha256": sha(v)} for k, v in inputs.items()},
        "parameters": parameters,
        "generated": {p: sha(p) for p in outputs},
    }


def save_provenance(record: dict, path: str = "results/provenance_log.json") -> None:
    """Append a provenance record to a JSON list file."""
    import json, os
    log = []
    if os.path.exists(path):
        with open(path) as f:
            log = json.load(f)
    log = [r for r in log if r.get("activity") != record["activity"]] + [record]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(log, f, indent=2)


# --------------------------------------------------------------------------
# 3. Metrics
# --------------------------------------------------------------------------
def confusion_counts(df: pd.DataFrame) -> dict:
    """True/false positives/negatives from columns call & ground_truth."""
    gt, call = df["ground_truth"].to_numpy(), df["call"].to_numpy()
    return {
        "TP": int(((gt == 1) & (call == 1)).sum()),
        "FN": int(((gt == 1) & (call == 0)).sum()),
        "TN": int(((gt == 0) & (call == 0)).sum()),
        "FP": int(((gt == 0) & (call == 1)).sum()),
    }


def rates_from_counts(TP, FN, TN, FP) -> dict:
    pos, neg = TP + FN, TN + FP
    return {
        "sensitivity": TP / pos if pos else np.nan,
        "specificity": TN / neg if neg else np.nan,
        "accuracy": (TP + TN) / (pos + neg) if (pos + neg) else np.nan,
    }


def tier_metrics(df: pd.DataFrame, by: list | None = None) -> pd.DataFrame:
    """Per-tier counts and rates, computed on ELIGIBLE reads only.

    Returns one row per tier (and per extra grouping variable in `by`).
    """
    by = by or []
    elig = df[df["eligible"]]
    rows = []
    for keys, g in elig.groupby(["tier"] + by, sort=False):
        keys = keys if isinstance(keys, tuple) else (keys,)
        c = confusion_counts(g)
        row = dict(zip(["tier"] + by, keys))
        row.update({
            "n_reads": len(g),
            "n_findings": g["pathology"].nunique(),
            "n_positive_cases": int(g.loc[g["ground_truth"] == 1, ["patient_id", "pathology"]]
                                    .drop_duplicates().shape[0]),
            **c, **rates_from_counts(**c),
        })
        rows.append(row)
    out = pd.DataFrame(rows)
    if len(out):
        out["_r"] = out["tier"].map(TIER_RANK)
        out = out.sort_values(["_r"] + by).drop(columns="_r").reset_index(drop=True)
    return out


def exclusion_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Diagnostic response: what was excluded and why."""
    ex = df[~df["eligible"]]
    return (ex.groupby(["exclusion_reason", "pathology"]).size()
              .rename("n_reads").reset_index())


# --------------------------------------------------------------------------
# 4. Case-level aggregation (used by bootstrap and sensitivity analysis)
# --------------------------------------------------------------------------
def unit_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate eligible reads to (patient_id, pathology) units with counts.

    One unit = one X-ray x one finding, read by many radiologists.
    """
    elig = df[df["eligible"]].copy()
    gt, call = elig["ground_truth"], elig["call"]
    elig["TP"] = ((gt == 1) & (call == 1)).astype(int)
    elig["FN"] = ((gt == 1) & (call == 0)).astype(int)
    elig["TN"] = ((gt == 0) & (call == 0)).astype(int)
    elig["FP"] = ((gt == 0) & (call == 1)).astype(int)
    return (elig.groupby(["patient_id", "pathology", "tier"], as_index=False)
                [["TP", "FN", "TN", "FP"]].sum())


def _rates_by_tier(units: pd.DataFrame, weights=None) -> dict:
    """Sensitivity/specificity per tier from unit counts (optionally weighted)."""
    out = {}
    w = np.ones(len(units)) if weights is None else weights
    for t in TIERS:
        m = (units["tier"].to_numpy() == t)
        if not m.any():
            continue
        s = {k: float((units[k].to_numpy()[m] * w[m]).sum()) for k in ["TP", "FN", "TN", "FP"]}
        out[t] = rates_from_counts(**s)
    return out


def gap(rates: dict, metric: str, a: str = "time-sensitive", b: str = "routine") -> float:
    """Difference in a metric between two tiers (a - b), in percentage points."""
    if a not in rates or b not in rates:
        return np.nan
    return 100 * (rates[a][metric] - rates[b][metric])


def bootstrap_ci(units: pd.DataFrame, n_boot: int = 1000, seed: int = 642,
                 a: str = "time-sensitive", b: str = "routine") -> pd.DataFrame:
    """Case-clustered bootstrap: resample X-rays (patient_id) with replacement.

    Returns, for each tier metric and for the tier gaps, the point estimate and
    the 2.5th / 97.5th percentiles across bootstrap replicates.
    """
    rng = np.random.default_rng(seed)
    patients = units["patient_id"].unique()
    idx_of = {p: i for i, p in enumerate(patients)}
    unit_pat = units["patient_id"].map(idx_of).to_numpy()
    point = _rates_by_tier(units)
    records = {}
    for _ in range(n_boot):
        draw = rng.integers(0, len(patients), len(patients))
        w_pat = np.bincount(draw, minlength=len(patients)).astype(float)
        r = _rates_by_tier(units, weights=w_pat[unit_pat])
        for t, d in r.items():
            for k, v in d.items():
                records.setdefault((t, k), []).append(v)
        for k in ["sensitivity", "specificity", "accuracy"]:
            records.setdefault((f"gap {a} - {b}", k), []).append(gap(r, k, a, b) / 100)
    rows = []
    for (t, k), vals in records.items():
        vals = np.array(vals, dtype=float)
        est = point[t][k] if t in point else gap(point, k, a, b) / 100
        rows.append({"tier": t, "metric": k, "estimate": est,
                     "ci_low": np.nanpercentile(vals, 2.5),
                     "ci_high": np.nanpercentile(vals, 97.5),
                     "n_boot_defined": int(np.isfinite(vals).sum())})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# 5. Operational validation helpers
# --------------------------------------------------------------------------
def tier_agreement(investigator: pd.Series, reference: pd.Series) -> dict:
    """Agreement between two tier assignments on findings where both exist."""
    from sklearn.metrics import cohen_kappa_score
    both = pd.DataFrame({"inv": investigator, "ref": reference}).dropna()
    both = both[both["inv"].isin(TIERS) & both["ref"].isin(TIERS)]
    n = len(both)
    exact = int((both["inv"] == both["ref"]).sum())
    dist = (both["inv"].map(TIER_RANK) - both["ref"].map(TIER_RANK)).abs()
    kappa = cohen_kappa_score(both["inv"], both["ref"], labels=TIERS) if n else np.nan
    return {"n_compared": n, "n_exact_agree": exact,
            "exact_agreement": exact / n if n else np.nan,
            "cohen_kappa": kappa,
            "n_two_level_disagreements": int((dist == 2).sum())}


# --------------------------------------------------------------------------
# 6. Sensitivity analysis: random reassignment of tier labels
# --------------------------------------------------------------------------
def reassignment_run(units: pd.DataFrame, proportion: float, rng,
                     a: str = "time-sensitive", b: str = "routine") -> dict:
    """Move a random `proportion` of (X-ray, finding) units between tiers a and b.

    Units of the same X-ray and finding are moved together (one unit), so all
    radiologists' reads of that X-ray/finding stay consistent (A4 dependency).
    """
    tiers = units["tier"].to_numpy().copy()
    eligible_idx = np.flatnonzero(np.isin(tiers, [a, b]))
    k = int(np.floor(proportion * len(eligible_idx)))
    if k:
        chosen = rng.choice(eligible_idx, size=k, replace=False)
        tiers[chosen] = np.where(tiers[chosen] == a, b, a)
    u = units.assign(tier=tiers)
    r = _rates_by_tier(u)
    return {"sens_gap_pp": gap(r, "sensitivity", a, b),
            "spec_gap_pp": gap(r, "specificity", a, b),
            "n_moved": k}


def reassignment_sweep(units: pd.DataFrame, proportions, n_reps: int = 500,
                       seed: int = 642, a: str = "time-sensitive",
                       b: str = "routine") -> pd.DataFrame:
    """Run `n_reps` random reassignments at each proportion."""
    rng = np.random.default_rng(seed)
    rows = []
    for p in proportions:
        for rep in range(n_reps):
            rows.append({"proportion": p, "rep": rep,
                         **reassignment_run(units, p, rng, a, b)})
    return pd.DataFrame(rows)


def summarise_sweep(sweep: pd.DataFrame, nominal_sign: float,
                    col: str = "sens_gap_pp") -> pd.DataFrame:
    """Per proportion: median gap, 2.5-97.5% band, share of runs that keep /
    lose / reverse the nominal direction (predeclared material-change rule)."""
    def f(g):
        v = g[col].to_numpy(dtype=float)
        v = v[np.isfinite(v)]
        same = np.sign(v) == nominal_sign
        return pd.Series({
            "median_gap_pp": np.median(v),
            "p2.5_pp": np.percentile(v, 2.5),
            "p97.5_pp": np.percentile(v, 97.5),
            "share_same_direction": same.mean(),
            "share_reversed": (np.sign(v) == -nominal_sign).mean(),
        })
    return pd.DataFrame([{"proportion": p, **f(g)} for p, g in sweep.groupby("proportion")])
