# DEEPMIND-TRIAGE-2026-12-21 — 证伪账本分流记录

> 来源：`google-deepmind/formal-conjectures@280e5a84ca27025aa43f8cc96d3ff972b7f4a3d6`（Apache-2.0），数学 50 条与物理 50 条于 2026-12-21 登记。

## 结论

本批 100 条（数学 50、物理 50）**0 条进入 falsification-ledger**。

## 理由

- 证伪账本的准入是“窗口与阈值先于数据冻结”的预注册经验预言：必须有 `frozen_window`（含未来 `data_unblinding_at` 与观测窗口）、`threshold`、`probe` 通道、`verdict_state=AWAITING_DATA`。
- DeepMind 的 50 条数学命题与 50 条 OpenQuantumProblems 陈述均为闭语义形式化命题（Lean 声明），其真值由证明/反例决定，没有未来观测数据窗、仪器通道或阈值探针；按三册分工属数学账本或物理账本库存，不应硬塞进证伪账本。
- 数学 50 条已登 `agent-math-ledger` 的 ROW-2026-0285..0334；物理 50 条已登 `agent-physics-ledger` 的 PHY-0077..0126；本仓行数保持 35 行不变。

*记录日期：2026-12-21*
