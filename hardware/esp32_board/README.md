# MONBAN 翼の基板 v1（ESP32-S3 をじかに載せる、Issue #97）

XIAO と追加基板のはんだ付けをなくすため、ESP32-S3-WROOM-1 を載せた基板を作り直した。部品はすべて JLCPCB の Standard PCBA が実装する。利用者は USB-C のケーブルを挿し、線を剥いて端子に差すだけでよい。

## 形と置き方

- 外形は、右の翼の空洞（角 r9）に合わせた。翼の座標で u 4.0〜25.5、v 1.25〜45.5、厚さ 1.0 mm。
- 部品はすべて片面（翼の前面の側）に載る。EAGLE では bottom 面（16）。
- アンテナは WROOM の基板の先で、基板の外へ 6 mm 出す（u 25.5〜31.5）。
- USB-C（GCT USB4110）は基板の下の端から 1.05 出る。翼の下の面の口から挿す。
- 線は AVX 9296-200 2P の 4 個に、剥いて手で差す。札へはサーボごとに市販の JR 延長ケーブル（AWG26、3 本）を使う。
  - J2: GND、+5V（サーボ 1）
  - J4: GND、+5V（サーボ 2）。溝をはさんで J2 の向かいにあり、線は反対の向きから差す
  - J3: サーボ 1、サーボ 2
  - J5: スピーカー
  - 線は AWG20〜26、剥く長さは 4.0±0.5。抜き差しの耐久は 3 回。

翼に入れた形は `hardware/battery_pusher/fusion/full37.py`（Fusion は MONBAN/01_最終案 `MONBAN_full_v37`）にある。

## 回路（firmware/xiao の GPIO と同じ）

| 機能 | GPIO | 部品 |
|---|---|---|
| I2S DOUT / WS / BCLK | IO1 / IO2 / IO3 | MAX98357A（U3） |
| マイク DATA / CLK | IO4 / IO5 | LMD3526（MK1、上面に音の穴） |
| アンプの SD | IO6 | 1 MΩ で 3V3 へ |
| サーボ 1 / 2 | IO7 / IO8 | J3 |
| USB D− / D+ | IO19 / IO20（モジュールの 13 / 14 番） | J1。SRV05-4 で保護 |

電源は USB の 5 V から取る。3V3 は AP2112K で作る。+5V には 100 µF の積層セラミック（C10、1206、JLC の基本部品 C15008）を付け、サーボの突入電流を受ける。5 V では実容量が約 25 µF に下がるので、サーボを起動したときに電源が落ちないかを実物で確かめる。書き込みとログは USB-Serial-JTAG を使う。BOOT ボタンは SW1。

## 作り方

```bash
cd gen
BOARD=wing python3 build.py ../eagle          # 回路図と基板（部品の配置まで）
BOARD=wing NEGOTIATE=0 SEED=2 PASSES=12 python3 route.py ../eagle   # 自動配線と自前の DRC
BOARD=wing python3 export3d.py ../eagle/wing_3d.json                # Fusion 用の部品の箱
BOARD=wing python3 panel.py ../eagle          # 70×70 の枠に 1 枚（Standard PCBA の最小寸法）
BOARD=wing python3 -c "import wing, jlc; jlc.write(wing.build(), '../eagle')"   # BOM と CPL
```

## 注文の前に確かめること

- Fusion Electronics で DRC と CAM を通す。自前の DRC は目安にとどめる。
- JLC の実装の画面で、全部品の 1 番ピンと向きを確かめる。新しく入れた部品は特に確かめる。
  - 9296、SRV05-4、WROOM
  - C10 の 1206 の足形は、KiCad 標準の値で手書きした。KiCad のライブラリと照らす。
  - ROT_FIX は SOT-23-5 と TQFN-16 だけに入っている。
- WROOM の EPAD にあるビアからはんだが抜ける。対策は注文時の via-in-pad（埋めてめっき）か、ペーストの割り方で決める。
- 数量と費用: 5 枚で約 3.3 万円（10/26 の見積もりの目安）。Gerber で JLC の見積もりを取り直す。
