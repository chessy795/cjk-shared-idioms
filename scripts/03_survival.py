"""Step 3. Spoken survival of dictionary idioms, per language, with dispersion, filtering, held-out halves and
size-matched subsamples.

Definitions
  explainer video  a video (Emilia: speaker) with a meta-linguistic word (成语, 四字熟語, 사자성어, ...) in any line, or
                   one whose distinct-idiom density (keys per 1,000 units) is above the 99.5th percentile of videos with
                   at least 1,000 units. Dropped in the 'filtered' counts.
  alive            heard in 3 or more distinct (filtered) videos. Cantonese ASR text has no video ids and counts as one
                   pooled pseudo-video, so Cantonese dispersion rests on the subtitle-OCR videos.
  Zipf             log10((count + 1) / (units in millions + types in millions)) + 3 (van Heuven et al., 2014).
  DP               Gries' deviation of proportions over videos (0 even, 1 concentrated).
  held-out         20 random halvings of the videos (seeds 1-20): an idiom 'alive in A' (2+ videos in half A) counts as
                   confirmed if it occurs at least once in half B.
  size-matched     20 random video subsamples per corpus, each stopped at the first video that brings it to 4.5 M units
                   (below the smallest corpus), alive = 3+ videos within the subsample.
Outputs: data/survival_items.csv, results/survival.json
"""
import csv, json, math, os, random, re
from collections import defaultdict, Counter
import numpy as np
import pyarrow.parquet as pq
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CNT = os.path.join(ROOT, 'data', 'counts')
RES = os.path.join(ROOT, 'results'); os.makedirs(RES, exist_ok=True)
CORPORA = {'zh_yt': 'zh', 'zh_emilia': 'zh', 'yue_yt': 'zh', 'ja_yt': 'ja', 'ko_yt': 'ko'}   # corpus -> inventory
WRITTEN = {'zh_news': 'zh', 'ja_news': 'ja', 'ko_news': 'ko', 'yue_forum': 'zh'}
MATCH_UNITS = 4_500_000
POOLED = {'_pooled'}

inv = defaultdict(dict)          # lang -> key -> row
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'all_keys.csv'), encoding='utf-8')):
    inv[r['lang']][r['key']] = r
n_types = {l: len(v) for l, v in inv.items()}   # smoothing uses the corpus language's own inventory size


def load(name):
    return json.load(open(os.path.join(CNT, f'{name}.json'), encoding='utf-8'))


def explainers(d):
    bad = {v for v, n in d['meta'].items() if n}
    dens = {v: 1000 * len(h) / d['units'][v] for v, h in d['hits'].items() if d['units'].get(v, 0) >= 1000 and v not in POOLED}
    if dens:
        cut = float(np.percentile(list(dens.values()), 99.5))
        bad |= {v for v, x in dens.items() if x > cut}
    return bad - POOLED


def per_key(d, drop=frozenset()):
    """key -> (count, videos, per-video counts dict) over the kept videos"""
    cnt, vids = Counter(), defaultdict(dict)
    for v, h in d['hits'].items():
        if v in drop:
            continue
        for k, n in h.items():
            cnt[k] += n; vids[k][v] = n
    return cnt, vids


def dp(pv, units, total):
    """Gries DP over all kept videos; pv = {video: count}"""
    f = sum(pv.values())
    if not f:
        return None
    # sum over all videos of |p_v - s_v| = 1 + sum over videos with hits of (|p_v - s_v| - s_v)
    s = 1 + sum(abs(n / f - units[v] / total) - units[v] / total for v, n in pv.items() if v in units)
    return round(0.5 * s, 4)


def zipf(c, units, lang):
    """Zipf-like scale after van Heuven et al. (2014), per million characters (Hangul syllables for Korean), not words"""
    return math.log10((c + 1) / (units / 1e6 + n_types[lang] / 1e6)) + 3


