# v20: 帯を PLA の印刷だけで作るときの計算（2 本のレーンが上下に並んですれ違う。帯の裏の足が前面に当たる）
import json, os, math
T, MU, F_KEY = 30.0, 0.4, 5.0          # 挟む力 N、パッドの摩擦（低めの仮定）、キーを押す力 N（未測定の仮定）
ARM = 9.1                              # 帯の中心（前面から +2.6）からパッドの中心（前面から −6.5）まで mm
LANE = dict(h=6.0, t=4.0, area=16.0)   # レーン 1 本: 高さ、厚み、溝を引いた断面積 mm²
PITCH = 0.75 * math.pi                 # 歯のピッチ（m0.75 のラックと同じ。留めの歯も同じピッチにして、2 本のラックの歯をそろえる）
TOOTH = dict(w=2.5, n=2)               # 留めの歯: 奥行き、かかる枚数
OVER_MIN, HIDE, ROOT, BED = 40.0, 30.0, 28.0, 180.0
out = {'tension_MPa': round(T / LANE['area'], 1), 'pitch_mm': round(PITCH, 3),
       'tooth_shear_MPa': round(T / (PITCH * TOOTH['w'] * TOOTH['n']), 1)}
m = T * ARM
out['moment_Nmm'] = m
out['hold'] = {}
for w in (52, 80, 129, 165, 210):
    n_jaw = m / (w / 2.0)                                  # 帯の足が前面を押す力の反力を、片側の足がパッドの摩擦で受ける分
    need = n_jaw + F_KEY / 2.0
    out['hold'][w] = dict(from_band=round(n_jaw, 1), with_press=round(need, 1), friction=MU * T, use=round(need / (MU * T), 2))
out['kits'] = {k: dict(lane=l, print_len=l + ROOT, fits_bed=l + ROOT <= BED, W_min=l - HIDE, W_max=2 * l - OVER_MIN) for k, l in (('long', 126.0), ('short', 62.0))}
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'band_v20.json')
json.dump(out, open(p, 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
