# Operational validation (V1) - predeclared adequacy criteria
Declared 2026-12-11 (before Pass 1 vs Pass 2 agreement was computed).

Response validated: urgency tier assigned to each in-scope finding type by definition-based inference (Pass 1).
Reference evidence: published/institutional tier assignments (Pass 2, `urgency_pass2_reference.csv`), primary source Visser et al. 2020 (ACR categories); institutional critical-result policies used for triangulation.

Adequate if ALL hold on the findings that have a reference tier:
1. Exact tier agreement >= 80% (benchmark: Visser et al. inter-radiologist accuracy 0.812), and Cohen's kappa >= 0.61.
2. No two-level disagreement (critical <-> routine).
3. Agreement reported overall and per reference tier.
Findings with no reference tier: agreement cannot be assessed -> their tier remains "inferred, unvalidated".
Findings whose references conflict ("contested"): the primary-source tier is used; the conflict is carried into the sensitivity analysis.
