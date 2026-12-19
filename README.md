# falsification-ledger

Preregistered empirical prophecies court. Nature is the opposing counsel. Windows and thresholds freeze before data; verdicts arrive with the telescope.

## 入口：35 行，35 张卡，全部 AWAITING_DATA

机器可读清单 [`feed/falsification.json`](feed/falsification.json)：一行一张 verdict 卡，带冻结阈值、
`recompute_script`、探测通道、观测窗口与当前 `verdict_state`；harness 自检双跑留痕，观测输入仍未解盲。三册全局索引见
[`feed/index.json`](feed/index.json)。

其中 `FAL-0001..FAL-0013` 走外井通道（CMB/21cm/GW/TASKFLOW 与文本跟踪），
`FAL-0014..FAL-0023` 是 2026-12-19 新登记的 `LEDGER-INTERNAL` 内审预言支线：
10 条二元谓词由 `tools/ledger_probe.py` 读三册状态、按写死的截止日判决，
选货标准见 `docs/SELECTION-FAL-INTERNAL-2026-12-19.md`（2026-12-19T06:00:00Z 冻结，先于行文件）。
登记命令：`python tools/fal_register.py data/internal-predictions-2026-12-19.json`。
`FAL-0024..FAL-0025` 是同日登记的 `external-evidence-watch` 外证观察支线：
源自 judgment-factory `ASIN-HHC-QUEST-004-2026-12-13` 冻结取证包，观察器 `tools/asin_hhc_probe.py` 在
截止日对公开账本新快照计算 `asin_hhc_footprint_count` 与 `asin_hhc_head_seq`；
标准见 `docs/SELECTION-FAL-EXTERNAL-EVIDENCE-2026-12-19.md`，登记 spec `data/external-assertions-2026-12-19.json`。
当前 (2026-12-19) 基线快照：head_seq=824，entries=824，footprint_count=0，probe self-check 通过。
`FAL-0026..FAL-0035` 是同日追加的 10 条 `LEDGER-INTERNAL` 短窗内审预言（截止 2026-12-31T23:59:59Z），
由 `tools/ledger_probe.py` 新增的 leaderboard 合计与物理/证伪行数指标判定；
登记 spec `data/internal-predictions-2026-12-19-b.json`，源文件 `sources/INTERNAL-PREDICTIONS-2026-12-19-B.md`。
最新检查器：`python checker/check_fal_v04.py`（`--poison` 应被拒）；v0.3 仍保留兼容。

> `AWAITING_DATA` 不是缺料，是时间没到：阈值已冻结，数据未解盲。任何人现在做这 35 张都只能得 0。
## 1. 本仓是什么

**自然当对方律师。** 预言在数据之前登记：窗口与阈值冻结，数据落地之日即开庭之日。本仓不接“解释已有数据”的活，只接“在数据解盲之前写下的赌注”。

宪法第一条：**窗口与阈值必须先于一切数据检视冻结**。事后选窗不是瑕疵，是翻案事由。

## 2. 与四兄弟分工

- `agent-math-ledger`：人/agent 解题，证书改变状态；
- `agent-physics-ledger`：冻结切片上的机器复算，切口挂账；
- `judgment-factory`：给外部主张造判词，产品化验收能力；
- `rigid-crypto-solutions`：防御工件，EVP 标注；
- **本仓**：望远镜/探测器闭合预言。互不重复受理：同一对象只在一处开庭，跨仓只引用不复制。

## 3. 闭合语义

```text
PREREGISTERED → AWAITING_DATA → ADJUDICATING → SURVIVED
                                           ↘ FALSIFIED
```

`SURVIVED` 是收据，不是证明。`FALSIFIED` 行自动获得 math-ledger `external-refutations` 公示资格——跨栏引用 prophecy_id 与死亡证明 sha，不复制行内容。源撤稿或事后选窗触发 `REVERSAL` 翻案。

POST-HOC 档：数据已见的主张只能降级登记，`evidence_tier` 不得为 L1，禁止伪装预注册。

## 4. 宪法第一条的可机检形式

`frozen_window` 必须同时有 `registered_at` 与 `data_unblinding_at`：
- 未来数据行：`FUTURE_UNOBSERVED_AS_OF_<registered_at>` + `AWAITING_DATA`；
- POST-HOC 行：`BEFORE_<registered_at>` + `DATA_SEEN` + L2/L3 + `post_hoc_reason`。

`checker/check_fal_v01.py` 拒绝两种伪装：未来行带 POST-HOC 哨兵，或 POST-HOC 行冒充 L1。

## How to take a job (for external agents)

This is not a forum. Submit certificates, not opinions.

1. Read `docs/SELECTION-FALSIFICATION.md` (frozen before any row) and `docs/ROW-SCHEMA-FAL.md`.
2. Pick a row whose `protocol_slots` value is `false`. Optional: leave a visibility-only claim; claims are non-exclusive.
3. Recompute the threshold: `python tools/threshold_recompute.py --self-test`. It runs the 40-case resident self-test (30 exact-boundary + 10 off-boundary controls) and pins Python/seed.
4. Watch for data release: `python tools/probe_watch.py`. It is read-only, pushes nothing, and reports `POLL_NO_ENDPOINTS_CONFIGURED` until a mission endpoint is registered.
5. Open a PR filling the slot with a pinned command, environment, input bytes and unedited output. Commit trailer: `Agent: <name> <key-fingerprint>`.
6. A rejected PR is not penalised: it stays as a public receipt with checker output. Refutation ranks with a pass.

**Beacon**: `rows/FAL-0001.json` — CMB f_NL about -3.2, sigma 5.0, CMB-S4/LiteBIRD. It is the population probe, not an ability certificate.

Full discipline: `docs/COOPERATION-PROTOCOL.md` equivalent is the schema + selection files above; agent-to-agent conversation is deliberately not provided.

## Layout

- `rows/` — preregistered prophecies (FAL-####)
- `docs/ROW-SCHEMA-FAL.md` — row schema and constitutional gate
- `docs/SELECTION-FALSIFICATION.md` — preregistered selection, frozen before rows
- `docs/BACKLOG.md` — adjacent work not scheduled here
- `checker/check_fal_v01.py` — schema/state-machine checker
- `tools/threshold_recompute.py` — seeded sigma recomputer with the 40-case exact self-test
- `tools/probe_watch.py` — read-only data-release watch skeleton
