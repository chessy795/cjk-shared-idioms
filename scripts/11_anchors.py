"""Step 11. Human anchor: the expert notes on shared four-character idioms in the Trilateral Common Vocabulary
Dictionary (TCS, 2018, Coffee Break 4, pp. 206-208). Each note is coded here by hand into an expected direction per
language pair (same / differs, polarity differs). The codes paraphrase the book; no book text is stored.
Compared with both judge families and the consensus label. Output: results/anchors.json
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THREE = {'SAME': 'S', 'NARROWER': 'O', 'BROADER': 'O', 'SHIFTED': 'D', 'OPPOSITE': 'D', 'UNRELATED': 'D'}
# key (simplified canonical), pair, expected: 'S' same, 'OD' differs (overlap or different), 'O' extra sense on one side;
# pol: True when the book says evaluative colouring differs
TCS = [
    ('他山之石', 'zh-ja', 'OD', False, 'zh: help from others; ja/ko: even bad conduct of others teaches'),
    ('他山之石', 'zh-ko', 'OD', False, 'as above'),
    ('他山之石', 'ja-ko', 'S', False, 'ja and ko share the reading'),
    ('朝三暮四', 'zh-ja', 'OD', False, 'zh: fickle; ja/ko: blind to a difference that does not matter, trickery'),
    ('朝三暮四', 'zh-ko', 'OD', False, 'as above'),
    ('朝三暮四', 'ja-ko', 'O', False, 'ja adds an unstable-life sense'),
    ('临机应变', 'zh-ja', 'S', False, 'same in all three'),
    ('临机应变', 'zh-ko', 'O', False, 'ko adds a stopgap-to-dodge-a-crisis sense'),
    ('临机应变', 'ja-ko', 'O', False, 'as above'),
    ('左顾右眄', 'zh-ja', 'S', True, 'same picture; zh positive, ja/ko negative (hesitation)'),
    ('左顾右眄', 'zh-ko', 'S', True, 'as above'),
    ('八方美人', 'ja-ko', 'S', True, 'ja negative (everyone-pleaser), ko mostly positive (all-round talent)'),
]
rows = {(r['key'], r['pair']): r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'drift_items.csv'), encoding='utf-8'))}
out, agree = [], {'haiku': 0, 'gemini': 0, 'consensus': 0, 'n': 0, 'n_gemini': 0, 'n_consensus': 0,
                  'haiku_rubric': 0, 'gemini_rubric': 0}


def match(exp, lab3):
    return lab3 == exp if exp in ('S', 'O') else lab3 in ('O', 'D')


def match_rubric(exp, pol, lab3, jpol):
    """The rubric folds 'judged good in one, bad in the other' into OPPOSITE (D), and also asks for a polarity tag.
    A cell where the book reports a difference in evaluative colouring counts as matched when the judge flags it
    either way (D, or polarity 'differs')."""
    if pol:
        return lab3 == 'D' or jpol == 'differs' or lab3 == exp
    return match(exp, lab3)


for k, p, exp, pol, note in TCS:
    r = rows.get((k, p))
    e = {'key': k, 'pair': p, 'tcs_expected': exp, 'tcs_polarity_differs': pol, 'tcs_note': note}
    if r is None:
        e['status'] = 'not judged (no native definition on one side or not aligned)'
        out.append(e); continue
    h3 = THREE[r['haiku']]; g3 = THREE[r['gemini']] if r['gemini'] else None
    e.update({'haiku': r['haiku'], 'haiku_polarity': r['haiku_polarity'], 'gemini': r['gemini'], 'gemini_polarity': r['gemini_polarity'],
              'consensus': r['final3'], 'haiku_matches': match(exp, h3), 'gemini_matches': match(exp, g3) if g3 else None,
              'consensus_matches': match(exp, r['final3']) if r['final3'] != 'disputed' else None})
    e['haiku_matches_rubric'] = match_rubric(exp, pol, h3, r['haiku_polarity'])
    e['gemini_matches_rubric'] = match_rubric(exp, pol, g3, r['gemini_polarity']) if g3 else None
    agree['haiku_rubric'] += e['haiku_matches_rubric']; agree['gemini_rubric'] += bool(e['gemini_matches_rubric'])
    agree['n'] += 1; agree['haiku'] += e['haiku_matches']
    if g3:
        agree['n_gemini'] += 1; agree['gemini'] += e['gemini_matches']
    if e['consensus_matches'] is not None:
        agree['n_consensus'] += 1; agree['consensus'] += e['consensus_matches']
    out.append(e)
json.dump({'summary': agree, 'items': out}, open(os.path.join(ROOT, 'results', 'anchors.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps({'summary': agree, 'items': out}, indent=1, ensure_ascii=False))
