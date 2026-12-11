# 配線の道（右の翼 → 根元の首 → 右のレーンの中の溝 → 札）の幾何の確認。Fusion を使わない。
# 首（horn）の上面は fusion/look28.py の断面（s, 上端）を滑らかな 3 次補間でつないだもの。
# 線は 4 本（AWG30）の束、外径 2.4 とみなし、束の周りに壁 1.0 を残す（半径 2.2 が首の中に収まること）。
import math
import numpy as np

S = [-8.3, -7.0, -5.0, -3.0, -1.0, 1.0, 4.0, 9.0, 17.0, 24.0]
TOP = [-0.3, -0.1, 0.05, 0.4, 1.3, 2.7, 4.8, 7.6, 10.1, 10.6]       # 首の上端（24 はレーンの上面）
def top(x):
    return np.interp(x, S, TOP)        # 折れ線（滑らかな首より少し低い側の見積もり）
R_WIRE, WALL = 1.2, 1.0
need = R_WIRE + WALL
# 線の道: 翼の中（u=-10）の z=-6 から、レーンの中（u=22）の z=8.4 へ。滑らかな S 字（smoothstep）
U0, U1, Z0, Z1 = -10.0, 22.0, -4.0, 8.2


def z(u):
    t = np.clip((np.asarray(u) - U0) / (U1 - U0), 0, 1)
    return Z0 + (Z1 - Z0) * t * t * (3 - 2 * t)


u = np.linspace(U0, U1, 641)
zz = z(u)
dz = np.gradient(zz, u)
d2 = np.gradient(dz, u)
rad = (1 + dz ** 2) ** 1.5 / np.maximum(abs(d2), 1e-9)
# 前の壁（翼、z -1.2〜0）を抜ける所から先で、首の上端までの余裕
m = u >= 0.0
clear = top(np.clip(u[m], S[0], S[-1])) - zz[m]
print('最小の曲げ半径 %.1f mm（束 2.4 mm の %.1f 倍）' % (rad[np.isfinite(rad)].min(), rad[np.isfinite(rad)].min() / 2.4))
print('壁を抜けた後の、上端までの余裕: 最小 %.2f mm（必要 %.1f）。最小の位置 u=%.1f' % (clear.min(), need, u[m][np.argmin(clear)]))
print('前の壁を抜ける位置: u=%.1f（z=-1.2）、上端の高さ %.1f' % (u[np.argmin(abs(zz + 1.2))], float(top(u[np.argmin(abs(zz + 1.2))]))))
ok = clear.min() >= need
print('首の中に収まる:', 'はい' if ok else 'いいえ')
# レーンの中（5×10）。溝の断面 2.5(y)×2.0(z)、壁
print('レーンの溝: y 方向の壁 (5-2.5)/2=1.25、上の壁 10.6-9.2=1.4（溝は z 7.2〜9.2）、下は 7.4（あり溝の歯 z 4.8〜6.4 は上のレーン側の面で、この下のレーンの断面の外）')
# 線の長さ（VL-MWD505: 翼の中心 x=101.5 から、札 2 つ x=44 と -44 の窓まで。首の道の長さを足す）
for xp in (44.0, -44.0):
    L = math.hypot(U1 - U0, Z1 - Z0) * 1.02 + (101.5 - 22.0 - xp)
    print('札 x=%+.0f までの線の長さ: 約 %.0f mm' % (xp, L))
