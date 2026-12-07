"""Step 8. Private concordances (never published): sample real caption lines for chosen keys, for
  (a) the matcher precision audit: 60 random 'alive' keys per spoken corpus, one random hit line each;
  (b) false-friend verification: up to 4 lines per language for each idiom that either judge family calls not SAME
      (O or D; both families judged it) and that is alive in both languages of the pair.
Lines are written to private/ (git-ignored). The judge sees the line plus one line of context either side.
Run: python -I -X utf8 scripts/08_concordance.py precision|falsefriends
"""
import csv, json, os, random, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
cnt = importlib.import_module('02_count')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIV = os.path.join(ROOT, 'private'); os.makedirs(PRIV, exist_ok=True)
B = cnt.BULK
FILES = {'zh_yt': ([f'{B}/zh/{s}.tsv' for s in ('yodas', 'captions', 'ocr')], 'zh', cnt.han_forms),
         'zh_emilia': ([f'{B}/zh_emilia/emilia.tsv'], 'zh', cnt.han_forms),
         'yue_yt': ([f'{B}/yue/{s}.tsv' for s in ('yt_asr', 'ocr', 'captions')], 'yue', cnt.han_forms),
         'ja_yt': ([f'{B}/ja/{s}.tsv' for s in ('yodas', 'captions', 'ocr')], 'ja', cnt.ja_forms),
         'ko_yt': ([f'{B}/ko/{s}.tsv' for s in ('yodas', 'captions', 'ocr')], 'ko', cnt.ko_forms)}
INV = {'zh_yt': 'zh', 'zh_emilia': 'zh', 'yue_yt': 'zh', 'ja_yt': 'ja', 'ko_yt': 'ko'}


def collect(corpus, want, per_key, seed):
    """reservoir-sample up to per_key matching lines (with neighbours) for each key in want"""
    files, lang, forms = FILES[corpus]
    rnd = random.Random(seed); seen = defaultdict(int); res = defaultdict(list)
    for path in files:
        prev, buf = '', None
        lines = open(path, encoding='utf-8', errors='replace')
        for line in lines:
            p = line.rstrip('\n').split('\t')
            text = p[2] if len(p) > 2 else ''
            if buf is not None:       # fill the 'next' context of the previous hit
                for k, i in buf:
                    if i < len(res[k]) and res[k][i]['next'] is None:
                        res[k][i]['next'] = text
                buf = None
            hits = set()
            if lang == 'ko':
                for m in cnt.KO_START.finditer(text):
                    hits |= forms.get(m.group(1), set())
            else:
                for i in range(len(text) - 3):
                    hits |= forms.get(text[i:i + 4], set())
            newbuf = []
            for k in hits & want:
                seen[k] += 1
                rec = {'key': k, 'corpus': corpus, 'video': p[0], 'prev': prev, 'line': text, 'next': None}
                if len(res[k]) < per_key:
                    res[k].append(rec); newbuf.append((k, len(res[k]) - 1))
                else:
                    j = rnd.randrange(seen[k])
                    if j < per_key:
                        res[k][j] = rec; newbuf.append((k, j))
            buf = newbuf or None
            prev = text
    return res


mode = sys.argv[1] if len(sys.argv) > 1 else 'precision'
surv = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'survival_items.csv'), encoding='utf-8')))
out = []
if mode == 'precision':
    for c, lang in INV.items():
        alive = sorted(r['key'] for r in surv if r['lang'] == lang and r[f'{c}_alive'] == '1')
        pick = set(random.Random(f'prec|{c}').sample(alive, min(60, len(alive))))
        res = collect(c, pick, 1, f'prec|{c}')
        disp = {r['key']: r['display'] for r in surv if r['lang'] == lang}
        for k in sorted(res):
            for rec in res[k]:
                rec['idiom'] = disp.get(k, k); out.append(rec)
        print(c, len(pick), 'keys,', sum(len(v) for v in res.values()), 'lines')
    fn = 'conc_precision.jsonl'
else:
    drift = [r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'drift_items.csv'), encoding='utf-8'))]
    sv = {(r['key'], r['lang']): r for r in surv}
    SP = {'zh': 'zh_emilia', 'ja': 'ja_yt', 'ko': 'ko_yt'}
    targets = defaultdict(set)
    for r in drift:
        T3 = {'SAME': 'S', 'NARROWER': 'O', 'BROADER': 'O', 'SHIFTED': 'D', 'OPPOSITE': 'D', 'UNRELATED': 'D'}
        # upper-bound set: both families judged it and either calls it O or D; the consensus subset is marked in step 9
        if not r['gemini'] or (T3[r['haiku']] == 'S' and T3[r['gemini']] == 'S'):
            continue
        a, b = r['pair'].split('-')
        if sv[(r['key'], a)][f'{SP[a]}_alive'] == '1' and sv[(r['key'], b)][f'{SP[b]}_alive'] == '1':
            targets[SP[a]].add(r['key']); targets[SP[b]].add(r['key'])
    for c, ks in targets.items():
        res = collect(c, ks, 4, f'ff|{c}')
        lang = INV[c]
        disp = {r['key']: r['display'] for r in surv if r['lang'] == lang}
        for k in sorted(res):
            for rec in res[k]:
                rec['idiom'] = disp.get(k, k); out.append(rec)
        print(c, len(ks), 'keys,', sum(len(v) for v in res.values()), 'lines')
    fn = 'conc_falsefriends.jsonl'
with open(os.path.join(PRIV, fn), 'w', encoding='utf-8') as f:
    for i, r in enumerate(out):
        r['cid'] = f'c{i:05d}'
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', fn, len(out))
