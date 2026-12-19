# 预注册选货标准 · FALSIFICATION COURT · 内审预言支线（LEDGER-INTERNAL）

Frozen 2026-12-19T06:00:00Z, before any LEDGER-INTERNAL row file was written.

本文件是 `SELECTION-FALSIFICATION.md`（外井通道：CMB / 21cm / GW / TASKFLOW）之外的
**第二条选货支线**，不修改原文件的任何条款；只登记“自家账本的内审预言”。

## I1 锚可及（本地冻结源）

- 每条预言必须先写入 `sources/INTERNAL-PREDICTIONS-<date>.md` 的独立一行；
- `source_anchor.path` 指向该本地文件，`line` 为行号，`quote` 为该行字面子串；
- `source_frozen_at` 早于 `frozen_window.registered_at`。

## I2 阈值可判定

- 预言必须是**二元机器谓词**，且判据写进 `probe.metric / probe.comparator / probe.target`；
- `tools/ledger_probe.py` 按谓词读取三个账本的当前状态，输出 metric 数值；
- `sigma_threshold` 固定写 5.0，但仅作为本法院的受理/记账惯例；本支线的判决以二元谓词是否成立为准
  （与 FAL-0005 的“5σ 是测量惯例、不是主阈值”同一口径）。

## I3 探针有真实数据时间线

- 每条必须在 `frozen_window.observation_window` 写出固定截止时刻；
- `data_release_status = AWAITING_DATA`；
- `data_unblinding_at` 用哨兵 `FUTURE_UNOBSERVED_AS_OF_<registered_at>`，禁止编造未来读数；
- 预言只可引用注册时**已经存在**的指标（基线写入 `probe.registered_baseline`），不得把已看见的结果伪装成预言。

## I4 首批上限

首批 10 条：`FAL-0014..FAL-0023`，全部 `channel = LEDGER-INTERNAL`、`PREREGISTERED`、`L1`。
本支线不产生外部需求证据；它只把账本自身的后续读数变成可证伪的赌。