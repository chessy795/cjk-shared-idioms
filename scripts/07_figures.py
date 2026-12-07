"""Step 7. Figures for the draft (PNG, 200 dpi) from results/*.json. Run after steps 3, 5 and 6."""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda n: json.load(open(os.path.join(ROOT, 'results', n), encoding='utf-8'))
FIG = os.path.join(ROOT, 'paper', 'fig'); os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
COL = {'zh_emilia': '#c0392b', 'zh_yt': '#e67e22', 'yue_yt': '#8e44ad', 'ja_yt': '#2471a3', 'ko_yt': '#17a589'}
NAME = {'zh_emilia': 'Mandarin (Emilia speech)', 'zh_yt': 'Mandarin (YouTube captions)', 'yue_yt': 'Cantonese (YouTube)',
        'ja_yt': 'Japanese (YouTube captions)', 'ko_yt': 'Korean (YouTube captions)'}

# Fig 1: coverage curves (alive share of each language's own inventory vs corpus size)
ex = R('survival_extra.json')
fig, ax = plt.subplots(figsize=(5.2, 3.3))
for c, pts in ex['curves'].items():
    if len(pts) < 2:
        continue
    ax.plot([p['units'] / 1e6 for p in pts], [100 * p['alive_share'] for p in pts], 'o-', ms=3, color=COL[c], label=NAME[c])
ax.set_xscale('log'); ax.set_xlabel('Corpus size (million characters / syllables)'); ax.set_ylabel('Inventory alive (%), 3+ videos')
ax.annotate('Cantonese stops at 2 M:\nonly 3.0 M units carry video ids', xy=(2, 0.4), xytext=(1.0, 11), fontsize=6.5, color=COL['yue_yt'], arrowprops=dict(arrowstyle='->', color=COL['yue_yt'], lw=0.6))
ax.legend(frameon=False, fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig1_curves.png'), dpi=200); plt.close(fig)

# Fig 2: the trilateral idioms at matched sizes (4.5 M, 2x = 9 M, 4x = 18 M units)
tm = ex['trilateral_matched']
fig, ax = plt.subplots(figsize=(5.6, 3.0))
order = ['zh_yt', 'zh_emilia', 'ko_yt', 'ja_yt']
SZ = [(4.5e6, 0.35, '4.5 M units'), (9e6, 0.65, '9 M (2x)'), (18e6, 1.0, '18 M (4x)')]
w = 0.26
for j, (size, alpha, lab) in enumerate(SZ):
    for i, c in enumerate(order):
        p = [q for q in tm['by_corpus'].get(c, []) if q['units'] == size]
        x = i + (j - 1) * w
        if p:
            ax.bar(x, 100 * p[0]['alive_share'], w, yerr=100 * 1.96 * p[0]['alive_sd'], color=COL[c], alpha=alpha, capsize=2)
        else:
            ax.text(x, 1, 'n/a', ha='center', fontsize=6, rotation=90, color='#7f8c8d')
    ax.bar(0, 0, 0, color='#7f8c8d', alpha=alpha, label=lab)
ax.axhline(100 * [q for q in tm['by_corpus']['zh_yt'] if q['units'] == 4.5e6][0]['alive_share'], color=COL['zh_yt'], lw=0.6, ls='--')
ax.set_xticks(range(len(order))); ax.set_xticklabels([NAME[c].replace(' (', '\n(') for c in order], fontsize=7)
ax.set_ylabel(f"Alive (%) of the {tm['n']} trilateral idioms"); ax.legend(frameon=False, fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig2_trilateral.png'), dpi=200); plt.close(fig)

# Fig 3: three-way drift labels per language pair, items both families judged: Haiku, Gemini, consensus
import csv
from collections import Counter
dr = R('drift.json')
THREE = {'SAME': 'S', 'NARROWER': 'O', 'BROADER': 'O', 'SHIFTED': 'D', 'OPPOSITE': 'D', 'UNRELATED': 'D'}
items = [r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'drift_items.csv'), encoding='utf-8')) if r['gemini']]
pairs = list(dr['haiku_distribution'])
CATS = [('S', 'same', '#d5d8dc'), ('O', 'overlap', '#f5b041'), ('D', 'different', '#c0392b'), ('disputed', 'families disagree', '#ffffff')]
fig, ax = plt.subplots(figsize=(5.6, 3.2))
yt, yl, y = [], [], 0
for p in pairs:
    rr = [r for r in items if r['pair'] == p]
    for who in ('Haiku', 'Gemini', 'consensus'):
        c = Counter(THREE[r['haiku']] if who == 'Haiku' else THREE[r['gemini']] if who == 'Gemini' else r['final3'] for r in rr)
        left = 0
        for k, lab, col in CATS:
            v = 100 * c.get(k, 0) / max(1, len(rr))
            ax.barh(y, v, left=left, color=col, edgecolor='#7f8c8d', linewidth=0.4, label=lab if y == 0 else None); left += v
        yt.append(y); yl.append(f"{p} {who}" + (f" (n={len(rr)})" if who == 'Haiku' else '')); y += 1
    y += 0.6
ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=7); ax.invert_yaxis()
ax.set_xlabel('Share of shared idioms (%)'); ax.legend(ncol=4, frameon=False, fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.18))
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig3_drift.png'), dpi=200); plt.close(fig)

# Fig 4: drift label by spoken status, consensus rows plus a disputed row; shading = share within each column,
# on one scale for all panels
import numpy as np
surv = {(r['key'], r['lang']): r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'survival_items.csv'), encoding='utf-8'))}
SP = {'zh': 'zh_emilia', 'ja': 'ja_yt', 'ko': 'ko_yt'}
allrows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'drift_items.csv'), encoding='utf-8')))
fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.7), sharey=True)
rows_, cols = ['S', 'O', 'D', 'disputed'], ['both', 'one', 'neither']
for ax, p in zip(axs, pairs):
    a_, b_ = p.split('-')
    m = Counter()
    for r in allrows:
        if r['pair'] != p:
            continue
        al = (surv[(r['key'], a_)][f'{SP[a_]}_alive'] == '1', surv[(r['key'], b_)][f'{SP[b_]}_alive'] == '1')
        m[(r['final3'], 'both' if all(al) else 'one' if any(al) else 'neither')] += 1
    a = np.array([[m[(r, c)] for c in cols] for r in rows_])
    share = a / np.maximum(1, a.sum(axis=0))
    ax.imshow(share, cmap='Greys', vmin=0, vmax=1, aspect='auto')
    for i in range(4):
        for j in range(3):
            ax.text(j, i, a[i, j], ha='center', va='center', color='white' if share[i, j] > 0.5 else 'black', fontsize=8)
    ax.set_xticks(range(3)); ax.set_xticklabels(['spoken\nin both', 'in one', 'neither'], fontsize=7)
    ax.set_yticks(range(4)); ax.set_yticklabels(['same', 'overlap', 'different', 'disputed'], fontsize=7); ax.set_title(p, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig4_risk.png'), dpi=200); plt.close(fig)
print('figures written to', FIG)
