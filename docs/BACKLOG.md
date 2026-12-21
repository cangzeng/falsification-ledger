# BACKLOG（本仓不排期，仅登记触发器）

## B-1 cnet-protocol 立项（v0.4 邻位）

第一客户：**跨仓 schema 漂移 lint**。
立项证据：physics 四字段 `frozen_window / tolerance_band / direction_stipulations / cut_registration` 与 math v0.4 草案三字段长期靠手工对齐；定义无主，漂移必然复发。本仓只登记，不施工。

## B-2 time-algebra 触发器

触发条件：求解者显式请求，或 18 个时间系列稿成熟到可冻结窗口。不排期，不预注册行。

## B-3 FAL-0001 的 Windows 绝对路径锚点（杂项 / 账本卫生）

`rows/FAL-0001.json.source_anchor.path` 固定为 `F:/投稿/101/物理/555/总的.md`（line 831），这是登记处本机绝对路径，clean clone 到其他机器或 CI 时不可达；外部 agent 已在两轮 clean-clone 复现中报告 `checker/check_fal_v04.py` 在此路径上提前退出。
不修改已冻结行与已签发引用；触发条件：下一次对 FAL-0001 的授案修订，或跨仓 clean-clone 门禁统一迁移窗口——将锚点改为仓内冻结引文/快照并同步 checker（历史行不改写）。
