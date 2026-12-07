"""Step 9. Summarise the two private concordance audits from their judge labels (labels are public, lines are not).
  private/precision_labels.tsv     cid<TAB>IDIOM|MENTION|OTHER
  private/falsefriends_labels.tsv  cid<TAB>MATCHES_OWN_SENSE|MATCHES_OTHER_SENSE|UNCLEAR
Output: results/audits.json (+ results/precision_labels.tsv, results/falsefriends_labels.tsv: cid, key, corpus, label)
"""
import csv, json, os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'private')
out = {}


def load(conc, labels):
    if not (os.path.exists(os.path.join(P, conc)) and os.path.exists(os.path.join(P, labels))):
        return None, None
    meta = {}
    for l in open(os.path.join(P, conc), encoding='utf-8'):
        r = json.loads(l); meta[r['cid']] = r
    lab = {}
    for l in open(os.path.join(P, labels), encoding='utf-8'):
        p = l.strip().split('\t')
        if len(p) >= 2 and p[0] in meta:
            lab[p[0]] = p[1].upper()
    return meta, lab


meta, lab = load('conc_precision.jsonl', 'precision_labels.tsv')
if lab:
    by = defaultdict(Counter)
    for c, l in lab.items():
        by[meta[c]['corpus']][l] += 1
    out['precision'] = {c: {**dict(v), 'n': sum(v.values()), 'precision_idiom_or_mention': round((v['IDIOM'] + v['MENTION']) / sum(v.values()), 3),
                            'precision_idiom_in_use': round(v['IDIOM'] / sum(v.values()), 3)} for c, v in sorted(by.items())}
    with open(os.path.join(ROOT, 'results', 'precision_labels.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t'); w.writerow(['cid', 'key', 'corpus', 'label'])
        for c in sorted(lab):
            w.writerow([c, meta[c]['key'], meta[c]['corpus'], lab[c]])

meta, lab = load('conc_falsefriends.jsonl', 'falsefriends_labels.tsv')
if lab:
    per = defaultdict(Counter)
    for c, l in lab.items():
        per[(meta[c]['key'], meta[c]['corpus'])][l] += 1
    keys = defaultdict(dict)
    for (k, c), v in per.items():
        keys[k][c] = v.most_common(1)[0][0]
    tot = Counter(lab.values())
    confirmed = [k for k, v in keys.items() if all(x == 'MATCHES_OWN_SENSE' for x in v.values()) and len(v) >= 2]
    # consensus subset: idioms with a consensus O/D cell (key and pair) that is alive in both languages of that pair
    dr = json.load(open(os.path.join(ROOT, 'results', 'drift.json'), encoding='utf-8'))
    cons = {x.split('|')[1] for x in dr['alive_in_both']['consensus_drift_list']}
    sub = {k: v for k, v in keys.items() if k in cons}
    out['falsefriends_consensus_subset'] = {'idioms': len(sub), 'confirmed_both_languages': sum(1 for k in sub if k in confirmed),
                                           'confirmed_keys': sorted(k for k in sub if k in confirmed), 'audited_keys': sorted(sub),
                                           'any_other_sense_line': sum(1 for k in sub if any(x == 'MATCHES_OTHER_SENSE' for x in sub[k].values()))}
    out['falsefriends_per_idiom'] = {k: {c: dict(per[(k, c)]) for c in v} for k, v in sorted(keys.items())}
    out['falsefriends'] = {'lines': len(lab), 'line_labels': dict(tot), 'idioms': len(keys),
                           'idioms_confirmed_both_languages': len(confirmed),
                           'idioms_any_other_sense': sum(1 for v in keys.values() if 'MATCHES_OTHER_SENSE' in v.values()), 'confirmed_keys': sorted(confirmed)}
    with open(os.path.join(ROOT, 'results', 'falsefriends_labels.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t'); w.writerow(['cid', 'key', 'corpus', 'label'])
        for c in sorted(lab):
            w.writerow([c, meta[c]['key'], meta[c]['corpus'], lab[c]])
json.dump(out, open(os.path.join(ROOT, 'results', 'audits.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
