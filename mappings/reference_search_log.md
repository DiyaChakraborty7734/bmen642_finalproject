# Reference-evidence search log (Pass 2) - for Report Section 5
Search performed 2026-12-11, re-checked 2026-12-12. Goal: find published or institutional urgency
classifications for the 14 in-scope chest X-ray finding types.

| # | Source | Type | Accessible? | Chest findings it classifies |
|---|---|---|---|---|
| 1 | Visser, de Vries & Kors 2020, Eur J Radiol 129:109109 (ACR categories 1-4) - carried forward from Assignment 4 [1] | peer-reviewed | yes (repub.eur.nl) | pneumothorax (Cat 2), pulmonary edema (Cat 2), probable malignancy (Cat 3) |
| 2 | Larson et al. 2014, JACR, ACR Actionable Reporting Work Group (category definitions + appendix examples) | peer-reviewed | definitions via secondary sources only; full text/appendix not retrievable | - (definitions used for Pass 1) |
| 3 | Yale Radiology Critical Result Guidelines | institutional | yes | tension pneumothorax (critical, 1 h); new fractures (urgent, 6 h); pneumonia in outpatient (1-3 days); probable lung cancer (7 days); nodules (follow-up) |
| 4 | UAB Radiology, Policy for Communication of Critical Findings (2022) | institutional | yes | unexpected significant pneumothorax (60 min); malpositioned line/tube; new unexpected mass |
| 5 | UAMS Communication of Critical Imaging Results (2023) | institutional | yes | pneumothorax if unsuspected/tension; misplaced tubes; unsuspected fracture |
| 6 | Oman MOH Critical Results in Radiology policy (2022) | institutional | yes | pneumothorax, hemothorax, rib fracture (life-threatening); misplaced tube |
| 7 | AJR 2014 ANCR red/orange/yellow adherence study (PMC4426858) | peer-reviewed | yes | none (counts only, no finding lists) |
| 8 | AI chest X-ray "critical findings" table (PMC8689166, Table 3) | peer-reviewed | yes | lists effusion, cardiomegaly, collapse etc. as findings but assigns NO urgency tier/timeframe -> not usable |

## Additional sources searched (investigator)
| # | Source | Where the urgency classification is | Notes |
|---|---|---|---|
| 9 | Annarumma et al. (2019) - Automated Triaging of Adult Chest Radiographs with Deep Artificial Neural Networks | Table 1 | used for extended tiers (critical / urgent / nonurgent) |
| 10 | Nam et al. (2021) - Development and validation of a deep learning algorithm detecting 10 common abnormalities on chest radiographs | Urgency categorisation of chest radiographs | also cited in Assignment 4 [2]; used for extended tiers (critical / urgent / nonurgent) |
| 11 | Schalekamp et al. (2024) - Performance of AI to exclude normal chest radiographs to reduce radiologists' workload | Table 1 | used for extended tiers (critical / urgent / clinically relevant / non-clinically relevant) |
| 12 | Sridharan et al. (2024) - Real-World evaluation of an AI triaging system for chest X-rays: A prospective clinical study | Methods | not used: full-text classifications not verified |
| 13 | Sridharan et al. (2026) - Impact of AI-Triaged Worklists and AI-Assisted Report Generation on Radiology Turnaround Times: Prospective Real-World Study | Methods and prioritization criteria | used for extended tiers (critical / urgent / nonurgent) |
| 14 | Kamp and Ellis - AI Chest X-ray Triage in A&E: Identifying Missed Critical Findings | Classification criteria | not used: conference poster, no finding-to-level list obtained |
| 15 | External Validation of an Artificial Intelligence Triaging System for Chest X-Rays: A Retrospective Independent Clinical Study (2025) | Methods and triage classifications | not used: normal vs abnormal only, no urgency levels |

Findings with no usable reference tier after the first search (sources 1-8): consolidation, atelectasis, pleural effusion,
airspace opacity, cardiomediastinal abnormality, cardiomegaly, support device/hardware (presence only),
pleural-other.
Observation: critical-result lists focus on acute, time-critical findings; common or chronic findings
are generally absent. Absence from a critical list was NOT treated as evidence of "routine" (that would
be an inference, not reference evidence).
Limitation: search was bounded (time); the ACR appendix could not be accessed.

## Extended check (2026-12-12)
Sources 1-8 were all critical-result communication policies, which list only acute findings. Sources 9-15 come
from the AI-triage literature, which ranks every finding a triage system detects. Sources 9, 10, 11 and 13 give a
finding-to-level list and were used for the extended reference tiers (`urgency_pass2_extended_reference.csv`,
rule in `extended_reference_rule.md`). The first comparison (notebook 03) is kept unchanged.
Findings still without a reference tier: airspace opacity, cardiomediastinal abnormality.
## Documentation amendment (2026-12-18)

The following clarifications are recorded to accurately reflect the reference search process and final evidence coverage:

- Sources 1–8 primarily focused on critical-result communication practices and included institutional policies and peer-reviewed literature. Not all sources were critical-result communication policies.
- The original Larson et al. publication was subsequently retrieved and reviewed by the investigator. During the initial classification process, the urgency category definitions were obtained through secondary literature. Subsequent access did not result in changes to the frozen Pass 1 classifications.
- Following the correction to the classifications extracted from Annarumma et al. and execution of the extended reference check on December 15, 2026, airspace opacity was assigned a reference urgency classification. Cardiomediastinal abnormality remained the only finding without a reference classification.

The original search records are retained to preserve the chronology of the investigation. This documentation amendment does not modify the executed computational procedures, classifications or results.
