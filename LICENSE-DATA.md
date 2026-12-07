# Data licences

| files | licence | why |
|---|---|---|
| `scripts/` | MIT (see LICENSE) | our code |
| `data/defs.jsonl`, `judge/items_all.jsonl`, `judge/batches/`, `judge/gemini/g_*.tsv` | CC BY-SA 4.0 | contain Japanese Wiktionary (CC BY-SA) and Urimalsaem (CC BY-SA 2.0 KR) definition text. Chinese (Xinhua) text is withheld |
| `data/survival_items_emilia.csv`, `data/counts/zh_emilia.json` | CC BY-NC 4.0 | counts derived from Emilia (CC BY-NC 4.0), research use |
| every other file in `data/`, `judge/`, `results/` | CC BY-SA 4.0 | forms and membership flags drawn from the inventories above, plus our counts and labels |
| `paper/` | CC BY 4.0 | preprint text and figures |

Counts in `data/counts/` and `data/survival_items*.csv` hold numbers and video ids only. No caption, subtitle or
transcript text is distributed. YODAS captions are CC BY 3.0; Leipzig news corpora are CC BY.

Korean idiom membership: the sajaseongeo flag comes from LiF-Lee/idioms (https://github.com/LiF-Lee/idioms, MIT licence,
Copyright (c) LiF-Lee). Only the membership flag and the hanja/Hangul forms are used. Its definitions are not used or released.

Chinese definitions: chinese-xinhua (https://github.com/pwxcoo/chinese-xinhua) is MIT-licensed as a repository, but its
README says the data were scraped from websites, and the definitions follow the Xinhua dictionary. The text is withheld
from the release. Ids, forms and a script to rebuild the text from the public repository are released.
