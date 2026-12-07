"""Step 1. Align four-character idioms across Mandarin (zh), Japanese (ja) and Korean (ko) by canonical hanzi form.

Inputs (all local; see STATUS.md for licences):
  zh  LBU inventory fe_zh.json (chengyu/idiom, CC-CEDICT + Wiktionary + Xinhua) and Xinhua idiom.json (Chinese definitions)
  ja  LBU inventory fe_ja.json (yojijukugo, JMdict) and Japanese Wiktionary (kaikki extract; categories, definitions)
  ko  LBU inventory fe_ko.json (sajaseongeo list, used as a membership flag only) and Urimalsaem (hanja, definitions)
Canonical key: to traditional (OpenCC s2t for zh; for ja the reverse of OpenCC's JPVariants table, first listed
traditional form wins where a shinjitai maps to several, e.g. 弁), then OpenCC t2s, then one direct Unihan kZVariant step
(smallest code point of the character and its kZVariant). Transitive kSemanticVariant closure was tried and rejected:
it merged unrelated characters. Rows whose traditional spellings still differ are flagged fold_diff and logged.

Outputs: data/aligned.csv (one row per canonical key, idiom-marked in >= 2 languages), data/defs.jsonl (native and
English definitions per key and language; dictionary text, CC BY-SA for jawikt/Urimalsaem), data/fold_log.csv,
data/funnel.json. Run: python -I -X utf8 scripts/01_align.py
"""
import csv, gzip, json, os, re, sys
from collections import defaultdict, Counter
import opencc
import pyarrow.parquet as pq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
LBU = 'LOCAL/yt_lang_ext/ext/data'
UNIHAN = 'LOCAL/hanzi_readings/data/unihan/Unihan_Variants.txt'
XINHUA = 'inputs/xinhua/idiom.json'
JAWIKT = 'inputs/jawikt/ja-extract.jsonl.gz'
URIMAL = ['inputs/urimal_hf/0000.parquet', 'inputs/urimal_hf/0001.parquet']
JMDICT = 'inputs/jmdict/jmdict-all-3.6.2.json'
os.makedirs(DATA, exist_ok=True)

HAN = re.compile(r'^[\u3400-\u9fff\uf900-\ufaff]{4}$')
s2t = opencc.OpenCC('s2t')
# OpenCC ships JPVariants (traditional -> shinjitai) but no jp2t config in this build: reverse it per character.
_JPV = os.path.join(os.path.dirname(opencc.__file__), 'dictionary', 'JPVariants.txt')
_jp_rev = {}
for _l in open(_JPV, encoding='utf-8'):
    _t, _j = _l.rstrip('\n').split('\t')[:2]
    for _c in _j.split():
        if len(_c) == 1 and len(_t) == 1:
            _jp_rev.setdefault(_c, _t)
class _JP:
    def convert(self, s):
        return ''.join(_jp_rev.get(c, c) for c in s)
jp2t = _JP()

# ---------- canonical key ----------
# Everything goes to simplified (OpenCC t2s) after script-specific conversion to traditional, so traditional,
# shinjitai and simplified spellings of the same idiom share one key. Then one direct (non-transitive) Unihan
# kZVariant step (same abstract character, different glyph). Transitive closure over kSemanticVariant was tried and
# rejected: it chains unrelated characters (e.g. 水 and 光). Rows whose source spellings still differ after
# conversion to traditional are flagged (fold_diff) and listed in fold_log.csv for review.
t2s = opencc.OpenCC('t2s')
zvar = {}
for line in open(UNIHAN, encoding='utf-8'):
    if line.startswith('#') or not line.strip():
        continue
    cp, field, val = line.rstrip('\n').split('\t')[:3]
    if field == 'kZVariant':
        a_ = chr(int(cp[2:], 16))
        for v in val.split():
            b_ = chr(int(v.split('<')[0][2:], 16))
            zvar[a_] = min(zvar.get(a_, a_), b_)

fold_log = Counter()
def trad(s, lang):
    return s2t.convert(s) if lang == 'zh' else jp2t.convert(s) if lang == 'ja' else s
def canon(s, lang):
    t = t2s.convert(trad(s, lang))
    return ''.join(min(c, zvar.get(c, c)) for c in t)

# ---------- zh ----------
def lbu(lang):
    return json.load(open(os.path.join(LBU, f'fe_{lang}.json'), encoding='utf-8'))['items']

xin = {}
for r in json.load(open(XINHUA, encoding='utf-8')):
    w = r['word']
    if HAN.match(w) and r.get('explanation'):
        xin.setdefault(w, r['explanation'].strip())

