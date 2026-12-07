"""Step 5. Corpus-size controls and convergent checks for spoken survival.

 (a) coverage curves: share of each inventory heard (1+) and alive (3+ videos) in random video subsamples of
     1, 2, 5, 10, 18, 45, 100, 200, 400 M units (whatever each corpus allows), 10 seeds each, explainer videos dropped
 (b) cross-language concordance at a matched size of 18 M units (ja YouTube size): Mandarin (Emilia) and Korean are
     subsampled, Japanese is used whole; Cohen's kappa on alive/not alive for shared keys; Spearman on Zipf for keys
     heard in both
 (c) Mandarin vs Cantonese at matched size: Emilia subsampled to the Cantonese size (12.4 M); count-based alive
     (3+ hits) because Cantonese ASR has no video ids
 (d) shared vs language-only survival: odds ratio and Fisher exact test, full corpora
 (e) HKCanCor (Luke & Wong 2015; CC BY 4.0, on disk): idiom hits in the transcribed corpus vs our Cantonese counts
Output: results/survival_extra.json
"""
import csv, json, math, os, random, re
from collections import defaultdict, Counter
import numpy as np
from scipy.stats import fisher_exact, spearmanr
import opencc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CNT = os.path.join(ROOT, 'data', 'counts')
SPOKEN = {'zh_yt': 'zh', 'zh_emilia': 'zh', 'yue_yt': 'zh', 'ja_yt': 'ja', 'ko_yt': 'ko'}
inv = defaultdict(dict)
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'all_keys.csv'), encoding='utf-8')):
    inv[r['lang']][r['key']] = r
items = {(r['key'], r['lang']): r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'survival_items.csv'), encoding='utf-8'))}
D = {c: json.load(open(os.path.join(CNT, f'{c}.json'), encoding='utf-8')) for c in SPOKEN}


def explainers(d):
    bad = {v for v, n in d['meta'].items() if n}
    dens = {v: 1000 * len(h) / d['units'][v] for v, h in d['hits'].items() if d['units'].get(v, 0) >= 1000 and v != '_pooled'}
    cut = float(np.percentile(list(dens.values()), 99.5))
    return (bad | {v for v, x in dens.items() if x > cut}) - {'_pooled'}


BAD = {c: explainers(D[c]) for c in D}
VIDS = {c: sorted(v for v in D[c]['units'] if v not in BAD[c] and v != '_pooled') for c in D}
HITS = {}
for c in D:   # key -> {video: n}
    h = defaultdict(dict)
    for v, kk in D[c]['hits'].items():
        if v in BAD[c]:
            continue
        for k, n in kk.items():
            h[k][v] = n
    HITS[c] = h


def subsample(c, target, seed):
    rnd = random.Random(seed); order = VIDS[c][:]; rnd.shuffle(order)
    take, u = set(), 0
    for v in order:
        take.add(v); u += D[c]['units'][v]
        if u >= target:
            return take, u
    return None, u


def stats_in(c, take, keys):
    heard = alive = 0; per = {}
    for k in keys:
        pv = HITS[c].get(k, {})
        nv = sum(1 for v in pv if v in take); n = sum(n for v, n in pv.items() if v in take)
        per[k] = (n, nv)
        heard += n > 0; alive += nv >= 3
    return heard, alive, per


out = {}
# (a) coverage curves
SIZES = [1e6, 2e6, 4.5e6, 10e6, 18e6, 44e6, 100e6, 200e6, 400e6]
curves = {}
for c, lang in SPOKEN.items():
    keys = list(inv[lang]); cur = []
    for s in SIZES:
        hs, as_ = [], []
        for seed in range(10):
            take, u = subsample(c, s, seed)
            if take is None:
                break
            h, a, _ = stats_in(c, take, keys)
            hs.append(h / len(keys)); as_.append(a / len(keys))
        if hs:
            cur.append({'units': s, 'heard_share': round(float(np.mean(hs)), 4), 'alive_share': round(float(np.mean(as_)), 4),
                        'alive_sd': round(float(np.std(as_)), 4)})
    curves[c] = cur
out['curves'] = curves

# (a2) the 446 trilateral keys (in all three inventories): alive share per language at matched sizes
al = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'aligned.csv'), encoding='utf-8')))
tri = [r['key'] for r in al if r['zh_form'] and r['ja_form'] and r['ko_form']]
tc = {}
for c in ('zh_emilia', 'ja_yt', 'ko_yt', 'zh_yt'):
    cur = []
    for s_ in (4.5e6, 6.75e6, 9e6, 18e6):   # 1.5x and 2x the Mandarin YouTube size bracket script-unit corrections
        as_ = []
        for seed in range(10):
            take, u = subsample(c, s_, 300 + seed)
            if take is None:
                break
            as_.append(stats_in(c, take, tri)[1] / len(tri))
        if as_:
            cur.append({'units': s_, 'alive_share': round(float(np.mean(as_)), 4), 'alive_sd': round(float(np.std(as_)), 4)})
    tc[c] = cur
out['trilateral_matched'] = {'n': len(tri), 'by_corpus': tc}

# (b) cross-language concordance at 18 M units
aligned = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'aligned.csv'), encoding='utf-8')))
SP = {'zh': 'zh_emilia', 'ja': 'ja_yt', 'ko': 'ko_yt'}
M = 18_000_000


def kappa(x, y):
    n = len(x); po = sum(a == b for a, b in zip(x, y)) / n
    px, py = sum(x) / n, sum(y) / n
    pe = px * py + (1 - px) * (1 - py)
    return (po - pe) / (1 - pe) if pe < 1 else None