# ---------- Korean homophones: Hangul strings that are also other Urimalsaem headwords ----------
ko_hom = {}
origins = defaultdict(set)
FIELD = re.compile(r'어휘: ([^,]+),.*?(?:원어: ([^,]+),)?')
for f in ['inputs/urimal_hf/0000.parquet', 'inputs/urimal_hf/0001.parquet']:
    for t in pq.read_table(f).column('text').to_pylist():
        head = t.split('\n')[0]
        m = re.match(r'어휘: ([^,]+),', head)
        if not m or '북한어' in head or '옛말' in head or '방언' in head:
            continue
        w = m.group(1).replace('-', '').replace('^', '')
        if len(w) != 4:
            continue
        o = re.search(r'원어: ([^,]+),', head)
        origins[w].add(o.group(1).strip() if o else 'native')
for k, r in inv['ko'].items():
    hg = r['display']
    other = {o for o in origins.get(hg, set()) if o != r['form']}
    ko_hom[k] = int(bool(other))

# ---------- per corpus ----------
summary, items = {}, defaultdict(dict)
data = {c: load(c) for c in list(CORPORA) + list(WRITTEN)}
for c, lang in CORPORA.items():
    d = data[c]
    bad = explainers(d)
    units_all = {v: u for v, u in d['units'].items()}
    kept_units = {v: u for v, u in units_all.items() if v not in bad}
    tot = sum(kept_units.values())
    raw_cnt, raw_v = per_key(d)
    cnt, vids = per_key(d, bad)
    for k in inv[lang]:
        pv = vids.get(k, {})
        nv = sum(1 for v in pv if v not in POOLED) + (1 if any(v in POOLED for v in pv) else 0)
        items[(k, lang)][f'{c}_count'] = cnt.get(k, 0)
        items[(k, lang)][f'{c}_count_unfiltered'] = raw_cnt.get(k, 0)
        items[(k, lang)][f'{c}_videos'] = nv
        items[(k, lang)][f'{c}_zipf'] = round(zipf(cnt.get(k, 0), tot, lang), 3)
        items[(k, lang)][f'{c}_dp'] = dp(pv, kept_units, tot) if pv else ''
        items[(k, lang)][f'{c}_alive'] = int(nv >= 3)
        items[(k, lang)][f'{c}_alive_unfiltered'] = int(len(raw_v.get(k, {})) >= 3)
    keys = list(inv[lang])
    alive = [items[(k, lang)][f'{c}_alive'] for k in keys]
    s = {'lang_inventory': lang, 'units': tot, 'pooled_units': sum(u for v, u in kept_units.items() if v in POOLED), 'units_unfiltered': sum(units_all.values()), 'videos': len(kept_units),
         'explainer_videos_dropped': len(bad), 'inventory': len(keys),
         'heard_any': sum(1 for k in keys if items[(k, lang)][f'{c}_count'] > 0),
         'alive': sum(alive), 'alive_share': round(sum(alive) / len(keys), 4),
         'alive_unfiltered': sum(items[(k, lang)][f'{c}_alive_unfiltered'] for k in keys)}
    # shared vs language-only (Korean: sajaseongeo-list items only, so Urimalsaem-only rows do not bias 'shared')
    for grp in ('shared', 'only'):
        ks = [k for k in keys if (inv[lang][k]['shared'] == '1') == (grp == 'shared')
              and (lang != 'ko' or inv[lang][k]['src'] == 'sajaseongeo')]
        a = sum(items[(k, lang)][f'{c}_alive'] for k in ks)
        s[f'{grp}_n'], s[f'{grp}_alive'] = len(ks), a
        s[f'{grp}_alive_share'] = round(a / len(ks), 4) if ks else None
    if lang == 'ko':
        nh = [k for k in keys if not ko_hom[k]]
        s['ko_homophone_flagged'] = sum(ko_hom[k] for k in keys)
        s['alive_nonhomophone'] = sum(items[(k, lang)][f'{c}_alive'] for k in nh)
        s['alive_share_nonhomophone'] = round(s['alive_nonhomophone'] / len(nh), 4)
    # held-out halves
    vlist = sorted(v for v in kept_units if v not in POOLED)
    conf, base = [], []
    for seed in range(1, 21):
        rnd = random.Random(seed); A = set(v for v in vlist if rnd.random() < 0.5)
        ca, cb = Counter(), Counter()
        for k in keys:
            pv = vids.get(k, {})
            ca[k] = sum(1 for v in pv if v in A); cb[k] = sum(1 for v in pv if v not in A and v not in POOLED)
        aliveA = [k for k in keys if ca[k] >= 2]
        zeroA = [k for k in keys if ca[k] == 0]
        conf.append(sum(1 for k in aliveA if cb[k] >= 1) / max(1, len(aliveA)))
        base.append(sum(1 for k in zeroA if cb[k] >= 1) / max(1, len(zeroA)))
    s['heldout_confirm_rate'] = round(float(np.mean(conf)), 4)
    s['heldout_confirm_sd'] = round(float(np.std(conf)), 4)
    s['heldout_zeroA_heard_in_B'] = round(float(np.mean(base)), 4)
    # size-matched subsamples
    shares = []
    for seed in range(1, 21):
        rnd = random.Random(1000 + seed); order = vlist[:]; rnd.shuffle(order)
        take, u = set(), 0
        for v in order:
            take.add(v); u += kept_units[v]
            if u >= MATCH_UNITS:
                break
        if u < MATCH_UNITS:
            break
        a = 0
        for k in keys:
            pv = vids.get(k, {})
            if sum(1 for v in pv if v in take) >= 3:
                a += 1
        shares.append(a / len(keys))
    s['matched_alive_share_mean'] = round(float(np.mean(shares)), 4) if shares else None
    s['matched_alive_share_ci'] = [round(float(np.percentile(shares, 2.5)), 4), round(float(np.percentile(shares, 97.5)), 4)] if shares else None
    summary[c] = s