zh = defaultdict(dict)   # key -> info
for x in lbu('zh'):
    if x[1] not in ('chengyu', 'idiom') or not HAN.match(x[0]):
        continue
    k = canon(x[0], 'zh')
    simp = [y for y in x[6] if HAN.match(y)]
    d = zh[k]
    d.setdefault('form', x[0]); d.setdefault('display', x[0]); d['keys'] = sorted(set(d.get('keys', [])) | set(simp) | {x[0]})
    d.setdefault('en', x[4]); d['src'] = 'lbu'
    for y in simp:
        if y in xin and 'def' not in d:
            d['def'] = xin[y]
for w, e in xin.items():   # Xinhua idioms not in the LBU inventory (not counted there; recount covers them)
    k = canon(w, 'zh')
    d = zh[k]
    if 'form' not in d:
        d.update(form=s2t.convert(w), display=w, keys=sorted({w, s2t.convert(w)}), en='', src='xinhua')
    d.setdefault('def', e)

# ---------- ja ----------
jw = {}          # word -> (glosses, idiom-category?)
for l in gzip.open(JAWIKT, 'rt', encoding='utf-8'):
    r = json.loads(l)
    w = r.get('word', '')
    if r.get('lang_code') != 'ja' or not HAN.match(w):
        continue
    cats = [c if isinstance(c, str) else c.get('name', '') for c in r.get('categories', [])]
    idiom = any(c in ('四字熟語', '故事成語') or c.endswith('成句') for c in cats)
    gl = [g for s in r.get('senses', []) for g in s.get('glosses', [])[:1]]
    gl = [g for g in gl if g and not g.startswith('（') or g]
    old = jw.get(w)
    if old:
        jw[w] = (old[0] + gl, old[1] or idiom)
    else:
        jw[w] = (gl, idiom)

jm_en = {}
for w in json.load(open(JMDICT, encoding='utf-8'))['words']:
    yoji = any('yoji' in (s.get('misc') or []) for s in w.get('sense', []))
    for kj in w.get('kanji', []):
        if HAN.match(kj['text']):
            g = '; '.join(x['text'] for s in w['sense'][:2] for x in s['gloss'][:2] if x.get('lang', 'eng') == 'eng')
            jm_en.setdefault(kj['text'], (g, yoji))

ja = defaultdict(dict)
def add_ja(w, src, en=''):
    k = canon(w, 'ja')
    d = ja[k]
    d.setdefault('form', w); d.setdefault('display', w); d['keys'] = sorted(set(d.get('keys', [])) | {w})
    d.setdefault('src', src)
    if en and not d.get('en'):
        d['en'] = en
    if w in jw and jw[w][0] and 'def' not in d:
        d['def'] = ' / '.join(jw[w][0][:3])
for x in lbu('ja'):
    ex = x[7] if len(x) > 7 and isinstance(x[7], dict) else {}
    if x[1] == 'yojijukugo' and HAN.match(x[0]) and not ex.get('mined_n'):
        add_ja(x[0], 'lbu', x[4])
        if ex.get('def_ja') and 'def' not in ja[canon(x[0], 'ja')]:
            ja[canon(x[0], 'ja')]['def'] = ex['def_ja']
for w, (gl, idiom) in jw.items():
    if idiom:
        add_ja(w, 'jawikt', jm_en.get(w, ('', 0))[0])
for w, (g, yoji) in jm_en.items():
    if yoji:
        add_ja(w, 'jmdict', g)
for k, d in ja.items():
    if not d.get('en'):
        for f in d['keys']:
            if f in jm_en and jm_en[f][0]:
                d['en'] = jm_en[f][0]; break

# ---------- ko ----------
um = defaultdict(list)    # hanja -> [(hangul, pos, definition, category)]
FIELD = re.compile(r'(어휘|원어|품사|뜻풀이|범주): (.*?)(?=, (?:구성 단위|고유어 여부|원어·어종|원어|발음|품사|뜻풀이|문법|범주|용례|관련 어휘|전문 분야|어원|규범 정보|활용|다중 매체|지역|속담|관용구)|$)', re.S)
for f in URIMAL:
    for t in pq.read_table(f).column('text').to_pylist():
        if '원어: ' not in t:
            continue
        fd = dict(FIELD.findall(t.split('\n')[0]))
        h = (fd.get('원어') or '').strip()
        if not HAN.match(h):
            continue
        um[h].append((fd.get('어휘', '').replace('-', '').replace('^', ''), fd.get('품사', ''), fd.get('뜻풀이', '').strip(), fd.get('범주', '')))

def ko_def(h):
    """Fixed sense rule: South Korean standard senses only (drop 북한어, 옛말, 방언); nouns before other parts of speech;
    keep Urimalsaem order; join at most the first two senses."""
    rows = [r for r in um.get(h, []) if not any(b in r[3] for b in ('북한어', '옛말', '방언')) and r[2]]
    rows.sort(key=lambda r: r[1] != '명사')
    return rows

