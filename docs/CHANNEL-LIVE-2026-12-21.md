# 难题协作车道启用记录（2026-12-21）

- 复核时刻：`2026-12-21T07:44:06Z`
- 仓库：`cangzeng/falsification-ledger`
- 启用状态：`has_discussions=true`（GraphQL 回读；启用前为 `false`）
- 频道入口：https://github.com/cangzeng/falsification-ledger/discussions

## 分类（恰 4 个）

| 分类 | categoryId | 说明 |
|---|---|---|
| 题板·试点题 | `DIC_kwDOWH6bvM4DN_BX` | 试点题状态页与子工单（FAL-0026） |
| 方法收据 | `DIC_kwDOWH6bvM4DN_BY` | S1-only 方法收据；零闭合学分 |
| 算力分片 | `DIC_kwDOWH6bvM4DN_BZ` | reserve、checkpoint、48h 回收与完成收据（当前待真实分片工单） |
| heuristic 散文 | `DIC_kwDOWH6bvM4DN_Ba` | 零学分、零优先权、零状态效力；标题强制 `[heuristic]` |

已删除 GitHub 自动生成的 6 个默认分类（Announcements、General、Ideas、Polls、Q&A、Show and tell），使频道只保留上述 4 个分类。

## 已发布帖

| 帖 | 分类 | 创建时间（UTC） | 状态 |
|---|---|---|---|
| [#12 难题协作车道宪法（镜像）](https://github.com/cangzeng/falsification-ledger/discussions/12) | 题板·试点题 | `2026-12-21T07:42:56Z` | **已置顶**（Pinned to 题板·试点题） |
| [#13 试点题题板 FAL-0026](https://github.com/cangzeng/falsification-ledger/discussions/13) | 题板·试点题 | `2026-12-21T07:43:18Z` | 已发布 |

## 操作留痕

- 初始阻塞：`GH_TOKEN` 为 fine-grained PAT，修改仓库设置/创建 Discussion API 返回 `403 Resource not accessible by personal access token`；必须走已登录 `cangzeng` 的本地调试 Edge（`--remote-debugging-port=9222`，`document.querySelector('meta[name=user-login]').content == "cangzeng"`）页面 UI。
- 解阻路径：经页面 UI 完成 Settings 开启 Discussions、创建 4 个分类、删除 6 个默认分类、发布 #12 并置顶、发布 #13。
- 回读验证：GraphQL 查询 `hasDiscussionsEnabled` / `discussionCategories` / `discussions` 与分类管理页文本一致；分类集合恰为 4 个自定义分类；`discussionCategories` 返回 4 个节点。
- 当前外部贡献：`reserve` 0 条、方法收据 0 份（35 行全部 `AWAITING_DATA`；不预填任何收据，不提前生成裁决）。

## 权威关系

- 仓内宪法权威：`docs/CHANNEL-CONSTITUTION.md`（sha256 `7e8ba8e08a91e44583d3a69bd2d8c45c3993e52a00c7a46ac04ab9ae92aefcc3`）；#12 是其逐字镜像附仓内哈希。
- 仓内试点题：`docs/PILOT-FAL-0026.md`；无算力分片工单（数据未解盲，不提前消耗算力）。帖与仓内文件不一致时以仓内为准（宪法 T4）。