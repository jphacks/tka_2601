# 19 機種を「どの取り付けが向くか」で分類して、表にする。出どころ: intercoms.json（キー位置は推定 ±10 mm）、research/verify_voice_answer.md（音声応答）。
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = '/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc'
fm.fontManager.addfont(FONT)
plt.rcParams['font.family'] = fm.FontProperties(fname=FONT).get_name()
d = json.load(open(os.path.join(HERE, 'intercoms.json')))

VOICE = {'vlmwd505': '○ 本文で確認', 'vlme30': '○ 抜粋のみ', 'vlmwd302': '○ 抜粋のみ', 'vlme50': '○ 抜粋のみ', 'vlmwh705': '○ 抜粋のみ'}
HANDSET = {'vsmge20', 'vlwd623', 'ws2wd', 'wl1me'}
TOUCH = {'vlx70', 'wk2me', 'gbm2m7'}
SHORT = {'vlme30': 'Panasonic VL-ME30', 'vlmwd302': 'Panasonic VL-MWD302', 'vlmwd505': 'Panasonic VL-MWD505', 'vlx70': 'Panasonic VL-X70AHF',
         'vlme50': 'Panasonic VL-ME50', 'vlmwh705': 'Panasonic VL-MWH705', 'js1me': 'Aiphone JS-1ME-T', 'jl1m': 'Aiphone JL-1M-T',
         'jq1me': 'Aiphone JQ-1ME-T', 'ws2med': 'Aiphone WS-2MED-T', 'wk2me': 'Aiphone WK-2ME-T', 'vsmge20': 'Panasonic VS-MGE20（子機）',
         'vlwd623': 'Panasonic VL-WD623（子機）', 'ws2wd': 'Aiphone WS-2WD（子機）', 'wl1me': 'Aiphone WL-1ME（子機）', 'dearis': 'Aiphone dearis',
         'gbm2mka': 'Aiphone GBM-2MKA', 'gbm2ms': 'Aiphone GBM-2MS', 'gbm2m7': 'Aiphone GBM-2M7'}
rows = []
for k, m in d.items():
    W, H = m['W'], m['H']
    ks = [b for b in m['buttons'] if b['role'] in ('talk', 'end')]
    lo = min(H / 2 + b['cy'] - b['h'] / 2 for b in ks)
    hi = max(H / 2 + b['cy'] + b['h'] / 2 for b in ks)
    near = []
    for b in ks:
        l, r = W / 2 + b['cx'] - b['w'] / 2, W / 2 + b['cx'] + b['w'] / 2
        near.append(min(l, W - r) if min(l, W - r) >= 0 else 0)
    far = max(max(W / 2 + b['cx'] + b['w'] / 2, 0) for b in ks)
    if k in HANDSET:
        cls, mount = 'B', '置き台（充電台に載せて使う）'
    elif k in VOICE:
        cls, mount = 'A', '音声応答。だめなら帯'
    elif k in TOUCH:
        cls, mount = 'E', '帯＋導電の先'
    else:
        cls, mount = 'C', '帯'
    rows.append([SHORT[k], '%g' % W, '%d' % len(ks) if len(ks) > 1 else '1', '%d〜%d' % (round(lo), round(hi)), VOICE.get(k, '未確認／なし'), mount, cls, '%g' % W])
rows.sort(key=lambda r: ({'A': 0, 'C': 1, 'E': 2, 'B': 3}[r[6]], float(r[1])))
hdr = ['機種', '幅 mm', '押すキー数', 'キーの高さ（下端から mm）', '音声応答', '向く取り付け']
colors = {'A': '#d9ead3', 'C': '#fff2cc', 'E': '#fce5cd', 'B': '#d9e2f3'}
fig, ax = plt.subplots(figsize=(15, 9.2))
ax.axis('off')
cell = [r[:6] for r in rows]
tb = ax.table(cellText=cell, colLabels=hdr, loc='center', cellLoc='left', colWidths=[0.24, 0.07, 0.09, 0.2, 0.13, 0.27])
tb.auto_set_font_size(False)
tb.set_fontsize(12)
tb.scale(1, 1.75)
for (i, j), c in tb.get_celld().items():
    c.set_edgecolor('#bbbbbb')
    if i == 0:
        c.set_facecolor('#333333'); c.get_text().set_color('white'); c.get_text().set_weight('bold')
    else:
        c.set_facecolor(colors[rows[i - 1][6]])
ax.set_title('19 機種を、向く取り付けで分ける（緑＝音声応答 / 黄＝帯 / 橙＝帯＋導電の先 / 青＝置き台）', fontsize=14, pad=8)
fig.text(0.5, 0.02, '壁掛け 15 機種の幅は 122〜210 mm（2 倍以内）。子機 4 機種を置き台に分けると、帯は 1 種類で足りる。キー位置は資料からの推定（±10 mm）', ha='center', fontsize=11)
out = os.path.join(HERE, '..', 'renders3', 'generality_matrix.png')
fig.savefig(out, dpi=130, bbox_inches='tight')
w = [float(r[1]) for r in rows if r[6] != 'B']
print('wall widths', min(w), max(w), 'ratio', round(max(w) / min(w), 2), 'n', len(w))
print('L kit (lane 126): covers W', 2 * 126 - 212 + 0, '...', 'overlap at 210 =', 2 * 126 - 210)
