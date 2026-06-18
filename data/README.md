# MHB Data

This folder contains the open-source JSONL release of MHB.

## Files

- `mhb_dialogue.jsonl`: all 2,602 dialogue samples from the reviewed spreadsheet.
- `mhb_report.jsonl`: all 2,093 case-report samples from the reviewed spreadsheet.
- `taxonomy.json`: 14 hallucination trap subtypes grouped into 5 clusters.
- `dataset_stats.json`: sample, rubric, trap-type, and cluster counts.

## Schema

Common fields:

- `id`: stable sample id in this release.
- `task`: `dialogue` or `report`.
- `hallucination_types`: subtype labels such as `A1`, `C2`, or `D2`.
- `rubrics`: expert-reviewed rubric items used for evaluation.

Task-specific input:

- Dialogue rows use `input.messages` and `input.modified_content`.
- Report rows use `input.clinical_report` and `input.question`.
