# 预言行 schema · FAL v0.1

本仓最小可验单元为一条**预言行** `rows/FAL-####.json`。文件名必须等于 `prophecy_id`。

## 顶层字段

| 字段 | 类型 | 约束 |
|---|---|---|
| `prophecy_id` | string | `FAL-####` |
| `prophecy_statement` | string | 字面陈述，不得用“可能/或许”稀释 |
| `source_anchor` | object | 源路径＋行号＋`quote` 字面子串＋`source_frozen_at`；无公开 PDF 则 `pdf_equivalent_anchor = DEBTED` |
| `frozen_window` | object | **双时间戳**：`registered_at` 与 `data_unblinding_at` 必填 |
| `threshold` | object | `sigma_threshold`、`definition`、`recompute_script` |
| `probe` | object | `channel`、`mission`、`probe_status` |
| `verdict_state` | enum | `PREREGISTERED / AWAITING_DATA / ADJUDICATING / SURVIVED / FALSIFIED` |
| `registration_class` | enum | `PREREGISTERED / POST_HOC` |
| `evidence_tier` | enum | `L1 / L2 / L3`；POST_HOC 不得为 L1 |
| `post_hoc_reason` | string | POST_HOC 必填；PREREGISTERED 置空串 |
| `refutation_shape` | array | ≥2 分支，机器可判 |
| `backend_declaration` | object | 钉 Python 版本与 seed |
| `protocol_slots` | object | 四件缺失槽，键必须齐：`threshold_recompute_receipt` / `probe_watch` / `external_recompute` / `pdf_equivalent_anchor` |
| `history` | array | 第一条为注册事件，状态机转移逐条可追 |
| `preregistration_completeness` | object | 预注册完备性：`schema="fal-preregistration-completeness/v1"`、`status`、两个冻结布尔、对象计数、`unblinding_blocked`；2027-01-03T00:00:00+08:00 起 PREREGISTERED 行必填，字段存在时所有行均校验 |

## 宪法第一条的机器化

`frozen_window.registered_at` 必须早于 `frozen_window.data_unblinding_at`。

未来数据行用哨兵：
```text
data_unblinding_at = "FUTURE_UNOBSERVED_AS_OF_<registered_at>"
data_release_status = "AWAITING_DATA"
```
checker 解析哨兵中的时间戳，要求它**等于** `registered_at` 且 `data_release_status = AWAITING_DATA`——哨兵只证明“注册时尚未解盲”，不编造未来解盲日期。

POST_HOC 行若确切解盲日期不可考，写哨兵 `data_unblinding_at = "BEFORE_<registered_at>"`，并强制 `data_release_status = DATA_SEEN`、`evidence_tier ∈ {L2,L3}`、`post_hoc_reason` 非空。不得把“源文档修改时间”冒充数据解盲时间。

## 五态机

```text
PREREGISTERED → AWAITING_DATA → ADJUDICATING → SURVIVED
                                           ↘ FALSIFIED
```
`FALSIFIED` 行自动获得 math-ledger `external-refutations` 公示资格：跨栏引用 row id 与死亡证明 sha，**不复制行内容**。

## refutation_shape 最少三分支

1. 达阈值失配 → `FALSIFIED`（死亡证明）；
2. 未达阈值 → `SURVIVED` 收据，不等于证明；
3. 源撤稿或协议违例（事后选窗） → `REVERSAL` 翻案。

## 预注册完备性（preregistration_completeness）

`registration_class=PREREGISTERED` 的行在 `registered_at >= 2027-01-03T00:00:00+08:00` 时必须带该字段；更早的历史行可不带，但一旦带出即按同一规则校验。字段形状：

| 字段 | 类型 | 约束 |
|---|---|---|
| `schema` | string | 固定 `fal-preregistration-completeness/v1` |
| `status` | enum | `FULLY_FROZEN` / `INCOMPLETE_OBJECT_LIST` / `DESIGN_ONLY` |
| `numeric_threshold_frozen` | bool | 数值判据是否已冻结 |
| `object_list_frozen` | bool | 事件/对象清单是否已冻结 |
| `object_count_declared` | int/null | 注册声明的对象数 |
| `object_count_frozen` | int/null | 已冻结具体条目的对象数，不得超过声明数 |
| `unblinding_blocked` | bool | 任一判据或对象清单未冻结时必须为 `true` |
| `notes` | string | 可选说明 |

三种分型：

- `FULLY_FROZEN`：两个布尔皆 `true`、计数为正且 `frozen == declared`、`unblinding_blocked=false`，并且冻结字段自动扫描不得命中占位符标记（`Date per the rulebook`、`placeholder`、`占位符`、`TBD`、`TODO`、`待补`）。
- `INCOMPLETE_OBJECT_LIST`：数值阈值冻结、对象清单未冻结、`0 <= frozen < declared`、`unblinding_blocked=true`，且自动扫描必须在 `frozen_window/threshold/probe` 的可读字段里找到至少一处占位符标记。
- `DESIGN_ONLY`：数值判据或对象清单至少一个未冻结、`unblinding_blocked=true`；适用于只有定性设计、没有可测试数值谓词的预注册。

checker 的 `--selftest` 覆盖占位符拒收、未来行缺字段拒收、三类分型通过与拒收样例；`--poison` 保留原有事后伪装 L1 的毒例检查。
