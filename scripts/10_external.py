"""Step 10. Convergent checks against published spoken norms (local copies in ext/, not redistributed).
  TUBELEX-ZH (Nohejl et al. 2025, BSD-3): YouTube subtitles, word-segmented; columns word, count, videos, channels
  SUBTLEX-CH-WF (Cai & Brysbaert 2010): film subtitles, word-segmented; Word, WCount, W-CD (contexts)
Both are segmented word lists, so an idiom the segmenter split is missing: their counts are lower bounds.
TUBELEX-JA is not used: its UniDic segmentation splits yojijukugo into two words.
For every Mandarin inventory idiom (simplified key): external count and dispersion, Spearman rho with our counts on
idioms heard in either list, alive in the external list (3+ videos / contexts), and the shared vs zh-only odds ratio.
Output: results/external.json
"""
import csv, json, lzma, math, os
import openpyxl
from scipy.stats import fisher_exact, spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(ROOT, 'ext')

zh = {r['key']: r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'survival_items.csv'), encoding='utf-8')) if r['lang'] == 'zh'}

# every written form of each zh inventory idiom (simplified key, traditional form, listed variants, OpenCC s2t)
import opencc
s2t = opencc.OpenCC('s2t')
form2key = {}
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'all_keys.csv'), encoding='utf-8')):
    if r['lang'] != 'zh':
        continue
    for f in {r['key'], r['form'], r['display'], s2t.convert(r['key'])} | set(r['keys'].split('|')):
        if len(f) == 4:
            form2key.setdefault(f, r['key'])

def add(d, k, n, v):
    a, b = d.get(k, (0, 0)); d[k] = (a + n, b + v)   # videos summed over forms: an upper bound

tub, tub_total = {}, 0
with lzma.open(os.path.join(EXT, 'tubelex', 'tubelex-zh.tsv.xz'), 'rt', encoding='utf-8') as f:
    next(f)
    for line in f:
        p = line.rstrip('\n').split('\t')
        n = int(p[1]); tub_total += n
        if len(p[0]) == 4 and p[0] in form2key:
            add(tub, form2key[p[0]], n, int(p[2]))

sub, sub_total = {}, None
ws = openpyxl.load_workbook(os.path.join(EXT, 'subtlex_ch', 'SUBTLEX-CH-WF.xlsx'), read_only=True).active
for i, r in enumerate(ws.iter_rows(values_only=True)):
    if i == 0:
        sub_total = int(str(r[0]).split(':')[1].replace(',', '').strip())
    if i < 3 or not r[0]:
        continue
    w = str(r[0]).strip()
    if len(w) == 4 and w in form2key:
        add(sub, form2key[w], int(r[1]), int(r[4]))

out = {'tubelex_tokens': tub_total, 'subtlex_tokens': sub_total, 'inventory': len(zh)}
for name, ext in (('tubelex', tub), ('subtlex', sub)):
    o = {'idioms_found': len(ext), 'alive_3plus': sum(1 for v in ext.values() if v[1] >= 3)}
    o['alive_share'] = round(o['alive_3plus'] / len(zh), 4)
    for ours in ('zh_yt', 'zh_emilia'):
        ks = [k for k in zh if k in ext or int(zh[k][f'{ours}_count'] or 0) > 0]
        a = [int(zh[k][f'{ours}_count'] or 0) for k in ks]; b = [ext.get(k, (0, 0))[0] for k in ks]
        rho = spearmanr(a, b).statistic
        al = [(zh[k][f'{ours}_alive'] == '1', ext.get(k, (0, 0))[1] >= 3) for k in zh]
        both = sum(x and y for x, y in al); either = sum(x or y for x, y in al)
        o[f'vs_{ours}'] = {'n_heard_either': len(ks), 'spearman': round(float(rho), 3),
                           'alive_both': both, 'alive_jaccard': round(both / max(1, either), 3),
                           'ext_alive_also_ours': round(both / max(1, sum(y for _, y in al)), 3)}
    sh = [k for k in zh if zh[k]['shared'] == '1']; on = [k for k in zh if zh[k]['shared'] != '1']
    sa = sum(ext.get(k, (0, 0))[1] >= 3 for k in sh); oa = sum(ext.get(k, (0, 0))[1] >= 3 for k in on)
    t = [[sa, len(sh) - sa], [oa, len(on) - oa]]
    orr, p = fisher_exact(t)
    se = math.sqrt(sum(1 / max(x, 0.5) for row in t for x in row))
    o['shared_vs_only'] = {'shared_alive': sa, 'shared_n': len(sh), 'only_alive': oa, 'only_n': len(on), 'odds_ratio': round(orr, 2),
                           'or_ci95': [round(math.exp(math.log(orr) - 1.96 * se), 2), round(math.exp(math.log(orr) + 1.96 * se), 2)],
                           'fisher_p': float(f'{p:.2g}')}
    out[name] = o

json.dump(out, open(os.path.join(ROOT, 'results', 'external.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
