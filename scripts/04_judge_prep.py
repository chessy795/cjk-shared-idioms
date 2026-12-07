"""Step 4. Build blinded judge batches for semantic drift between native dictionary definitions.

Item types (judges see none of this; the key file maps item ids back):
  main     every aligned key with native definitions in both languages of a pair (zh-ja, zh-ko, ja-ko), A/B order
           fixed as zh < ja < ko
  swap     a seeded 20% sample of main items shown in B/A order (position-bias check; NARROWER <-> BROADER on mapping)
  mispair  negative controls: language-B definition taken from a different, randomly chosen key (expect UNRELATED or
           SHIFTED); 30 per language pair
Outputs: judge/items_all.jsonl (blind: id, form, lang_a, def_a, lang_b, def_b), judge/key.json (private mapping),
judge/batches/batch_NN.tsv (blind, 250 items each), judge/RUBRIC.md
"""
import hashlib, json, os, random
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = os.path.join(ROOT, 'judge'); os.makedirs(os.path.join(J, 'batches'), exist_ok=True)
SEED = 'cjk_idioms_judge_v1'
LN = {'zh': 'Chinese (Mandarin)', 'ja': 'Japanese', 'ko': 'Korean'}

defs = defaultdict(dict)
for l in open(os.path.join(ROOT, 'data', 'defs.jsonl'), encoding='utf-8'):
    r = json.loads(l)
    if r['def']:
        defs[r['key']][r['lang']] = r
hid = lambda *a: hashlib.sha1('|'.join((SEED,) + a).encode()).hexdigest()[:10]

items, key = [], {}
pairs = [('zh', 'ja'), ('zh', 'ko'), ('ja', 'ko')]
for a, b in pairs:
    ks = sorted(k for k in defs if a in defs[k] and b in defs[k])
    rnd = random.Random(f'{SEED}|{a}{b}')
    for k in ks:
        i = 'i' + hid('main', k, a, b)
        items.append({'id': i, 'form': defs[k][a]['form'], 'lang_a': LN[a], 'def_a': defs[k][a]['def'], 'lang_b': LN[b], 'def_b': defs[k][b]['def']})
        key[i] = {'type': 'main', 'key': k, 'a': a, 'b': b}
        if rnd.random() < 0.2:
            j = 'i' + hid('swap', k, a, b)
            items.append({'id': j, 'form': defs[k][b]['form'], 'lang_a': LN[b], 'def_a': defs[k][b]['def'], 'lang_b': LN[a], 'def_b': defs[k][a]['def']})
            key[j] = {'type': 'swap', 'key': k, 'a': b, 'b': a, 'pair_of': i}
    for k in rnd.sample(ks, 30):
        other = rnd.choice([x for x in ks if x != k])
        i = 'i' + hid('mis', k, a, b)
        items.append({'id': i, 'form': defs[k][a]['form'], 'lang_a': LN[a], 'def_a': defs[k][a]['def'], 'lang_b': LN[b], 'def_b': defs[other][b]['def']})
        key[i] = {'type': 'mispair', 'key': k, 'a': a, 'b': b, 'other': other}

random.Random(SEED).shuffle(items)
with open(os.path.join(J, 'items_all.jsonl'), 'w', encoding='utf-8') as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + '\n')
json.dump(key, open(os.path.join(J, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
clean = lambda s: s.replace('\t', ' ').replace('\n', ' ')
B = 250
for n in range(0, len(items), B):
    with open(os.path.join(J, 'batches', f'batch_{n // B:02d}.tsv'), 'w', encoding='utf-8') as f:
        f.write('id\tform\tlang_a\tdef_a\tlang_b\tdef_b\n')
        for it in items[n:n + B]:
            f.write('\t'.join(clean(it[c]) for c in ('id', 'form', 'lang_a', 'def_a', 'lang_b', 'def_b')) + '\n')
from collections import Counter
print(len(items), Counter(v['type'] for v in key.values()), Counter(f"{v['a']}{v['b']}" for v in key.values() if v['type'] == 'main'))

# ---------- Gemini batches: stratified random sample first (g_00..g_07), then every remaining item (g_08..) ----------
G = os.path.join(J, 'gemini'); os.makedirs(G, exist_ok=True)
byid = {it['id']: it for it in items}
rnd = random.Random('gemini_sample_v1')
sel = []
for p, q in {'zhja': 150, 'zhko': 300, 'jako': 150}.items():
    m = sorted(i for i, v in key.items() if v['type'] == 'main' and v['a'] + v['b'] == p)
    sel += rnd.sample(m, q)
s = set(sel)
sel += [i for i, v in key.items() if v['type'] == 'swap' and v['pair_of'] in s]
sel += [i for i, v in key.items() if v['type'] == 'mispair']
rnd.shuffle(sel)
json.dump(sel, open(os.path.join(G, 'sample_ids.json'), 'w'))
rest = [it['id'] for it in items if it['id'] not in set(sel)]
def dump(ids, start):
    for n in range(0, len(ids), 100):
        with open(os.path.join(G, f'g_{start + n // 100:02d}.tsv'), 'w', encoding='utf-8') as f:
            f.write('id\tform\tlang_a\tdef_a\tlang_b\tdef_b\n')
            for i in ids[n:n + 100]:
                f.write('\t'.join(clean(byid[i][c]) for c in ('id', 'form', 'lang_a', 'def_a', 'lang_b', 'def_b')) + '\n')
dump(sel, 0); dump(rest, 8)
print('gemini sample', len(sel), 'rest', len(rest))
