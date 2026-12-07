# Shared on paper, apart in speech: Spoken survival and semantic drift of four-character idioms in Mandarin, Cantonese, Japanese and Korean

Code and derived data for the preprint *Shared on paper, apart in speech: Spoken survival and semantic drift of four-character idioms in Mandarin, Cantonese, Japanese and Korean* (Peter Pang). Everything in the paper reruns
from `scripts/run_all.sh` given the local inputs named at the top of each script.

**Links**
- Preprint (PsyArXiv): DOI to be added
- Archived release (Zenodo): https://doi.org/10.5281/zenodo.24923220
- Hugging Face dataset: https://huggingface.co/datasets/chessy795/cjk-shared-idioms
- Author: Peter Pang, Independent Researcher, Hong Kong, ORCID [0009-0006-5503-0604](https://orcid.org/0009-0006-5503-0604)

## Files

| path | what | released |
|---|---|---|
| `data/aligned.csv` | 3,456 shared keys: canonical key, per-language form, source, flags | yes |
| `data/all_keys.csv` | all 43,665 inventory idioms (zh, ja, ko) with their key | yes |
| `data/survival_items.csv` | per idiom and corpus: count, videos, Zipf, DP, alive flag, Korean homophone flag | yes |
| `data/drift_items.csv` | per shared pair: Haiku label, Gemini label, three-way consensus | yes |
| `data/counts/*.json` | per-video hit counts (ids and numbers only) | yes |
| `data/defs.jsonl` | dictionary definitions used by the judges | ja (Wiktionary) and ko (Urimalsaem) text: CC BY-SA 4.0 / CC BY-SA 2.0 KR. zh (Xinhua) text: withheld until its licence is confirmed |
| `data/fold_log.csv` | every character difference left after key folding | yes |
| `judge/` | rubric, blinded batches, item key, raw labels from both judge families | yes, except Xinhua text (see above) |
| `results/*.json` | every number in the paper | yes |
| `ext/` | local copies of TUBELEX, SUBTLEX-CH, TCS dictionary, Lee et al. 2025, ChengyuBench (read by steps 10 and 11) | **no**, get them from their sources |
| `private/` | caption lines used for the precision and false-friend audits | **never** (subtitle text) |

## Definitions

- *alive*: heard in 3+ distinct videos (Emilia: speakers) after removing idiom-explainer videos.
- *shared*: the key is in 2+ inventories and marked as an idiom in at least one.
- Drift labels: SAME, NARROWER, BROADER, SHIFTED, OPPOSITE, UNRELATED; three-way S/O/D.

## Public release

`scripts/12_make_release.py` writes `release/`, the folder to deposit. It blanks Xinhua definitions, splits the
Emilia-derived columns into `data/survival_items_emilia.csv` (CC BY-NC 4.0), leaves out `private/` and `ext/`, and ends
with a leak scan. Per-file licences are in `LICENSE-DATA.md`.

## Licences

Code: MIT (`LICENSE`). Derived data: CC BY-SA 4.0 (inherits Wiktionary and Urimalsaem). Counts derive from YODAS (CC BY 3.0),
Emilia (CC BY-NC 4.0; counts only, for research), Leipzig Corpora Collection (CC BY) and Hong Kong subtitles read
locally for counting. No corpus text is distributed.
