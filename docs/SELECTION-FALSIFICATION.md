# 选货标准预注册 · FALSIFICATION COURT

Frozen 2026-12-05T21:06:00+08:00, before any row file was written.

本文件先于 `rows/`。任何行文件若与本文件冲突，以本文件为准；事后修改本文件须以新版本冻结并记录理由，禁止静默改写。

## S1 锚可及

行必须给出 `source_anchor`：
- 源路径、行号、**字面子串**（quote-prefix），以及源冻结时间戳；
- 若公开 PDF/DOI 未逐条核验，必须把 `pdf_equivalent_anchor` 写为 `DEBTED`，不得冒充已核验；
- 已定位材料：
  - `总的.md` 191–223（九个猜想 × CMB/21cm/GW 探针表，5σ 阈值）；
  - `总的.md` 813–830（可检验预言汇总）；
  - `总的.md` 889–899（三层可证伪性、刚性核 `(b₂,b₃)=(21,77)` 自毁开关）；
  - `领域地图.md` §四 / §十。
- `领域地图.md:6` 声明“全部内容已在 Zenodo 取得公开时间戳”，本仓只把该声明记为 `zenodo_claim`，**未逐篇核验 DOI**，挂账。

## S2 阈值可重算

行必须给出 `threshold`：
- `sigma_threshold` 固定为 5.0（源：总的.md:223）；
- `definition` 写明 `|measured − predicted| / sigma_measured` 口径；
- `recompute_script` 指向 `tools/threshold_recompute.py@HEAD`；
- `backend_declaration` 钉 Python 版本与固定 seed。

阈值重算收据是 agent 第一口活：本仓首发时所有行的 `protocol_slots.threshold_recompute_receipt = false`。

## S3 探针有真实数据时间线

`probe` 必须写明 CMB / 21cm / GW 通道、任务或数据源、`probe_status`。
- **优先**数据已在流或未来任务已确定的行——早开庭、早戏剧；
- 但若数据已解盲且被行作者看见，只能走 POST-HOC 档，禁止伪装预注册；
- 未来任务行写 `data_release_status = AWAITING_DATA`，`data_unblinding_at` 用 `FUTURE_UNOBSERVED_AS_OF_<注册时间戳>` 哨兵，不编造任务发射日期。

## S4 首批上限

首批 3–5 条。本批 4 条：FAL-0001..FAL-0004。

## POST-HOC 档规则

数据已见（或数据在注册前已解盲）的主张：
- `registration_class = POST_HOC`；
- `evidence_tier` 从 L1 降为 L2 或 L3；
- `post_hoc_reason` 必填，写明为何不能算预注册；
- checker 禁止 POST_HOC 行声称 `AWAITING_DATA + L1`。

**宪法第一条**：窗口与阈值必须先于一切数据检视冻结。事后选窗不是“瑕疵”，是翻案事由。
