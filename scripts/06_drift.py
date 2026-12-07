"""Step 6. Drift labels: reliability, controls, distributions, and the spoken transfer-risk matrix.

Judges: Claude Haiku 5.5 (Anthropic) and Gemini 4 Hydrogen, tier xhigh (Google, via Antigravity) each label every item.
Gemini's first batches are a stratified random sample (150 zh-ja, 300 zh-ko, 150 ja-ko main items, their order-swapped
twins, all 90 mispaired controls), used for the agreement statistics. Labels from swapped items are mapped back
(NARROWER <-> BROADER).
Collapsed scales: 3-way S / O (NARROWER, BROADER) / D (SHIFTED, OPPOSITE, UNRELATED), after Bunkacho (1978);
binary SAME vs DRIFT.
Final label per main item: the two families' label when they agree on the 3-way scale; otherwise 'disputed'.
Items only one family has labelled are reported (n_haiku_only) and kept out of the risk matrix.
Output: results/drift.json, data/drift_items.csv
"""
import csv, glob, json, os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = os.path.join(ROOT, 'judge')
LAB = ['SAME', 'NARROWER', 'BROADER', 'SHIFTED', 'OPPOSITE', 'UNRELATED']
FLIP = {'NARROWER': 'BROADER', 'BROADER': 'NARROWER'}
THREE = {'SAME': 'S', 'NARROWER': 'O', 'BROADER': 'O', 'SHIFTED': 'D', 'OPPOSITE': 'D', 'UNRELATED': 'D'}
key = json.load(open(os.path.join(J, 'key.json'), encoding='utf-8'))


def read(pattern):
    out, bad = {}, 0
    for f in sorted(glob.glob(os.path.join(J, pattern))):
        for line in open(f, encoding='utf-8'):
            p = [x.strip() for x in line.strip().split('\t')]
            if len(p) < 2 or p[0] not in key:
                bad += line.strip() != ''
                continue
            lab = p[1].upper()
            if lab not in LAB:
                bad += 1; continue
            out[p[0]] = (lab, (p[2].lower() if len(p) > 2 else ''))
    return out, bad


H, hbad = read('haiku/out_*.tsv')
G, gbad = read('gemini/out_*.tsv')


def oriented(lbls, i):
    """label of item i in the main item's A->B orientation"""
    lab, pol = lbls[i]
    return (FLIP.get(lab, lab) if key[i]['type'] == 'swap' else lab), pol


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return round((po - pe) / (1 - pe), 3) if pe < 1 else None


def alpha_nominal(pairs):
    """Krippendorff's alpha, nominal, two coders, no missing data"""
    vals = Counter()
    for a, b in pairs:
        vals[a] += 1; vals[b] += 1
    n = 2 * len(pairs)
    if n < 2:
        return None
    do = sum(a != b for a, b in pairs) * 2 / n
    de = sum(vals[c] * vals[d] for c in vals for d in vals if c != d) / (n * (n - 1))
    return round(1 - do / de, 3) if de else None


def prf(pairs, classes):
    """per-class precision/recall/F1 of judge x against reference y; pairs = (x, y)"""
    res = {}
    for c in classes:
        tp = sum(1 for x, y in pairs if x == c and y == c)
        fp = sum(1 for x, y in pairs if x == c and y != c)
        fn = sum(1 for x, y in pairs if x != c and y == c)
        p = tp / (tp + fp) if tp + fp else 0; r = tp / (tp + fn) if tp + fn else 0
        res[c] = {'precision': round(p, 3), 'recall': round(r, 3), 'f1': round(2 * p * r / (p + r), 3) if p + r else 0, 'support': tp + fn}
    res['macro_f1'] = round(sum(v['f1'] for v in res.values()) / len(classes), 3)
    return res


