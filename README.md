# Clinical Urgency and Interpretation Accuracy: Computational Realization
BMEN 642 Final Project - computational materials accompanying the final report.

## What this repository does
Builds and examines a computational realization that compares radiologists' interpretation
accuracy (sensitivity and specificity) across clinical-urgency tiers of chest X-ray findings,
using secondary read-level data from a published reader experiment. It executes:

| Report section | Notebook | Main outputs |
|---|---|---|
| 3. Computational realization | `01_prepare_data.ipynb` | `data/processed/reads_in_scope.csv.gz`, `results/tables/positive_cases_per_finding.csv` |
| 4. Verification | `02_verification.ipynb` (+ `tests/test_pipeline.py`) | `results/tables/verification_oracle.csv` |
| 5. Operational validation | `03_operational_validation.ipynb` | `results/tables/validation_*.csv`, `results/figures/fig_validation_confusion.png` |
| 3 / 6. Primary response + sensitivity analysis | `04_primary_and_sensitivity.ipynb` | `results/tables/primary_*.csv`, `threshold_check.csv`, `sensitivity_*.csv`, `results/figures/fig_primary_by_tier.png`, `fig_sensitivity_sweep.png` |
| 5 (consequential iteration). Extended reference check | `05_extended_reference_check.ipynb` | `results/tables/ext_*.csv`, `results/figures/fig_ext_validation_confusion.png`, `fig_ext_sensitivity_sweep.png` |

## Execution order
1. Download `data_public.txt.gz` from the OSF project (see Data) into `data/raw/`.
2. Run notebooks `01` -> `02` -> `03` -> `04` -> `05` top to bottom ("Run all").
   Notebook 01 creates `data/processed/reads_in_scope.csv.gz`, which 02-05 use.
   Notebook 05 also reads `results/tables/primary_by_tier.csv` from notebook 04.
3. Tests alone: `pytest -v tests/`

Runs in Google Colab (place this folder in Google Drive as `MyDrive/bmen642-final-project`)
or locally (Python 3.10+, `pip install -r requirements.txt`). Total run time: a few minutes.

## Data and provenance
- **Source:** A. Moehring et al., "A dataset for understanding radiologist-artificial intelligence
  collaboration," *Scientific Data*, vol. 12, 739, 2025. OSF project `z7apq` (https://osf.io/z7apq/),
  file `data_public.txt.gz`, CC-BY 4.0. Downloaded 2026-12-11. The raw file (36 MB) is not
  redistributed here; the processed subset is.
- **Unit:** one row = one radiologist x one X-ray (`patient_id`) x one finding (`pathology`).
- **Ground truth:** `gt_binary_simple_all` (expert ground-truth panel, independent of study participants).
- **Processing (`src/urgency_pipeline.py`):**
  1. keep experimental participants (not the ground-truth panel), non-warm-up rounds,
     and the 14 findings that had an AI prediction (`SCOPE_FINDINGS`);
  2. call = probability >= 0.5 (hidden sub-questions carry probability 0 -> "no");
  3. attach urgency tier from a mapping file; findings without a defensible tier are kept,
     flagged `eligible = False` with an exclusion reason;
  4. per-tier TP/FN/TN/FP -> sensitivity, specificity, accuracy;
  5. 95% intervals by case-clustered bootstrap (resampling X-rays), 1000 replicates, seed 642.

## Provenance
- Each notebook appends a record to `results/provenance_log.json`: activity, time, agent, software
  versions, input files with SHA-256 fingerprints, parameters, and generated files with fingerprints.
- Every read keeps its source identifiers (`experiment_id`, `patient_id`, `pathology`), its tier,
  `tier_status` (documented / contested / conditional / by analogy / no-reference), `tier_source`
  (mapping file), and an `exclusion_reason` when not eligible.
- `mappings/freeze_record.txt` fingerprints the urgency mappings and when they were fixed.

## Urgency mappings (`mappings/`)
- `urgency_pass1_investigator.csv` - investigator's definition-based tiers (Pass 1), assigned using
  only the ACR actionable-finding category definitions; frozen 2026-12-11 21:29 UTC before any
  reference list was consulted (SHA-256 in `freeze_record.txt`).
- `urgency_pass2_reference.csv` - reference tiers from published/institutional sources with
  citations and status (documented, contested, conditional, by analogy, no reference).
- `adequacy_criteria_PREDECLARED.md` - validation criteria declared before comparison.
- `reference_search_log.md` - every source searched, with dates and whether it was used.
- `urgency_pass2_extended_reference.csv` - extended reference tiers from the AI-triage literature
  (Annarumma 2019, Nam 2021, Schalekamp 2024, Sridharan 2026), added after the first validation.
- `extended_reference_rule.md` - crosswalk and combining rule for the extended tiers.
The primary response uses the **reference** tiers; Pass 1 is the response under validation.

## Key parameters
| Parameter | Value | Where |
|---|---|---|
| call threshold | 0.5 (checked at 0.3, 0.7) | notebook 04 |
| bootstrap | 1000 replicates, clustered by X-ray, seed 642 | `bootstrap_ci` |
| sensitivity factor | share of (X-ray, finding) units moved between time-sensitive and routine | `reassignment_sweep` |
| factor range | 0-50 %, step 5 %, 500 repetitions, seed 642 | notebook 04 |
| material-change rule | supported: 95% band excludes 0; conditional: band includes 0 with <5% reversals; unstable: direction reverses in >=5% of runs | notebook 04 |
| secondary strata | AI prediction shown (`with_ai`); clinical history shown (`with_ch`) | notebook 04 (`primary_by_tier_and_ai.csv`, `primary_by_tier_and_ch.csv`) |


## Environment
Python 3.13.5, pandas 3.0, numpy 2.5, scikit-learn 1.10, matplotlib 3.11 (development run);
Google Colab default runtime for the reported run.

## Not included
- Raw OSF file (download as above) and X-ray images (Stanford AIMI, registration required; not used).