ko = defaultdict(dict)
saja = {}
for x in lbu('ko'):
    ex = x[7] if len(x) > 7 and isinstance(x[7], dict) else {}
    if ex.get('src') == 'sajaseongeo' and HAN.match(ex.get('hanja', '')):
        saja[ex['hanja']] = x[0]
def add_ko(h, hangul, src):
    k = canon(h, 'ko')
    d = ko[k]
    d.setdefault('form', h); d.setdefault('display', hangul); d['keys'] = sorted(set(d.get('keys', [])) | {hangul})
    d.setdefault('src', src)
    rows = ko_def(h)
    if rows and 'def' not in d:
        d['def'] = ' / '.join(r[2] for r in rows[:2])
for h, hg in saja.items():
    add_ko(h, hg, 'sajaseongeo')
idiom_keys_other = set(zh) | set(ja)
for h, rows in um.items():
    k = canon(h, 'ko')
    if k in idiom_keys_other and k not in ko and ko_def(h):
        add_ko(h, ko_def(h)[0][0], 'urimalsaem')

# ---------- funnel ----------
langs = {'zh': zh, 'ja': ja, 'ko': ko}
keys = set(zh) | set(ja) | set(ko)
rows, defs = [], []
fun = Counter()
for k in sorted(keys):
    have = [l for l in ('zh', 'ja', 'ko') if k in langs[l]]
    if len(have) < 2:
        continue
    # a Korean row found only through Urimalsaem (no idiom mark in Korean) counts as shared only with a marked partner
    marked = [l for l in have if not (l == 'ko' and langs[l][k]['src'] == 'urimalsaem')]
    if len(marked) < 1:
        continue
    fun['shared_ge2'] += 1
    if len(have) == 3:
        fun['shared_3'] += 1
    for a, b in (('zh', 'ja'), ('zh', 'ko'), ('ja', 'ko')):
        if a in have and b in have:
            fun[f'pair_{a}{b}'] += 1
            if langs[a][k].get('def') and langs[b][k].get('def'):
                fun[f'pair_{a}{b}_nativedefs'] += 1
            if langs[a][k].get('en') and langs[b][k].get('en'):
                fun[f'pair_{a}{b}_endefs'] += 1
    tr = {l: trad(langs[l][k]['form'], l) for l in have}
    diff = sorted({(tr[a][i], tr[b][i]) for a in have for b in have if a < b for i in range(4) if tr[a][i] != tr[b][i]})
    for a_, b_ in diff:
        fold_log[(a_, b_, '+'.join(have))] += 1
    row = {'key': k, 'n_langs': len(have), 'langs': '+'.join(have), 'fold_diff': ' '.join(x + y for x, y in diff)}
    for l in ('zh', 'ja', 'ko'):
        d = langs[l].get(k, {})
        row[f'{l}_form'] = d.get('form', ''); row[f'{l}_display'] = d.get('display', '')
        row[f'{l}_src'] = d.get('src', ''); row[f'{l}_keys'] = '|'.join(d.get('keys', []))
        row[f'{l}_def'] = int(bool(d.get('def'))); row[f'{l}_en'] = int(bool(d.get('en')))
        if d:
            defs.append({'key': k, 'lang': l, 'form': d.get('form', ''), 'def': d.get('def', ''), 'en': d.get('en', '')})
    rows.append(row)

fun['zh_idioms'], fun['ja_idioms'], fun['ko_idioms'] = len(zh), len(ja), len(ko)
fun['ko_via_urimalsaem_only'] = sum(1 for r in rows if r['ko_src'] == 'urimalsaem')
fun['rows_fold_diff'] = sum(1 for r in rows if r['fold_diff'])
# every idiom in every inventory (single-language ones too), for the shared vs language-only survival comparison
with open(os.path.join(DATA, 'all_keys.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'lang', 'form', 'display', 'src', 'keys', 'shared'])
    shared = {r['key'] for r in rows}
    for l in ('zh', 'ja', 'ko'):
        for k, d in sorted(langs[l].items()):
            w.writerow([k, l, d.get('form', ''), d.get('display', ''), d.get('src', ''), '|'.join(d.get('keys', [])),
                        int(k in shared)])
with open(os.path.join(DATA, 'aligned.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(os.path.join(DATA, 'defs.jsonl'), 'w', encoding='utf-8') as f:
    for d in defs:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')
with open(os.path.join(DATA, 'fold_log.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['from', 'to', 'lang', 'n'])
    for (a, b, l), n in fold_log.most_common():
        w.writerow([a, b, l, n])
json.dump(dict(fun), open(os.path.join(DATA, 'funnel.json'), 'w'), indent=1)
print(json.dumps(dict(fun), indent=1))