out = {'parse_errors': {'haiku': hbad, 'gemini': gbad}, 'n_labels': {'haiku': len(H), 'gemini': len(G)}}
# Pointer-only definitions ("'X'의 원말.", "Xの別形。", "同X。", or just another idiom) carry no meaning of their own.
# Items with one on either side are excluded by this fixed rule (reported as excluded_pointer).
import re
PTR = re.compile(r"^(?:[‘'「“\"]?[㐀-鿿가-힣ぁ-んァ-ン]{2,12}[’'」”\"]?"
                 r"(?:\s?(?:의|과|와)?\s?(?:원말|준말|본말|같은 말|잘못|비표준어|변한말|어근)|の別形|に同じ|の略|の略語)"
                 r")[.。]?$")
defs = {}
for l in open(os.path.join(ROOT, 'data', 'defs.jsonl'), encoding='utf-8'):
    r = json.loads(l); defs[(r['key'], r['lang'])] = r['def']
def pointer(k, l):
    return bool(PTR.match((defs.get((k, l)) or '').strip()))
main_all = [i for i, v in key.items() if v['type'] == 'main']
excluded_pointer = [i for i in main_all if pointer(key[i]['key'], key[i]['a']) or pointer(key[i]['key'], key[i]['b'])]
main = [i for i in main_all if i not in set(excluded_pointer)]
out['excluded_pointer'] = len(excluded_pointer)
pairs_of = defaultdict(list)
for i in main:
    pairs_of[key[i]['a'] + '-' + key[i]['b']].append(i)

# distributions (Haiku, all main items)
dist = {}
for p, ids in pairs_of.items():
    hl = [oriented(H, i) for i in ids if i in H]
    c6 = Counter(l for l, _ in hl); c3 = Counter(THREE[l] for l, _ in hl)
    dist[p] = {'n': len(hl), 'six': dict(c6), 'three': dict(c3),
               'drift_share': round(1 - c6['SAME'] / max(1, len(hl)), 3),
               'polarity_differs': sum(1 for _, pol in hl if pol == 'differs')}
out['haiku_distribution'] = dist

# controls: mispairs and order swaps
for name, L in (('haiku', H), ('gemini', G)):
    mis = [L[i][0] for i, v in key.items() if v['type'] == 'mispair' and i in L]
    out[f'{name}_mispair'] = {'n': len(mis), 'flagged_D': sum(THREE[x] == 'D' for x in mis), 'labels': dict(Counter(mis))}
    loc = {}
    for f in glob.glob(os.path.join(J, 'batches' if name == 'haiku' else 'gemini', '*.tsv')):
        for line in open(f, encoding='utf-8'):
            loc[line.split('\t')[0]] = os.path.basename(f)
    # Haiku batches 12-16 were judged by a run that, by its own report, checked repeated idioms against each other
    # and so could see swap twins; the clean swap check uses batches 00-11 only
    clean = lambda i: name != 'haiku' or loc.get(i, 'batch_99')[6:8] < '12'
    for sub in ('all', 'different_batch', 'clean_batches'):
        sw = [(oriented(L, i)[0], L[key[i]['pair_of']][0]) for i, v in key.items() if v['type'] == 'swap' and i in L
              and v['pair_of'] in L and (sub == 'all' or (sub == 'different_batch' and loc.get(i) != loc.get(v['pair_of'])) or (sub == 'clean_batches' and clean(i) and clean(v['pair_of'])))]
        out[f'{name}_swap_{sub}'] = {'n': len(sw), 'exact': round(sum(a == b for a, b in sw) / max(1, len(sw)), 3),
                                     'three_way': round(sum(THREE[a] == THREE[b] for a, b in sw) / max(1, len(sw)), 3),
                                     'kappa_six': kappa(sw), 'kappa_three': kappa([(THREE[a], THREE[b]) for a, b in sw])}

