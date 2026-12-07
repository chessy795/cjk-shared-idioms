"""Step 12. Build the public release folder release/ from the working tree.

- Xinhua (zh) definition text is withheld until its licence is confirmed: zh definition strings are blanked in
  defs.jsonl, items_all.jsonl, the Haiku batches and the Gemini batches. Ids, forms and language codes stay, and the
  text can be rebuilt from the public chinese-xinhua idiom.json with scripts/01_align.py and 04_judge_prep.py.
- Emilia-derived columns (zh_emilia_*) move from survival_items.csv to survival_items_emilia.csv (CC BY-NC 4.0).
- private/, ext/, review/ and STATUS.md (local working notes) are never copied. The user folder is cut from script paths.
  A final scan checks that no private caption line, Xinhua definition or user-folder path appears in any released file.
Run: python -I -X utf8 scripts/12_make_release.py
"""
import csv, glob, json, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, 'release')
if os.path.exists(REL):
    shutil.rmtree(REL)
os.makedirs(REL)
ZH = 'Chinese (Mandarin)'
HOME = os.path.expanduser('~').replace(os.sep, '/')
USER = os.path.basename(HOME)


def cp(rel):
    src = os.path.join(ROOT, rel); dst = os.path.join(REL, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.isdir(src):
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)


for rel in ['README.md', 'LICENSE', 'LICENSE-DATA.md', 'paper', 'scripts', 'results',
            'judge/RUBRIC.md', 'judge/key.json', 'judge/gemini/sample_ids.json',
            'data/aligned.csv', 'data/all_keys.csv', 'data/fold_log.csv', 'data/funnel.json', 'data/drift_items.csv']:
    cp(rel)
cp('data/counts')
for f in glob.glob(os.path.join(ROOT, 'judge', 'haiku', 'out_*.tsv')) + glob.glob(os.path.join(ROOT, 'judge', 'gemini', 'out_*.tsv')):
    cp(os.path.relpath(f, ROOT))

# definitions without Xinhua text
n_blank = 0
with open(os.path.join(REL, 'data', 'defs.jsonl'), 'w', encoding='utf-8') as out:
    for l in open(os.path.join(ROOT, 'data', 'defs.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        if r['lang'] == 'zh' and r.get('def'):
            r['def'] = ''; r['def_withheld'] = 'xinhua'; n_blank += 1
        out.write(json.dumps(r, ensure_ascii=False) + '\n')

os.makedirs(os.path.join(REL, 'judge', 'batches'), exist_ok=True)
with open(os.path.join(REL, 'judge', 'items_all.jsonl'), 'w', encoding='utf-8') as out:
    for l in open(os.path.join(ROOT, 'judge', 'items_all.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        for side in ('a', 'b'):
            if r[f'lang_{side}'] == ZH:
                r[f'def_{side}'] = '[withheld: Xinhua]'
        out.write(json.dumps(r, ensure_ascii=False) + '\n')
for f in glob.glob(os.path.join(ROOT, 'judge', 'batches', '*.tsv')) + glob.glob(os.path.join(ROOT, 'judge', 'gemini', 'g_*.tsv')):
    rows = [l.rstrip('\n').split('\t') for l in open(f, encoding='utf-8')]
    for r in rows[1:]:
        if r[2] == ZH: r[3] = '[withheld: Xinhua]'
        if r[4] == ZH: r[5] = '[withheld: Xinhua]'
    dst = os.path.join(REL, os.path.relpath(f, ROOT)); os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w', encoding='utf-8') as o:
        o.write('\n'.join('\t'.join(r) for r in rows) + '\n')

# survival table split by licence
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'survival_items.csv'), encoding='utf-8')))
base = ['key', 'lang', 'form', 'display', 'src', 'shared', 'ko_homophone']
em = [c for c in rows[0] if c.startswith('zh_emilia_')]
rest = [c for c in rows[0] if c not in em]
for name, cols in (('survival_items.csv', rest), ('survival_items_emilia.csv', base + em)):
    with open(os.path.join(REL, 'data', name), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader()
        w.writerows(r for r in rows if name == 'survival_items.csv' or r['lang'] == 'zh')

# local input paths in scripts: drop the user folder (inputs are named at the top of each script)
for f in glob.glob(os.path.join(REL, 'scripts', '*.py')):
    t = open(f, encoding='utf-8').read()
    t2 = t.replace(HOME + '/claude/', 'LOCAL/')
    if t2 != t:
        open(f, 'w', encoding='utf-8').write(t2)

# leak scan: no private caption line and no Xinhua definition may appear in any released text file
lines = set()
for f in glob.glob(os.path.join(ROOT, 'private', 'conc_*.jsonl')):
    for l in open(f, encoding='utf-8'):
        t = json.loads(l)['line'].strip()
        if len(t) >= 12:
            lines.add(t)
xin = {json.loads(l)['def'] for l in open(os.path.join(ROOT, 'data', 'defs.jsonl'), encoding='utf-8')
       if json.loads(l)['lang'] == 'zh' and len(json.loads(l)['def'] or '') >= 12}
leaks = []
for dp_, _, fs in os.walk(REL):
    for fn in fs:
        if fn.endswith(('.png', '.pdf')):
            continue
        txt = open(os.path.join(dp_, fn), encoding='utf-8', errors='ignore').read()
        if any(t in txt for t in lines) or any(x in txt for x in xin) or USER in txt:
            leaks.append(os.path.relpath(os.path.join(dp_, fn), REL))
print('zh definitions blanked:', n_blank)
print('leak scan:', 'clean' if not leaks else leaks)
if leaks:
    raise SystemExit('release contains private or withheld text')
