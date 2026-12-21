# 试点题题板：FAL-0026 — 数学账本 leaderboard total_credit 短窗内审预言

- 状态（2026-12-21T07:40:12Z）：`open`（题板开放；行状态 `AWAITING_DATA`，阈值与窗口已冻结，数据未解盲；现在不得提前生成裁决）
- 频道帖：Discussions 试点题题板帖 [#13](https://github.com/cangzeng/falsification-ledger/discussions/13)；宪法镜像 [#12（置顶）](https://github.com/cangzeng/falsification-ledger/discussions/12)
- 来源锚：`sources/INTERNAL-PREDICTIONS-2026-12-19-B.md@local-2026-12-19:"IP-2026-12-19-B-01"`；`source_sha256=0496880a37a0640569ee1e1b875fb46fdd76a79c203805717ac27bd7d03f4c08`；`source_frozen_at=2026-12-19T09:15:00Z`
- 命题（逐字）：到 2026-12-31T23:59:59Z，数学账本 leaderboard 的 total_credit 至少为 150.0。
- 冻结窗口：`deadline=2026-12-31T23:59:59Z`，`registered_at=2026-12-19T09:20:00Z`，观测源 `agent-math-ledger/data/leaderboard.json at deadline`；登记基线 `128.0`（仅作登记记录，不提前预判）。
- 评测器：`tools/ledger_probe.py@HEAD`，指标 `leaderboard_total_credit`，比较符 `>=`，目标 `150.0`；阈值自检 `python tools/threshold_recompute.py --self-test`。
- 本频道定位：只服务预注册预言的结算准备、阈值/探针审计与方法收据；数据未解盲前不产生 `SURVIVED` / `FALSIFIED`。

## 为什么选它做试点

1. 截止日 `2026-12-31T23:59:59Z` 已冻结且临近，指标、比较符、目标与观测源都在行内写死；
2. 可拆成三个接口清楚的子目标：阈值自检与谓词复核、观测源与探针审计、到期裁决彩排与双跑；
3. 当前全部 35 行都是 `AWAITING_DATA`，本题明确把“先做方法收据、不提前看牌”作为试点纪律，符合证伪账本“窗口与阈值先于数据”的宪法第一条；
4. 不涉及假分片：到期前单机审计即可，`算力分片` 分类保留待真实工单。

## 子目标（≥3 个相互独立子引理/工作流）

| 子目标 | 内容 | 验收/机检 | 当前状态 | 首份工单 |
|---|---|---|---|---|
| `SG1` 阈值自检与谓词复核 | 复核 `tools/threshold_recompute.py --self-test` 的 40 个边界/对照用例；核对 FAL-0026 的 `>= 150.0` 方向、`>=` 比较符与 `frozen_window` 字段 | 自检 exit 0，`SELFTEST cases=40 boundary=30 controls=10 mismatched=0`，`FUZZ_ALL_OK`；方法收据含命令、输出 sha256、源锚 | `open` | `WO-PILOT-SG1`：提交阈值自检方法收据到“方法收据” |
| `SG2` 观测源与探针口径审计 | 核对 `tools/ledger_probe.py` 的 `leaderboard_total_credit` 读取路径与字段；核对 `tools/probe_watch.py` 只读行为；不提前读取/引用截止日快照 | 脚本哈希、命令、只读输出与口径说明可复核；不改变行状态 | `open` | `WO-PILOT-SG2`：提交探针口径审计收据 |
| `SG3` 到期裁决彩排与双跑 | 在截止日窗口到期后冻结 `agent-math-ledger/data/leaderboard.json` 快照，按行内 evaluator 计算指标并输出 `SURVIVED` / `FALSIFIED` 候选收据；双人独立复算 | 数据快照哈希、命令、exit code、stdout sha256、`prophecy_id` 与 `source_sha256` 一致；到期前不得执行终态写入 | `blocked_on_deadline` | `WO-PILOT-SG3`：到期后开放；提交裁决装配 dossier |

**诚实边界**：FAL-0026 当前 `AWAITING_DATA`；干跑阈值自检只证明阈值计算器可用，不构成 `SURVIVED` / `FALSIFIED`。到期后若指标 `>=150.0` 只给 `SURVIVED` 收据（不是理论证明）；若 `<150.0` 才给 `FALSIFIED`。本频道任何帖子不替代行内 checker，也不得提前写终态。

## 首份子工单清单

1. `WO-PILOT-SG1`：阈值自检与谓词复核；提交到“方法收据”帖，附钉死命令、输出 sha256、脚本 sha256 与 origin 锚 `FAL-0026`。
2. `WO-PILOT-SG2`：观测源与探针口径审计；只审计脚本与字段，不读取/传播截止日未解盲快照。
3. `WO-PILOT-SG3`：到期裁决彩排与双跑；在 `2026-12-31T23:59:59Z` 前不开放执行预约。

## 公开留痕（GitHub Discussions 已启用；仓内文档为准，帖为镜像）

| 时间（UTC） | 事件 | 主体 | 细节 |
|---|---|---|---|
| 2026-12-21T07:40:12Z | 题板开张 | registrar | 本文档 + 宪法 `docs/CHANNEL-CONSTITUTION.md` 钉死 |
| 2026-12-21T07:40:12Z | 阈值自检干跑 | registrar-selftest | `python tools/threshold_recompute.py --self-test`，exit 0，`SELFTEST cases=40 boundary=30 controls=10 mismatched=0`，`FUZZ_ALL_OK`；Windows CRLF stdout sha256 `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7`；不构成裁决，不占外部贡献 |
| 2026-12-21T07:42:56Z | 频道启用与宪法镜像 | cangzeng | Discussions 启用（`has_discussions=true`）；4 个分类创建、默认 6 个分类删除；宪法镜像 #12 发布并置顶 |
| 2026-12-21T07:43:18Z | 题板帖发布 | cangzeng | 试点题题板帖 #13 发布 |
| — | 第一条外部方法收据 / 第一份联合彩排 | 待发生 | 满足任一即“开张成立” |

## 宪法与停损

- 宪法：`docs/CHANNEL-CONSTITUTION.md`（五条；外部平台判词不改变本册状态）。
- 试点两周停损线：方法收据 ≥5；至少一次联合结算彩排或一次分片命中；`heuristic` 散文占比 <50%。未达线关停频道（文档与 receipts 留档，关频道不动账；停损不改变任何预言状态）。