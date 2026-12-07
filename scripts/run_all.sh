#!/usr/bin/env bash
# Rebuild every number and figure in paper/draft.md from local inputs (paths at the top of each script).
# Model judging (step 4 outputs in judge/haiku and judge/gemini) is not rerun here: the label files are inputs.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="python -I -X utf8"
$PY scripts/01_align.py            # inventories, alignment, definitions        -> data/aligned.csv, all_keys.csv, defs.jsonl
$PY scripts/02_count.py            # counts per video in all corpora (~5 min)  -> data/counts/*.json
$PY scripts/03_survival.py         # survival, held-out, matched size          -> data/survival_items.csv, results/survival.json
$PY scripts/05_survival_extra.py   # curves, cross-language, Cantonese, HKCanCor -> results/survival_extra.json
$PY scripts/04_judge_prep.py       # blinded judge batches (deterministic)     -> judge/items_all.jsonl, judge/batches/
$PY scripts/06_drift.py            # judge agreement, controls, final labels   -> results/drift.json, data/drift_items.csv
$PY scripts/08_concordance.py precision     # private caption samples for the audits -> private/ (never released)
$PY scripts/08_concordance.py falsefriends  #   the audit labels in private/*_labels.tsv are judge outputs, kept as inputs
$PY scripts/09_audits.py           # precision + false-friend context audits   -> results/audits.json (needs private/ labels)
$PY scripts/10_external.py         # TUBELEX-ZH and SUBTLEX-CH convergence (needs ext/) -> results/external.json
$PY scripts/11_anchors.py          # TCS (2018) expert notes vs judge labels     -> results/anchors.json
$PY scripts/07_figures.py          # figures                                   -> paper/fig/*.png
$PY scripts/12_make_release.py      # public folder, Xinhua text blanked, leak scan -> release/
