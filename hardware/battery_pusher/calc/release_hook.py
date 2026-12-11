# 取り外しの爪（曲がる腕）と、段フックの配置の計算。仮定は下に明記。実測なし。
import json, os, math
H = os.path.dirname(os.path.abspath(__file__))
fit = {x['id']: x for x in json.load(open(os.path.join(H, 'results/fit_v20.json')))['blade 5×10']}
side = json.load(open(os.path.join(H, 'side_data.json')))
ics = json.load(open(os.path.join(H, 'intercoms.json')))
out = []
# --- 1. 爪の曲がる腕（PLA）。歯の高さ 0.9、離すには 1.2 mm 持ち上げる
for E in (3500.0, 2000.0):            # 短期、長期（仮定: クリープで 4 割減）
    L, t, w, dl = 25.0, 1.2, 6.0, 1.2
    I = w * t ** 3 / 12.0
    k = 3 * E * I / L ** 3
    eps = 3 * t * dl / (2 * L ** 2)
    out.append('腕 L%.0f t%.1f w%.0f E=%.0f MPa: 持ち上げ %.2f N（ばね %.2f N/mm）、ひずみ %.2f %%（PLA 降伏は約 2 %%）、締めた力 30 N の引っ張り応力 %.1f MPa' % (L, t, w, E, k * dl, k, eps * 100, 30.0 / (w * t)))
# --- 2. 段フックの配置（9 機種）。舌 1.5〜1.6 厚、幅 20、殻の裏の面から 0.4 離す
HOOK_W, TONGUE_T, GAP, REAR_NEED = 20.0, 1.6, 0.4, 2.0 + 0.4
rows = []
for k, f in fit.items():
    sd = side[k]
    ins, sh, D = sd.get('inset', 0), sd.get('shell', 0), ics[k]['D']
    if sd.get('profile') != '段付き' or ins < 2 or k in ('gbm2ms', 'gbm2m7', 'jq1me'):
        continue
    wy0, wy1 = f['fit']['wing_y_from_bottom']
    busy = [(p[1], p[2]) for p in sd.get('pocket', [])]
    cand = []
    y = wy0 + HOOK_W / 2
    while y <= wy1 - HOOK_W / 2:
        if all(y + HOOK_W / 2 < a - 3 or y - HOOK_W / 2 > b + 3 for a, b in busy):   # 側面の SD 口などに 3 mm 離す（口の高さの読みは仮）
            cand.append(y)
        y += 1.0
    depth = ins - 0.5
    rear = D - sh
    rows.append((k, ics[k]['name'].split(' /')[0], ins, sh, round(rear, 1), depth, ('○' if rear >= REAR_NEED else '✕'),
                 ('%.0f〜%.0f' % (min(cand), max(cand)) if cand else 'なし'), ('○' if ins <= 5 else '✕（開き 5 を超える）'),
                 ('○' if ins - 5 >= 0 else '')))
out.append('')
out.append('| 機種 | 段 inset | 殻 | 後ろ箱の奥行 | 舌の深さ | 奥行きの余裕 | 舌の高さ（下端から mm、中心）| 設置の開き 5 mm |')
out.append('|---|---|---|---|---|---|---|---|')
for r in rows:
    out.append('| %s | %s | %s | %s | %.1f | %s | %s | %s |' % (r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]))
out.append('')
out.append('設置の手順: 翼を開いて（inset 以上）前から当て、舌が殻の裏の高さまで来たら後ろへ押し、翼を閉じて舌を段へ入れる。')
out.append('仮定: inset は図から読んだ値で ±5 mm。側面の口の高さは [下端から 始まり, 終わり] と読んだ（資料に定義なし）。')
open(os.path.join(H, 'results/release_hook.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