# cross-family agreement on the random sample (main items both judged; stage-2 items excluded)
sample = set(json.load(open(os.path.join(J, 'gemini', 'sample_ids.json'))))
agree = {}
for p, ids in list(pairs_of.items()) + [('all', main)] + [(q + ' (all items)', v) for q, v in list(pairs_of.items()) + [('all', main)]]:
    both = [(oriented(H, i)[0], oriented(G, i)[0]) for i in ids if (i in sample or 'all items' in p) and i in H and i in G]
    if not both:
        continue
    b3 = [(THREE[a], THREE[b]) for a, b in both]; b2 = [(a == 'SAME', b == 'SAME') for a, b in both]
    agree[p] = {'n': len(both), 'raw_six': round(sum(a == b for a, b in both) / len(both), 3),
                'kappa_six': kappa(both), 'kappa_three': kappa(b3), 'kappa_binary': kappa(b2),
                'alpha_three': alpha_nominal(b3), 'alpha_binary': alpha_nominal(b2),
                'haiku_drift_share': round(sum(not a for a, _ in b2) / len(b2), 3),
                'gemini_drift_share': round(sum(not b for _, b in b2) / len(b2), 3)}
    if p == 'all':
        agree[p]['confusion_three_haiku_rows'] = {f'{x}>{y}': n for (x, y), n in sorted(Counter(b3).items())}
        agree[p]['prf_haiku_vs_gemini_three'] = prf(b3, ['S', 'O', 'D'])
out['cross_family'] = agree

# polarity agreement
pol = [(oriented(H, i)[1], oriented(G, i)[1]) for i in main if i in sample and i in H and i in G]
out['polarity_agreement'] = {'n': len(pol), 'raw': round(sum(a == b for a, b in pol) / max(1, len(pol)), 3), 'kappa': kappa(pol)}

# final labels
rows = []
fin = Counter()
for i in main:
    if i not in H:
        continue
    h, hp = oriented(H, i)
    g, gp = oriented(G, i) if i in G else (None, None)
    if g is None:
        final, basis = THREE[h], 'haiku_only'
    elif THREE[h] == THREE[g]:
        final, basis = THREE[h], 'both_agree'
    else:
        final, basis = 'disputed', 'both_disagree'
    fin[(key[i]['a'] + '-' + key[i]['b'], final, basis)] += 1
    rows.append({'item': i, 'key': key[i]['key'], 'pair': key[i]['a'] + '-' + key[i]['b'], 'haiku': h, 'haiku_polarity': hp,
                 'gemini': g or '', 'gemini_polarity': gp or '', 'final3': final, 'basis': basis, 'in_random_sample': int(i in sample)})
out['final'] = {f'{p}|{f}|{b}': n for (p, f, b), n in sorted(fin.items())}
# drift bounds per pair over items both families judged: lower = both say not SAME (O or D) / both say D;
# upper = either family says so
bounds = {}
for p in list(pairs_of) + ['all']:
    rr = [r for r in rows if r['gemini'] and (p == 'all' or r['pair'] == p)]
    if not rr:
        continue
    n = len(rr)
    nd = lambda r, w: THREE[r[w]] != 'S'
    dd = lambda r, w: THREE[r[w]] == 'D'
    bounds[p] = {'n': n,
                 'not_same_lower': round(sum(nd(r, 'haiku') and nd(r, 'gemini') for r in rr) / n, 3),
                 'not_same_upper': round(sum(nd(r, 'haiku') or nd(r, 'gemini') for r in rr) / n, 3),
                 'D_lower': round(sum(dd(r, 'haiku') and dd(r, 'gemini') for r in rr) / n, 3),
                 'D_upper': round(sum(dd(r, 'haiku') or dd(r, 'gemini') for r in rr) / n, 3),
                 'consensus_S': sum(r['final3'] == 'S' for r in rr), 'consensus_O': sum(r['final3'] == 'O' for r in rr),
                 'consensus_D': sum(r['final3'] == 'D' for r in rr), 'disputed': sum(r['final3'] == 'disputed' for r in rr)}
