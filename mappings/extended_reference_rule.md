# Extended reference check (V1b) - crosswalk and combining rule
Written 2026-12-12, after the first validation (notebook 03).
Sources 9 and 10 were checked first; sources 11 and 13 were added once their finding-to-level lists were confirmed.
The rule was final before notebook 05 was run for the reported results.

Why: the first reference search (Pass 2) covered critical-result communication policies only. The investigator's own
review of the AI-triage literature found studies that assign chest X-ray findings to urgency levels (search log, sources 9-15).
The first validation result (notebook 03) is kept unchanged; this check is reported separately.

Sources used for tiers (search log sources 9, 10, 11, 13; why 12, 14, 15 were not used is in the log):
- Annarumma et al. 2019, Table 1 (critical / urgent / nonurgent / normal).
- Nam et al. 2021, Methods "Urgency categorisation of chest radiographs" (critical / urgent / nonurgent).
- Schalekamp et al. 2024, Table 1 (critical / urgent / clinically relevant / non-clinically relevant / normal).
- Sridharan et al. 2026, Methods "AI-Triage Classification" (critical / urgent / nonurgent / normal).

Crosswalk (label to label, same order of urgency):
critical -> critical; urgent -> time-sensitive; nonurgent, clinically relevant, non-clinically relevant -> routine.
Caveat: the time windows differ (Annarumma urgent = report within 48 h; Nam critical = management within 12-24 h).

Combining sources per finding (Pass 2 primary tier + sources 9, 10, 11, 13, counting only sources that name the finding):
1. Extended tier = the tier most sources give.
2. Tie -> contested, Pass 2 tier kept.
3. No source -> no-reference (finding stays excluded).

Adequacy criteria: the same predeclared criteria as notebook 03 (exact agreement >= 80%, kappa >= 0.61, no two-level disagreement).
Re-execution: primary response (sensitivity, specificity by tier, case-clustered bootstrap 1000 reps, seed 642) and the
same tier-reassignment sweep, run under the extended tiers. The Pass 2 result stays the primary result.