xl = {}
for a, b in (('zh', 'ja'), ('zh', 'ko'), ('ja', 'ko')):
    ks = [r['key'] for r in aligned if r[f'{a}_form'] and r[f'{b}_form']]
    ka, rh, tabs = [], [], Counter()
    for seed in range(10):
        per = {}
        for l in (a, b):
            c = SP[l]
            take = set(VIDS[c]) if c == 'ja_yt' else subsample(c, M, 100 + seed)[0]
            per[l] = stats_in(c, take, ks)[2]
        xa = [int(per[a][k][1] >= 3) for k in ks]; xb = [int(per[b][k][1] >= 3) for k in ks]
        ka.append(kappa(xa, xb)); tabs.update(zip(xa, xb))
        both = [k for k in ks if per[a][k][0] and per[b][k][0]]
        if len(both) > 10:
            rh.append(spearmanr([per[a][k][0] for k in both], [per[b][k][0] for k in both]).correlation)
    xl[f'{a}-{b}'] = {'n': len(ks), 'kappa_alive_mean': round(float(np.mean(ka)), 3),
                      'mean_table': {f'{x}{y}': round(n / 10, 1) for (x, y), n in sorted(tabs.items())},
                      'rho_counts_heard_both_mean': round(float(np.mean(rh)), 3) if rh else None}
out['cross_language_18M'] = xl

# (c) Mandarin vs Cantonese at the Cantonese size, count-based
keys = list(inv['zh'])
yue_u = sum(D['yue_yt']['units'][v] for v in D['yue_yt']['units'] if v not in BAD['yue_yt'])
yue_cnt = {k: sum(HITS['yue_yt'].get(k, {}).values()) for k in keys}
res = []
for seed in range(10):
    take, _ = subsample('zh_emilia', yue_u, 200 + seed)
    man = {k: sum(n for v, n in HITS['zh_emilia'].get(k, {}).items() if v in take) for k in keys}
    t = Counter((int(man[k] >= 3), int(yue_cnt[k] >= 3)) for k in keys)
    res.append(t)
mc = {f'{x}{y}': round(float(np.mean([t[(x, y)] for t in res])), 1) for x in (0, 1) for y in (0, 1)}
out['mandarin_cantonese_matched'] = {'units': yue_u, 'mean_table_mandarin_cantonese': mc,
                                     'note': '11 = both 3+ hits, 10 = Mandarin only, 01 = Cantonese only'}
# same for shared (zh+ja/ko) idioms only
sh = [k for k in keys if inv['zh'][k]['shared'] == '1']
res = []
for seed in range(10):
    take, _ = subsample('zh_emilia', yue_u, 200 + seed)
    man = {k: sum(n for v, n in HITS['zh_emilia'].get(k, {}).items() if v in take) for k in sh}
    res.append(Counter((int(man[k] >= 3), int(yue_cnt[k] >= 3)) for k in sh))
out['mandarin_cantonese_matched']['shared_only'] = {'n': len(sh), **{f'{x}{y}': round(float(np.mean([t[(x, y)] for t in res])), 1) for x in (0, 1) for y in (0, 1)}}

# (d) shared vs language-only
so = {}
for c, lang in SPOKEN.items():
    ks = [k for k in inv[lang] if lang != 'ko' or inv[lang][k]['src'] == 'sajaseongeo']
    a = sum(1 for k in ks if inv[lang][k]['shared'] == '1' and items[(k, lang)][f'{c}_alive'] == '1')
    b = sum(1 for k in ks if inv[lang][k]['shared'] == '1') - a
    cc = sum(1 for k in ks if inv[lang][k]['shared'] != '1' and items[(k, lang)][f'{c}_alive'] == '1')
    d = sum(1 for k in ks if inv[lang][k]['shared'] != '1') - cc
    orr, p = fisher_exact([[a, b], [cc, d]])
    se = math.sqrt(1 / max(a, .5) + 1 / max(b, .5) + 1 / max(cc, .5) + 1 / max(d, .5))
    so[c] = {'shared_alive': a, 'shared_n': a + b, 'only_alive': cc, 'only_n': cc + d, 'odds_ratio': round(orr, 2),
             'or_ci95': [round(math.exp(math.log(orr) - 1.96 * se), 2), round(math.exp(math.log(orr) + 1.96 * se), 2)],
             'fisher_p': float(f'{p:.2g}')}
out['shared_vs_only'] = so

# (e) HKCanCor
t2s, s2hk = opencc.OpenCC('t2s'), opencc.OpenCC('s2hk')
forms = defaultdict(set)
for k, r in inv['zh'].items():
    for f in {r['form'], k, s2hk.convert(k)}:
        forms[f].add(k)
hk = Counter(); hku = 0
for line in open('inputs/hkcancor/utterances.txt', encoding='utf-8'):
    t = re.sub(r'\s+', '', line); hku += len(re.findall(r'[\u3400-\u9fff]', t))
    for i in range(len(t) - 3):
        for k in forms.get(t[i:i + 4], ()):
            hk[k] += 1
both = [k for k in hk if yue_cnt.get(k)]
out['hkcancor'] = {'chars': hku, 'idiom_types_heard': len(hk), 'tokens': sum(hk.values()),
                   'types_also_heard_in_our_cantonese': len(both),
                   'share_of_hkcancor_types_heard_in_ours': round(len(both) / max(1, len(hk)), 3),
                   'share_alive_in_ours_among_hkcancor_types': round(sum(1 for k in hk if items[(k, 'zh')]['yue_yt_alive'] == '1') / max(1, len(hk)), 3)}
json.dump(out, open(os.path.join(ROOT, 'results', 'survival_extra.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
