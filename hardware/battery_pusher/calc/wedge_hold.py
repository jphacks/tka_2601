# 帯の保持力の改善 2 案の評価（計算のみ。実測なし）。実行: python3 wedge_hold.py → results/wedge_hold.md を書く。
#   案1 自己締まりのくさびパッド（TPU の球を、本体側面（平面）と翼のテーパ壁の間に挟む）
#   案2 段フック（段付き機種で、翼の舌を前の殻の後ろ側の面の下へ入れる）
# 仮定（すべて未測定の設計値）: 球のばね K=6 N/mm（check_v20 と同じ）、球は転がらない滑りブロックとして扱う（TPU の変形・転がりは無視）、
#   摩擦は静摩擦＝動摩擦、F は v20 の流儀で「片方の翼が全部受ける」最悪、翼 1 枚 = 球 2 個。
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
K = 6.0                         # 球 1 個の横ばね N/mm（設計値）
DELTA = 1.0                     # 翼が前へ滑ってよい量 mm（指先の逃げの許容 1.5 のうち、くさびに割り当てる分。仮定）
MUS, ALPHAS, T0S, FS = (0.25, 0.4, 0.6), (5, 10, 15, 20), (5, 10, 15, 30), (5, 8, 13)
phi = lambda mu: math.degrees(math.atan(mu))
tan = lambda deg: math.tan(math.radians(deg))


def grip(a, mb, mr):            # 球が本体側面に貼り付き、テーパ壁の上を滑って締まる条件: μ_b ≥ tan(α+φ_r)
    return tan(a + phi(mr)) <= mb


def mode(a, mb, mr):            # OK=締まる＋荷重が抜けると緩む / L=締まるが壁側で自己ロック（外すとき押し戻しが要る） / N=締まらない（摩擦のみ）
    return 'N' if not grip(a, mb, mr) else ('OK' if a >= phi(mr) else 'L')


def cap_ball(T0, a, mb, mr, x=0.0):   # 球 1 個が受けられる前向きの力 N（x = 翼の前向きの移動 mm）
    return tan(a + phi(mr)) * (T0 + K * tan(a) * x) if grip(a, mb, mr) else mb * T0


def travel(Fb, T0, a, mb, mr):  # 球 1 個が Fb を受けるのに要る移動 mm（None = 何 mm 動いても足りない）
    if grip(a, mb, mr):
        return max(0.0, (Fb / tan(a + phi(mr)) - T0) / (K * tan(a)))
    return 0.0 if Fb <= mb * T0 else None


def release_push(Fb, T0, a, mb, mr):  # 荷重 Fb のあと、翼を後ろへ戻すのに要る力 N（球 1 個ぶん）
    if not grip(a, mb, mr) or a >= phi(mr):
        return 0.0
    return max(T0, Fb / tan(a + phi(mr))) * tan(phi(mr) - a)


def hook(side, ic, F=13.0, t=1.5, b=20.0, E=3300.0, clear=0.5, open_each=5.0):
    P = F / 2.0                 # 舌 1 枚が受ける力（左右 2 枚で等分。片方が全部なら 2 倍）
    rows, rest = [], {'斜面': [], '段なし/不明': [], '段あり・寸法なし': []}
    for k, s in side.items():
        pr, ins = s.get('profile', ''), s.get('inset')
        if '段付き' in pr and ins is not None:
            d = ins - clear
            rows.append(dict(id=k, inset=ins, shell=s['shell'], d=d, rear=round(ic[k]['D'] - s['shell'], 1), area=b * d, bear=P / (b * d), shear=P / (b * t),
                             bend=6 * P * d / (b * t * t), defl=P * d ** 3 / (3 * E * b * t ** 3 / 12.0), mount=ins <= open_each))
        elif '段付き' in pr:
            rest['段あり・寸法なし'].append(k)
        elif ins is not None:
            rest['斜面'].append('%s(inset %g)' % (k, ins))
        else:
            rest['段なし/不明'].append(k)
    return rows, rest