for c, lang in WRITTEN.items():
    d = data[c]; tot = sum(d['units'].values()); cnt, _ = per_key(d)
    for k in inv[lang]:
        items[(k, lang)][f'{c}_count'] = cnt.get(k, 0)
        items[(k, lang)][f'{c}_zipf'] = round(zipf(cnt.get(k, 0), tot, lang), 3)
    keys = list(inv[lang])
    summary[c] = {'units': tot, 'inventory': len(keys), 'heard_any': sum(1 for k in keys if cnt.get(k, 0) > 0),
                  'ge3': sum(1 for k in keys if cnt.get(k, 0) >= 3)}

# ---------- cross-corpus agreement (Spearman on Zipf; idioms heard in either corpus) ----------
def rho(c1, c2, lang, keys=None):
    ks = keys or list(inv[lang])
    x = [items[(k, lang)][f'{c1}_zipf'] for k in ks]; y = [items[(k, lang)][f'{c2}_zipf'] for k in ks]
    hx = [(a, b) for k, a, b in zip(ks, x, y) if items[(k, lang)][f'{c1}_count'] or items[(k, lang)][f'{c2}_count']]
    if len(hx) < 10:
        return None
    r = spearmanr([a for a, _ in hx], [b for _, b in hx]).correlation
    return {'rho': round(float(r), 3), 'n': len(hx)}
agree = {
    'zh_yt~zh_emilia (Mandarin, two independent spoken sources)': rho('zh_yt', 'zh_emilia', 'zh'),
    'zh_yt~zh_news': rho('zh_yt', 'zh_news', 'zh'),
    'zh_emilia~zh_news': rho('zh_emilia', 'zh_news', 'zh'),
    'zh_emilia~yue_yt (Mandarin vs Cantonese speech)': rho('zh_emilia', 'yue_yt', 'zh'),
    'zh_yt~yue_yt': rho('zh_yt', 'yue_yt', 'zh'),
    'yue_yt~yue_forum': rho('yue_yt', 'yue_forum', 'zh'),
    'ja_yt~ja_news': rho('ja_yt', 'ja_news', 'ja'),
    'ko_yt~ko_news': rho('ko_yt', 'ko_news', 'ko'),
}
summary['agreement'] = agree

