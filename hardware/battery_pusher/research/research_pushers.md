# ボタン押し製品・事例の調査（MONBANプッシャー設計用）

調査日: 2026-11-20 / WebSearch・WebFetchのみ。
凡例: [事実]=取得した本文で確認 / [二次]=検索要約のみで原文未確認（403等） / [推測]=調査者の推論。
未確認の数値は「不明」と書く。

## 1. 製品・DIY一覧

| 製品名 | 方式 | 取り付け | 力・ストローク | 電池・価格 | 既知の不具合（出典） |
|---|---|---|---|---|---|
| SwitchBot Bot（初代, CR2） | サーボ+アーム。押す/引く(アドオン要) | 付属3M両面テープ。設置後24時間待ち | 最大1.0kgf、振れ角120°[事実: 取説 https://www.manualslib.com/manual/3677791/Switchbot-Bot.html]。実測0.8kg前後の報告[事実: https://community.smartthings.com/t/2020-switchbot-review-robot-button-pusher-integration-through-ifttt-or-smartthings-app/168279]。ストローク数値は不明 | CR2、取説上600日(1日2回・25℃)。約4,985円(2025/2 roomie https://www.roomie.jp/2025/02/1424993/) | 電子レンジ扉・トイレ洗浄・容量式タッチは押せない(同SmartThings)。サーボがフルストローク動くため粘着が緩み脱落しうる、対策は先端に厚紙スペーサ[事実: https://nerdtechy.com/?p=47370]。凸ボタンでは押し過ぎ。硬い照明スイッチ/コンセントは失敗[事実: https://notenoughtech.com/?p=23671]。取付に余白が要る・凹んだボタンや大きな力が要るボタンは苦手[事実: https://www.matteralpha.com/review/switchbot-bot-rechargeable-review] |
| SwitchBot Bot Charge（充電式） | 同上 | 同上(予備パッド1枚) | 数値不明。第三者サイトで1.6kgfとあるが非公式で信頼低 | USB-C充電、1日1回で約6か月[二次: https://gori.me/gadget/163726]。43×37×24mm 42g(kakaku https://kakaku.com/item/K0001769719/spec/) | 上と同系統 |
| Tuya Fingerbot / Fingerbot Plus（MOES, Aubess等） | サーボ+直動アーム(下向きに押す) | 付属両面粘着 | 最大2.0kgf、ストローク12mm[事実: https://smarthomescene.com/reviews/tuya-zigbee-fingerbot-button-pusher-review] | CR2、約1年(1日10回)。$33〜$90と販売元でばらつき | 試験は2日のみで長期不明。Zigbee版はHA再起動でボタンが押される報告。Bluetooth版が1年未満で故障との書込み(同URLコメント) |
| Adaprox Fingerbot / Sense（Kickstarter 2020/2022） | 同系統。Senseは非接触起動 | 粘着(アームツールキット別売$10) | 数値不明 | 本体$25(2020 KS) https://www.cnx-software.com/2020/01/04/fingerbot-bluetooth-mechanical-finger-enables-smart-home-automation-for-most-devices/ | ― |
| Microbot Push（Naran, Indiegogo 2015） | ギア式プッシャー | 機器に貼る。トグルは2台要 | 数値不明 | $39(早割)。ハブProtaが別売 https://www.digitaltrends.com/home/microbot-push-automates-smart-home-devices-gadgets | 「プラ製で小さくない」。1ボタン1台 |
| Fingerbot Touch（Tuya） | 導電チップで容量式タッチを押す | 粘着 | ― | ― | 容量式ボタン専用。物理ボタンには別機 [二次: https://smarthomescene.com/guides/tuya-fingerbot-touch-local-integration-in-home-assistant-over-bluetooth/] |
| theButtonPresser（GitHub, ESP32+サーボ+てこ） | 3Dプリント枠が対象機器に**クランプ** | クランプ。ABS、蓋は接着 | 「強すぎず弱すぎず」、数値不明 | USB-C給電 | 枠は特定の機器専用設計。作者は「出発点」と明記 https://www.techeblog.com/button-presser-robot-machine/ / https://hackaday.com/2025/12/16/why-push-a-button-when-a-machine-can-do-it-for-you / https://github.com/whatuptkhere/theButtonPresser/ |
| 自作: Raspberry Pi+SG92R（インターホン解錠） | 音で呼出検知→サーボで解錠ボタン | 筐体に強力両面テープ(柔らかいタイプ推奨) | ボタンは軽く、トルクは選定基準にせず。押し角は実験で決定 | SG92R(秋月) | 押し角が浅いと摩耗で失敗、深いとサーボ焼損。Pi電源がサーボ動作で電圧低下→別電源に https://westgate-lab.hatenablog.com/entry/2020/01/03/125625 |
| 自作: M5ATOM+SG90（通話ボタン） | 別室から通話ボタンをサーボで押す | **セロハンテープで仮止め**、後で3Dプリントケース予定 | 数値不明 | ― | 固定が仮止めのまま、複数台は未検証、機種ごとの調整要 https://elchika.com/article/3cd68008-9717-4bc1-a269-8f839959906b/ |
| 自作: ESP32+SG92R（照明スイッチ等） | サーボ | 強力両面テープ | 数値不明 | ― | 位置合わせの手順は記載なし(角度値のみ) https://jorublog.site/esp32cam-iot-swichbot/ |
| SwitchBot+3Dプリント枠（MakerWorld 16134 ほか） | Botを凸ボタンの上に置く保持具 | ― | ― | ― | [二次] コメントに「インターホンの凸ボタンを押す用途で買ったが、Botは押し込めるボタン向きだった」。原文は403で未確認 https://makerworld.com/en/models/16134 |
| 配線方式（参考） | ボタン接点にリレー/フォトカプラ | はんだ付け/導電接着 | ― | ― | 下記2参照。Nuki Opener等もこの方式（機種別配線） |

## 2. インターホン・玄関ボタンでの実例と失敗

- SwitchBot失敗(圧力不足): 同型のインターホンで「pressure is too low」。別の人は安価な類似品で圧力は解決したが、容量式タッチキーで結局押せず、3V電池+銅テープで導電させる回避策に至った。決着は書かれていない[事実] https://community.home-assistant.io/t/remote-building-door-entry-system-help/341128
- SwitchBotを2台で応答/解錠(Medium): 下ボタンを強く押しすぎ、力の調整設定がない、との記述[二次。原文403] https://medium.com/unicorn-digest/fab-project-iot-automated-intercom-85ae81e632d5
- 日本の成功例: マンション室内モニターの「解錠」ボタンにBotを貼り、Apple Watchから操作して解錠ランプが点灯。ただし不具合・押す力の記載なし、貼付は両面テープのみ[事実] https://www.smartwatchlife.jp/59488/
- 曲面カバー: パナソニックの曲面壁スイッチにBotを付けると角度がつきアームが届かず、接着面積が小さく剥がれ、押し込み反力で連続操作に失敗。対策は平面プレートへ交換し動作率100%[事実] https://smhn.info/202107-switchbot-panasonic-change
- 位置合わせ: 「貼るとき要コツ」「接着ループとスロットの位置合わせ」[事実: nerdtechy, notenoughtech上記]。日本語解説でも「押さない原因」の多くは電池・テープ位置ずれでアームが届かない、モード設定[事実: https://minto.tech/?p=182596 ※検索要約のみ=二次]
- コンセント用に3Dプリント枠が必要・厨房機器では実験で高さを決め3D印刷した、との報告あり[事実: notenoughtech]
- 同様の「最終的に配線/接点に落ち着く」事例が多数: Aiphone(リレーで接点並列) https://community.home-assistant.io/t/aiphone-intercom/160897 、一般インターホン https://community.home-assistant.io/t/how-to-smartify-my-intercom/676723/8 、パナソニックSHVT18612WK(ESP32をはんだ付け) https://www.hackster.io/stevekasuya/panasonic-s-video-intercom-hacked-to-be-alexa-enabled-b9a8d9 [二次]、ESP32でフォトカプラ失敗談 https://aldenhallak.com/blog/posts/automating-my-buzzer.html
- 市販の「配線方式」: Nuki Openerは機種ごとの互換表と接続図があり、未掲載機種は保証なし、Comelit Busは非互換[事実] https://developer.nuki.io/t/known-compatibility-issues/2790 （検索要約）

## 3. クランプ式・レール式・ガントリー式・伸縮式の既存事例

- 調査で「後付けでボタンを押す」市販品にクランプ/レール/伸縮式のものは**見つからなかった**。市販は全て粘着式（SwitchBot, Fingerbot, Microbot）。
- クランプ式の唯一の実例は theButtonPresser（上表）。特定機器専用の枠で、汎用ではない。ねじを一度緩めて締め直し固定する枠(Crestron用)、本体の隙間に差す枠(Maslow用)など、いずれも**機種専用の形状**に依存[二次: Printables/MakerWorld検索要約]。
- 近縁の汎用機構はカメラスライダー(レール+キャリッジ)やスマホ用スプリングクランプだが、これらは「押す」用途ではなく、押す事例は見つからなかった。カメラスライダーはレールとステッピング/ベルトが要り大型 https://makerworld.com/models/396868 [二次]。
- 補足: PLAは耐熱が低く(ガラス転移約55〜60℃は一般知識)、クランプ保持力の経時低下(クリープ)が懸念材料。一般論の記事はあるがPLAクランプの実測は見つからず、幾何形状次第との反例も1件 https://www.fabbaloo.com/2018/03/creep-your-3d-printing-nemesis [二次]。
- ガントリーはタッチパネル試験機など産業用に存在するはずだが、今回の調査では検索にかからず、確認できていない。

## 4. 機種ごとのキー位置問題を市販品はどう解くか

- SwitchBot等は**ユーザーが貼る位置を決める**（機種専用品ではない）。位置・凹凸・押し込み力は利用者責任で、公式も「平らで硬い面」「十分な余白」を条件にする[事実: 取説。SwitchBotサポート https://support.switch-bot.com/hc/en-us/articles/8976628530327 は403で未取得]。
- 難しい機種は3Dプリントの専用ブラケットを人が作る（MakerWorld, notenoughtech）。
- 機種依存を根本から解いている製品は**配線方式**（Nuki Opener等）で、互換表で機種ごとに対応を明示。
- 国産で「インターホンの応答ボタンを押す」専用製品は検索で見つからなかった。Mijia/Aqaraのボタン押し製品も見つからなかった（存在しない断定はできない）。SwitchBotのスマートテレビドアホンなど、インターホンごと置き換える別カテゴリはある https://www.lifehacker.jp/article/2510-switchbot-smart-tv-doorphone/ 。

## うまくいった設計の共通点

- 押す相手が**軽い平面スイッチ**（壁スイッチ、PC電源、解錠ボタン）で、押し込み量が小さい。
- アクチュエータをボタンの**真上に直接**置く単純なてこ構造。位置合わせは貼る側が現物合わせで行う。
- 反力を受ける固定が**面で広く**取れている（平らな面+強力両面テープ、またはクランプ枠）。
- 押し角を現場で調整でき、押し過ぎを制限している（ソフト角度設定、スペーサ）。
- 機種専用設計か、1台ずつ現物合わせ。

## 失敗の共通点

- 押す力不足: 公称1.0kgfでも実測は約0.8kg、凸・硬い・深く凹んだボタン、容量式タッチは押せない（SwitchBotがインターホンで失敗した実例が複数）。
- 固定の失敗: 粘着が反力とフルストロークで剥がれる。曲面、接着面積不足、柔らかい下地。
- 位置合わせ: アームが届かない、角度がつく、試行錯誤が必要。
- 電源・信頼性: サーボ動作時の電圧低下、押し角の経時変化（摩耗）。
- 「機種を問わず合う」ことを実現した押し機構は見つからない。汎用を狙った事例が最終的に配線・接点方式に収束している。

## MONBANが学べること（批判的に）

1. 市販・事例とも粘着が定石で、非粘着クランプは theButtonPresser のみ、しかも機種専用。「摩擦だけで挟む汎用の翼」は前例が見つからず、成立する根拠は現時点でない [事実+推測]。
2. 失敗原因の筆頭は固定と力。MONBANの案は「摩擦挟み+伸縮帯+札」と構造が多く、押し込み反力が摩擦保持を押し戻す経路を作る恐れがある（押すたびに翼が外れる方向の力）。実機で反力下の保持力を測るべき [推測]。
3. 機種ごとにキー位置が違う問題は、市販品は「利用者が現物合わせ」か「機種専用」で逃げている。MONBANが「切らずに多機種」を謳うなら、位置合わせの調整幅と固定の再現性が最大のリスク。未解決の課題として扱うべき。
4. インターホンのボタンは凸・硬い・容量式が混在し、SwitchBot(約1kgf)が失敗した報告が複数。必要押し力(N)を主要機種で先に実測し、プッシャー出力の仕様を決める。成功例の日本の自作は軽いボタンのみ(解錠/通話)。
5. PLAクランプは夏場の熱クリープの懸念がある。玄関は高温になりうるため、保持部のみPETG等への変更や荷重試験を検討（推測）。
6. 代替: 賃貸制約を外す気がなければ、粘着の併用や、ボタン面に貼る小型ユニット(SwitchBot型)の方が実績がある。逆に配線方式は機種ごとに確実だが、改造不可・保証の問題がある。
7. 調査の限界: Amazon.co.jp/価格.comのレビュー本文、Reddit原文、SwitchBot公式サポートは取得できず（403/429）。インターホン専用のBot失敗率の統計は存在しない。
