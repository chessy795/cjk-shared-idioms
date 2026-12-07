"""Step 2. Count every aligned idiom form in native spoken corpora, per video, and in written news.

Corpora (text is read locally and never written out; only counts leave this script):
  zh   Mandarin YouTube manual captions (YODAS zh000 + human captions + burned-in subtitle OCR)  -> 'zh_yt'
  zh   Emilia ZH in-the-wild speech, Whisper transcripts; unit = speaker id                     -> 'zh_emilia'
  yue  Cantonese YouTube ASR (one pooled pseudo-video) + burned-in Hong Kong subtitle OCR         -> 'yue_yt'
  ja   Japanese YouTube manual captions (YODAS ja000/ja100 + captions + OCR)                    -> 'ja_yt'
  ko   Korean YouTube manual captions (YODAS ko000/ko100 + captions + OCR)                      -> 'ko_yt'
  written: Leipzig news sentences (zh, ja, ko)                                                  -> '<lang>_news'
Surface forms per key: Chinese corpora get simplified + traditional spellings of every language's form of the key;
Japanese gets the ja form plus shinjitai renderings of the other forms; Korean gets the Hangul reading (keys with a
Korean entry only), matched at a word start (preceded by start, space or punctuation) to cut homophone hits inside
longer words. A line containing a meta-linguistic word (成语, 四字熟語, 사자성어, ...) marks its video as a possible
idiom-explainer video (flag kept per video, so survival can be computed with and without them).

Output: data/counts/<corpus>.json {units: {vid: n}, hits: {vid: {key: n}}, meta: {vid: n_meta_lines}}
Run: python -I -X utf8 scripts/02_count.py [corpus ...]
"""
import csv, glob, json, os, re, sys, time
from collections import defaultdict
import opencc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'counts')
os.makedirs(OUT, exist_ok=True)
BULK = 'inputs/bulk'
WRIT = 'inputs/written'
t2s, s2t, s2hk = opencc.OpenCC('t2s'), opencc.OpenCC('s2t'), opencc.OpenCC('s2hk')
_jpv = os.path.join(os.path.dirname(opencc.__file__), 'dictionary', 'JPVariants.txt')
t2jp = {}
for l in open(_jpv, encoding='utf-8'):
    t, j = l.rstrip('\n').split('\t')[:2]
    if len(t) == 1 and len(j.split()[0]) == 1:
        t2jp.setdefault(t, j.split()[0])

# all idioms of all three inventories (data/all_keys.csv), grouped by canonical key
bykey = defaultdict(dict)
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'all_keys.csv'), encoding='utf-8')):
    bykey[r['key']][r['lang']] = r
han_forms = defaultdict(set)    # Chinese-script form -> keys
ja_forms = defaultdict(set)
ko_forms = defaultdict(set)
for k, by in bykey.items():
    base = {by[l]['form'] for l in by if by[l]['form']} | {k}
    for f in list(base):
        for g in {f, t2s.convert(f), s2t.convert(f), s2hk.convert(t2s.convert(f))}:
            han_forms[g].add(k)
    if 'ja' in by:
        for f in [by['ja']['form']] + by['ja']['keys'].split('|'):
            if len(f) == 4:
                ja_forms[f].add(k)
    for f in base:
        tr = s2t.convert(f)
        ja_forms[''.join(t2jp.get(c, c) for c in tr)].add(k)
        ja_forms[tr].add(k)
    if 'ko' in by and by['ko']['display']:
        ko_forms[by['ko']['display']].add(k)

META = {
    'zh': re.compile(r'成语|成語|四字词|四字詞|俗语|俗語|歇后语|歇後語|典故|HSK|汉语水平|漢語水平|中文课|中文課'),
    'yue': re.compile(r'成語|成语|四字詞|俗語|典故'),
    'ja': re.compile(r'四字熟語|故事成語|ことわざ|慣用句|漢検|漢字検定'),
    'ko': re.compile(r'사자성어|고사성어|한자성어|속담|한자능력|한자 공부'),
}
UNIT = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\uac00-\ud7a3]')
KO_START = re.compile(r'(?:^|(?<=[\s.,!?"\'“”‘’()\[\]…·~-]))([\uac00-\ud7a3]{4})')


def scan(files, lang, forms, out_name, vid_col=0, text_col=2, pooled_vid=None):
    units, hits, meta = defaultdict(int), defaultdict(lambda: defaultdict(int)), defaultdict(int)
    mre = META.get(lang)
    t0, n = time.time(), 0
    for path in files:
        for line in open(path, encoding='utf-8', errors='replace'):
            p = line.rstrip('\n').split('\t')
            if len(p) <= text_col:
                continue
            text = p[text_col]
            vid = pooled_vid or p[vid_col] or '_pooled'
            u = len(UNIT.findall(text))
            if not u:
                continue
            units[vid] += u; n += 1
            if mre and mre.search(text):
                meta[vid] += 1
            if lang == 'ko':
                for m in KO_START.finditer(text):
                    for k in forms.get(m.group(1), ()):
                        hits[vid][k] += 1
            else:
                for i in range(len(text) - 3):
                    ks = forms.get(text[i:i + 4])
                    if ks:
                        for k in ks:
                            hits[vid][k] += 1
            if n % 2_000_000 == 0:
                print(f'  {out_name}: {n/1e6:.0f}M lines {time.time()-t0:.0f}s', flush=True)
    res = {'units': dict(units), 'hits': {v: dict(h) for v, h in hits.items()}, 'meta': dict(meta),
           'files': [os.path.basename(f) for f in files]}
    json.dump(res, open(os.path.join(OUT, f'{out_name}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{out_name}: {n} lines, {sum(units.values())/1e6:.1f}M units, {len(units)} videos, '
          f'{sum(1 for v in meta)} meta videos, {time.time()-t0:.0f}s', flush=True)


def leipzig(lang):
    fs = sorted(glob.glob(f'{WRIT}/{lang}/**/*sentences.txt', recursive=True))
    return fs


JOBS = {
    'zh_yt': lambda: scan([f'{BULK}/zh/{s}.tsv' for s in ('yodas', 'captions', 'ocr')], 'zh', han_forms, 'zh_yt'),
    'yue_yt': lambda: scan([f'{BULK}/yue/{s}.tsv' for s in ('yt_asr', 'ocr', 'captions')], 'yue', han_forms, 'yue_yt'),
    'yue_forum': lambda: scan([f'{BULK}/yue/lihkg.tsv'], 'yue', han_forms, 'yue_forum', pooled_vid='lihkg'),
    'ja_yt': lambda: scan([f'{BULK}/ja/{s}.tsv' for s in ('yodas', 'captions', 'ocr')], 'ja', ja_forms, 'ja_yt'),
    'ko_yt': lambda: scan([f'{BULK}/ko/{s}.tsv' for s in ('yodas', 'captions', 'ocr')], 'ko', ko_forms, 'ko_yt'),
    'zh_news': lambda: scan(leipzig('zh'), 'zh', han_forms, 'zh_news', text_col=1, pooled_vid='news'),
    'ja_news': lambda: scan(leipzig('ja'), 'ja', ja_forms, 'ja_news', text_col=1, pooled_vid='news'),
    'ko_news': lambda: scan(leipzig('ko'), 'ko', ko_forms, 'ko_news', text_col=1, pooled_vid='news'),
    'zh_emilia': lambda: scan([f'{BULK}/zh_emilia/emilia.tsv'], 'zh', han_forms, 'zh_emilia'),
}

if __name__ == '__main__':
    for j in (sys.argv[1:] or list(JOBS)):
        if j in JOBS:
            JOBS[j]()
