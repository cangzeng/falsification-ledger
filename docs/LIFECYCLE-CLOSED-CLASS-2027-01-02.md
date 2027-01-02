# 生命周期闭类与出口读数（2027-01-02）

工具：`tools/lifecycle_analysis.py`；报告：`data/lifecycle-analysis.json`。
命令：`python tools/lifecycle_analysis.py --root . --write` / `--check` / `--selftest`。

## 两层读数分开

1. **图结构闭类**：合法状态图的强连通分量（SCC）与无出边的底 SCC；分别给出含 REVERSAL 翻案边与不含翻案边两套读数。
2. **运行态滞留**：当前行实际停留状态、观测到的历史转移计数、离开 `AWAITING_DATA` 的观测出口数、已进入终态的行数、未来解盲哨兵与具体日期的分布。

## 当前读数（37 行）

- 状态分布：`AWAITING_DATA` = **37/37**（占用比例 1.0）；`SURVIVED` = 0，`FALSIFIED` = 0。
- 观测转移：共 37 次，全部为 `PREREGISTERED -> AWAITING_DATA`；离开 `AWAITING_DATA` 的观测出口 = **0**；翻案次数 = 0。
- 图结构：不含翻案边时底 SCC 为 `{SURVIVED}` 与 `{FALSIFIED}`（终态吸收类），**无任何非终态闭类**；含翻案边时底 SCC 为 `{AWAITING_DATA, ADJUDICATING, SURVIVED, FALSIFIED}`（可翻案审理类），同样不含「非终态闭类」；全部 5 个状态均可达终态。
- 因此 `AWAITING_DATA` **不是图上的闭类**，而是「占用 37/37、观测出口 0」的过渡态滞留。扫描器把它报为 `ZERO_OBSERVED_EXITS_FROM_AWAITING_DATA`，没有把等待数据误报为状态机坏死。

## 重要边界事实

- 36 行 `PREREGISTERED` 全部仍带 `FUTURE_UNOBSERVED_AS_OF_...` 哨兵；具体未来解盲日期 = 0。
- 有 **1 行** `POST_HOC`：`FAL-0004`，`data_release_status = DATA_SEEN`，`data_unblinding_at = BEFORE_...`，当前状态仍为 `AWAITING_DATA`。它不是新的预注册解盲，扫描器单列为 `POST_HOC_DATA_SEEN_LEGACY:FAL-0004`，不混入 `PREREGISTERED` 触发条件。
- `preregistration_completeness.unblinding_blocked = true` 的行 2 条：`FAL-0036`、`FAL-0037`。

## anytime-valid 证据账触发读法

触发规则写死在 `data/lifecycle-analysis.json` 的 `anytime_valid_ledger.trigger_rule`：

> `ACTIVE` if any `PREREGISTERED` row loses the `FUTURE_UNOBSERVED_AS_OF` sentinel, any row leaves `AWAITING_DATA`, or any observed history transition leaves `AWAITING_DATA`.

当前判定：**`INACTIVE`**，`trigger_reasons = []`。若只按「任意 `DATA_SEEN` 行」口径，则 `FAL-0004` 是已知遗留例外；报告同时保留该行读数，避免静默忽略。