# ---------- cross-language survival on shared keys ----------
aligned = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'aligned.csv'), encoding='utf-8')))
SP = {'zh': 'zh_emilia', 'ja': 'ja_yt', 'ko': 'ko_yt'}
xl = {}
for a, b in (('zh', 'ja'), ('zh', 'ko'), ('ja', 'ko')):
    ks = [r['key'] for r in aligned if r[f'{a}_form'] and r[f'{b}_form']]
    za = [items[(k, a)][f'{SP[a]}_zipf'] for k in ks]; zb = [items[(k, b)][f'{SP[b]}_zipf'] for k in ks]
    aa = [items[(k, a)][f'{SP[a]}_alive'] for k in ks]; ab = [items[(k, b)][f'{SP[b]}_alive'] for k in ks]
    heard = [i for i, k in enumerate(ks) if items[(k, a)][f'{SP[a]}_count'] or items[(k, b)][f'{SP[b]}_count']]
    r = spearmanr([za[i] for i in heard], [zb[i] for i in heard]).correlation if len(heard) > 10 else None
    tab = Counter((x, y) for x, y in zip(aa, ab))
    xl[f'{a}-{b}'] = {'n': len(ks), 'both_alive': tab[(1, 1)], f'{a}_only': tab[(1, 0)], f'{b}_only': tab[(0, 1)],
                      'neither': tab[(0, 0)], 'rho_zipf_heard_either': round(float(r), 3) if r is not None else None,
                      'n_heard_either': len(heard)}
# Mandarin vs Cantonese on Chinese idioms (Mandarin from Emilia; sizes differ, so also the size-matched YouTube pair)
ks = list(inv['zh'])
t = Counter((items[(k, 'zh')]['zh_emilia_alive'], items[(k, 'zh')]['yue_yt_alive']) for k in ks)
xl['mandarin-cantonese'] = {'n': len(ks), 'both_alive': t[(1, 1)], 'mandarin_only': t[(1, 0)], 'cantonese_only': t[(0, 1)], 'neither': t[(0, 0)]}
t = Counter((items[(k, 'zh')]['zh_yt_alive'], items[(k, 'zh')]['yue_yt_alive']) for k in ks)
xl['mandarin_yt-cantonese'] = {'n': len(ks), 'both_alive': t[(1, 1)], 'mandarin_only': t[(1, 0)], 'cantonese_only': t[(0, 1)], 'neither': t[(0, 0)]}
summary['cross_language'] = xl

# trilateral keys alive in all available spoken languages
tri = [r['key'] for r in aligned if r['zh_form'] and r['ja_form'] and r['ko_form']]
summary['trilateral'] = {'n': len(tri), 'alive_all_three': sum(1 for k in tri if items[(k, 'zh')]['zh_emilia_alive'] and items[(k, 'ja')]['ja_yt_alive'] and items[(k, 'ko')]['ko_yt_alive']),
                         'alive_all_four_incl_cantonese': sum(1 for k in tri if items[(k, 'zh')]['zh_emilia_alive'] and items[(k, 'zh')]['yue_yt_alive'] and items[(k, 'ja')]['ja_yt_alive'] and items[(k, 'ko')]['ko_yt_alive'])}

json.dump(summary, open(os.path.join(RES, 'survival.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
cols = sorted({c for v in items.values() for c in v})
with open(os.path.join(ROOT, 'data', 'survival_items.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'lang', 'form', 'display', 'src', 'shared', 'ko_homophone'] + cols)
    for (k, l), v in sorted(items.items()):
        r = inv[l][k]
        w.writerow([k, l, r['form'], r['display'], r['src'], r['shared'], ko_hom.get(k, '') if l == 'ko' else ''] + [v.get(c, '') for c in cols])
print(json.dumps(summary, indent=1, ensure_ascii=False))