out['drift_bounds'] = bounds
with open(os.path.join(ROOT, 'data', 'drift_items.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# transfer-risk matrix: drift (final D or O) x spoken survival in both languages (full corpora, alive = 3+ videos)
surv = {(r['key'], r['lang']): r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'survival_items.csv'), encoding='utf-8'))}
SP = {'zh': 'zh_emilia', 'ja': 'ja_yt', 'ko': 'ko_yt'}
risk = {}
for p in pairs_of:
    a, b = p.split('-')
    t = Counter()
    for r in rows:
        if r['pair'] != p or r['basis'] != 'both_agree':
            continue
        al = (surv[(r['key'], a)][f'{SP[a]}_alive'] == '1', surv[(r['key'], b)][f'{SP[b]}_alive'] == '1')
        sp = 'both' if all(al) else 'one' if any(al) else 'neither'
        t[(r['final3'], sp)] += 1
    risk[p] = {f'{x}|{y}': n for (x, y), n in sorted(t.items())}
out['risk_matrix'] = risk
out['n_haiku_only'] = sum(r['basis'] == 'haiku_only' for r in rows)
# drift vs spoken use: Fisher tests for two groupings, on consensus labels and, as a sensitivity check, on every
# item with each family's own label (disputed items included)
from scipy.stats import fisher_exact
def spoken(r):
    a, b = r['pair'].split('-')
    al = (surv[(r['key'], a)][f'{SP[a]}_alive'] == '1', surv[(r['key'], b)][f'{SP[b]}_alive'] == '1')
    return 'both' if all(al) else 'one' if any(al) else 'neither'
def fisher(rr, drift):
    res = {}
    for name, grp in (('both_vs_notboth', lambda x: x == 'both'), ('any_vs_neither', lambda x: x != 'neither')):
        t = [[0, 0], [0, 0]]
        for r in rr:
            t[0 if grp(spoken(r)) else 1][0 if drift(r) else 1] += 1
        o, p_ = fisher_exact(t)
        res[name] = {'table_drift_nodrift': t, 'drift_share_group': round(t[0][0] / max(1, sum(t[0])), 4),
                     'drift_share_rest': round(t[1][0] / max(1, sum(t[1])), 4), 'odds_ratio': round(float(o), 3), 'p': round(float(p_), 4)}
    return res
cons = [r for r in rows if r['basis'] == 'both_agree']
out['drift_vs_spoken'] = {'consensus': fisher(cons, lambda r: r['final3'] != 'S'),
                          'all_items_haiku': fisher(rows, lambda r: THREE[r['haiku']] != 'S'),
                          'all_items_gemini': fisher(rows, lambda r: THREE[r['gemini']] != 'S')}
both = [r for r in rows if spoken(r) == 'both']
cd = [r for r in both if r['basis'] == 'both_agree' and r['final3'] != 'S']
ub = [r for r in both if THREE[r['haiku']] != 'S' or THREE[r['gemini']] != 'S']
out['alive_in_both'] = {'cells': len(both), 'disputed_cells': sum(r['final3'] == 'disputed' for r in both),
                        'consensus_drift_cells': len(cd), 'consensus_drift_idioms': len({r['key'] for r in cd}),
                        'consensus_O_cells': sum(r['final3'] == 'O' for r in cd), 'consensus_D_cells': sum(r['final3'] == 'D' for r in cd),
                        'consensus_D_idioms': sorted({r['key'] for r in cd if r['final3'] == 'D'}),
                        'upper_bound_cells': len(ub), 'upper_bound_idioms': len({r['key'] for r in ub}),
                        'consensus_drift_list': sorted(f"{r['pair']}|{r['key']}|{r['final3']}" for r in cd),
                        'disputed_share_alive_both': round(sum(r['final3'] == 'disputed' for r in both) / max(1, len(both)), 4)}
dis = [r for r in rows if r['final3'] == 'disputed']
t = [[sum(spoken(r) == 'both' for r in dis), sum(spoken(r) != 'both' for r in dis)],
     [sum(spoken(r) == 'both' for r in cons), sum(spoken(r) != 'both' for r in cons)]]
o, p_ = fisher_exact(t)
out['disputed_vs_consensus_alive_both'] = {'table': t, 'odds_ratio': round(float(o), 3), 'p': round(float(p_), 4)}
json.dump(out, open(os.path.join(ROOT, 'results', 'drift.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