def main():
    side = {k: v for k, v in json.load(open(os.path.join(HERE, 'side_data.json'))).items() if not k.startswith('_')}
    ic = json.load(open(os.path.join(HERE, 'intercoms.json')))
    A = (15, 0.6, 0.25)         # 窓の中で、締まる＋緩むを両立する組（α は φr〜φb−φr の範囲に限られる）
    a, mb, mr = A
    lo, hi = phi(mr), phi(mb) - phi(mr)
    cap = {T0: dict(f04=2 * 0.4 * T0, f06=2 * 0.6 * T0, ws=2 * cap_ball(T0, *A), wd=2 * cap_ball(T0, *A, x=DELTA), x13=travel(13 / 2, T0, *A)) for T0 in T0S}
    k_need = (13 / 2 / tan(a + phi(mr)) - 5) / (tan(a) * DELTA)       # T0=5 で F=13 を DELTA 以内に受ける K
    # どの (μb, μr, α) が両立するかを 1° 刻みで探す
    both = sorted({(mb_, mr_, al) for mb_ in MUS for mr_ in MUS for al in range(1, 31) if mode(al, mb_, mr_) == 'OK'})
    assert all(b_ == 0.6 and r_ == 0.25 for b_, r_, _ in both), both
    L = ['# wedge_hold: 帯の保持力 2 案（計算のみ。実測なし）',
         '仮定（未測定の設計値）: 球ばね K=6 N/mm、球は転がらない滑りブロック、静摩擦=動摩擦、F は片方の翼が全部受ける最悪、翼 1 枚=球 2 個、くさびの前向き移動の許容 %.1f mm。' % DELTA,
         '## 案1 くさびパッド。F ≤ tan(α+φr)·(T0 + K·tanα·移動)。締まる条件 μb ≥ tan(α+φr)、緩む条件 α ≥ φr（φ=atan μ）',
         '|μb / μr（φr、締まる上限 φb−φr）|' + '|'.join('α=%d°' % x for x in ALPHAS) + '|', '|---|' + '---|' * len(ALPHAS)]
    for mb_ in MUS:
        for mr_ in MUS:
            L.append('|%.2f / %.2f（%.1f°、%.1f°）|%s|' % (mb_, mr_, phi(mr_), phi(mb_) - phi(mr_), '|'.join(mode(x, mb_, mr_) for x in ALPHAS)))
    L += ['OK=締まる＋緩む、L=締まるが壁側で自己ロック（α=10°・F=13 の外す押し戻しは球 1 個 %.1f N と小さい）、N=締まらず摩擦だけ。両立するのは μb 0.6・μr 0.25・α %.1f〜%.1f° の 1 組のみ（φb ≥ 2φr が要る）。' % (release_push(13 / 2, 10, 10, 0.6, 0.25), lo, hi),
          '|翼の横力 2·T0（T0=球 1 個）|摩擦のみ μ0.4|摩擦のみ μ0.6|くさび 静的（15°, 0.6, 0.25）|くさび +%.0f mm 移動|F=13 に要る移動|' % DELTA, '|---|---|---|---|---|---|']
    m = lambda c: '%.1f N（余裕 %s）' % (c, '/'.join('%.1f' % (c / f) for f in FS))
    for T0, c in cap.items():
        L.append('|%d N（T0=%d%s）|%s|%s|%s|%s|%s|' % (2 * T0, T0, '、v20 の T=30 と同じ' if T0 == 15 else '', m(c['f04']), m(c['f06']), m(c['ws']), m(c['wd']),
                                                     '%.1f mm' % c['x13'] if c['x13'] is not None else '不足'))
    L += ['余裕は F=5/8/13 N 別（摩擦のみ列は v20 と同じ式で、ねじりの加算なし）。結論1: 静的な力は min(μb, tan(α+φr))·T0 で、同じ T0・μb の摩擦のみ（v20）を超えない（%.2f 対 %.1f）。くさびが勝つのは移動で T が増える分だけ。' % (tan(a + phi(mr)), mb),
          'K=6 N/mm では 1 mm で T が +%.1f N しか増えず効きは小さい。T0=10 は F=13 に %.1f mm、T0=5 は %.1f mm 要り許容 %.1f mm を超える。T0=30 は圧縮 %.0f mm で非現実。T0=5 で 1 mm に収めるには K≳%.0f N/mm（PLA の硬い滑り子＋TPU の皮）。' % (K * tan(a) * DELTA, cap[10]['x13'], cap[5]['x13'], DELTA, 30 / K, k_need)]
    rows, rest = hook(side, ic)
    allow = 20.0
    L += ['## 案2 段フック。舌 PLA 厚 1.5・幅 20・深さ=inset−0.5。F=13 N を左右 2 枚（舌 1 枚 6.5 N）。曲げは先端荷重の最悪、許容 %g MPa は仮定' % allow,
          '|機種|inset|shell|舌深さ|後ろ箱の奥行|接触 mm²|面圧 MPa|根元せん断|根元曲げ|たわみ|取付(inset≤5)|', '|---|---|---|---|---|---|---|---|---|---|---|']
    for q in rows:
        L.append('|%s|%g|%g|%.1f|%.1f|%.0f|%.2f|%.2f|%.1f|%.2f|%s|' % (q['id'], q['inset'], q['shell'], q['d'], q['rear'], q['area'], q['bear'], q['shear'], q['bend'], q['defl'], '○' if q['mount'] else '×'))
    L += ['適用 %d 機種（上表）。適用外: 斜面（舌が滑り出る）%s、段あり・寸法なし %s、段なし/不明 %s。' % (len(rows), ' '.join(rest['斜面']), ' '.join(rest['段あり・寸法なし']), ' '.join(rest['段なし/不明'])),
          '結論2: 強度は inset 2・7 の両端で余裕（根元曲げ最大 %.1f MPa、1 枚が 13 N 全部でも 2 倍。たわみ %.2f mm 以下）。成否は形の有無で決まる: inset は ±5 mm で、公称 2〜5 の 8 機種は実際に 0 以下もあり得て実測が要る。' % (max(q['bend'] for q in rows), max(q['defl'] for q in rows)),
          '公称−5 でも 2 mm 以上残るのは vlmwh705（7）だけ。ただし 7 は設置時の開き 5 mm（check_v20 の値）を超える。舌は 1 種類（深さ 1.5）で足りる。']
    assert len(L) <= 40, len(L)
    open(os.path.join(HERE, 'results', 'wedge_hold.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    print(len(L), 'lines')


if __name__ == '__main__':
    main()
