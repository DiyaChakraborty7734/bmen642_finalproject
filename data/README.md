# Data
## Raw input (not stored in this repository)
- File: `data_public.txt.gz` (36 MB, tab-separated, gzip)
- Source: A. Moehring et al., "A dataset for understanding radiologist-artificial intelligence
  collaboration," Scientific Data, vol. 12, Art. no. 739, 2025, doi: 10.1038/s41597-025-05054-0.
- Location: Open Science Framework project z7apq, https://osf.io/z7apq/ (Files, OSF Storage)
- Licence: CC-BY 4.0. Downloaded: 2026-12-11.
- To reproduce: download the file and place it at `data/raw/data_public.txt.gz`.
- One row = one radiologist x one chest X-ray (patient_id) x one finding (pathology);
  227 radiologists, 324 X-rays, 104 findings; 2,717,728 rows.

## Processed (created by notebooks/01_prepare_data.ipynb)
- `processed/reads_in_scope.csv.gz`: experimental participants' scored reads of the 14 in-scope
  findings, with yes/no call (threshold 0.5) and correctness; 293,440 rows.
