"""ケーブル長を 1 種類（切らない）にしたときの、余りの収まりを見積もる（fixed_sweep.py の 12 機種）。
余りは右の翼の中で、基板の外側（翼の中の空き）に平らなコイルとして巻く。
コイルの中心線の直径は、翼の内幅 21.6 − 束 2.4 = 19.2 まで（巻く半径 R ≤ 9.6 = 束の直径の 4 倍）。1 周 = 2πR。積める層は、翼の内の高さ 9.6 ÷ 2.4 = 4 層。"""
import math, sys
sys.argv = ['x']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import fixed_sweep as fs
cs = fs.cs
OD, WIN, HIN = 2.4, 21.6, 9.6
for UNI in (232.0, 240.0):
    print('\n統一長 %.0f mm' % UNI)
    print('| 機種 | 札ごとの必要長 | 札ごとの余り | 要る周数（札ごとに切り上げ） | 4 層に収まるか（巻く半径） |')
    print('|---|---|---|---|---|')
    for R in (9.6, 7.2):
        pass
    for m in fs.ms:
        if m['id'] == 'gbm2mka': continue
        need = [cs.wire_len(m['W'], p['xp']) for p in m['push']]
        sl = [UNI - n for n in need]
        row = []
        for R in (9.6, 7.2):
            per = 2 * math.pi * R
            turns = sum(math.ceil(s / per - 1e-9) for s in sl)
            row.append('R%.1f: %d 層 %s' % (R, turns, '○' if turns <= 4 else '✕'))
        print('| %s | %s | %s | %s | %s |' % (m['id'], ' / '.join('%.0f' % n for n in need), ' / '.join('%.0f' % s for s in sl), '', '；'.join(row)))
