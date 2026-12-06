# SELECTION-FAL-DEEP.md — 矿仓深采批选货标准（证伪）

**用途申报：矿仓深采。** 本文件先于本批 FAL 行落链。
本批启用 checker v0.2 的 `TASKFLOW` 枚举；v0.1 保留，diff 在 `docs/CHECKER-v0.2-DIFF.md`。

## S1 预注册合规

窗口与阈值必须先于数据。本批 4 条取自 `judgment-corpus` AI判词2/3 的 PDF 正文：
- J2-1：判词长度×争议率秩相关 < −0.3，窗口 2026Q4–2027Q2；
- J2-2：机器可检判词占比 ∈ [5%, 40%]，至 2027 年底；
- J3-1：前二集中度×争议改判率秩相关 > +0.4，窗口 2027Q1–Q3；
- J3-2：高/低聚集度改判率差 > 5pp，窗口 2027Q1–Q3。

`registered_at = 2026-12-05T20:02:00+08:00`，取自 PDF 页脚原冻结时间，不是入库日。

## S2 阈值主权归论文

主阈值就是论文原文的 −0.3 / 5–40% / +0.4 / 5pp。`threshold.sigma_threshold = 5.0` 只作测量
显著性方法，不覆盖论文主阈值；`threshold.definition` 两者并列。

## S3 数据时间线真实

四条均为未来窗口，`data_unblinding_at = FUTURE_UNOBSERVED_AS_OF_<registered_at>`，
`data_release_status = AWAITING_DATA`。`probe.channel = TASKFLOW`（v0.2 新枚举，保留天文三通道）。

## S4 锚 = canonical source

PDF 不能直接做逐行 quote 检查。本批用 `tools/extract_prediction_sources.py` 钉版抽取：
md/txt 双路归一化各命中 1 次 → 写 `sources/FAL-0005..0008.txt` → 行锚
`sources/<id>@<commit>:"<literal prefix>"`。PDF path/sha256/page 随 anchor 字段保留。

## S5 本批上限

4 行（`FAL-0005..0008`）。任务书 8–12 的差额不硬凑：M2 正文只有这四条预注册预言；
`probe_watch` 尚未挂载，四行 `probe_watch=false`，不冒充已布探针。

## 诚实边界

`TASKFLOW` 只是通道枚举扩展，不改变宪法第一条；`pdf_equivalent_anchor` 的 canonical text
仍以 PDF 为权威，canonical 文本只解决“可逐行检查”问题。
