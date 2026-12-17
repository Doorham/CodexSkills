# 观众兴趣雷达当前状态

本文件是 `restlife-daily-topic` 唯一的雷达技术规则来源。它只判断能否标注“观众证据支持”，不决定是否交付主题；任何状态或证据问题都返回主流程执行 RestLife 编辑选题。

## 唯一生产入口

先以当前实际加载的 `SKILL.md` 所在目录作为 Skill 根目录；不得假设当前工作目录，也不得硬编码维护源、用户名或 active 路径。通过 bundled runner 取得每机状态路径：

```powershell
$runner = Join-Path $skillRoot 'scripts\audience-interest-radar\run.ps1'
$statePath = (& $runner -ShowStatePath | Select-Object -Last 1).Trim()
```

`$statePath` 默认解析到 `%LOCALAPPDATA%\RestLife\audience-interest-radar\current.json`。只读该路径；不要在 Skill 公共源／生效副本中寻找状态，不按日期查找，不读取诊断输出、`examples`、`tests` 或临时文件，也不要求人工复制、提升或修复。Skill 不修改这个文件。路径发现失败时直接返回编辑路线。

## 按需刷新与停止条件

用户明确索要今日主题时，先读取一次 `current.json`，再按以下顺序决定是否刷新：

1. 若 `current_snapshot` 是请求当日（Asia/Shanghai）的 success／partial，且通过下文结构检查，不刷新；直接判断证据资格。
2. 否则，若 `last_attempt.attempted_at` 换算到 Asia/Shanghai 后已是请求当日，且 `last_attempt.status` 为 success、partial 或 failed，不再自动调用。继续检查保留的 `current_snapshot`；不合格则返回编辑路线。该规则防止同日循环和 API 配额浪费。
3. 否则，最多调用一次唯一受控入口：

```powershell
& $runner
```

调用结束后重新读取一次 `current.json`。成功或 partial 时使用新状态；失败、非零退出或仍不可用时，不排障、不重试、不切换其他入口、不要求用户处理，直接返回编辑路线。

Skill 不手工创建、修改或修补 JSON；只有雷达程序可以维护 current。不得自动定时刷新，也不得在用户未明确索要今日主题时运行雷达。一次主题请求最多触发一次 `run.ps1`；同日后续请求由 `last_attempt` 停止重复调用。

## 状态封装

顶层必须是可解析的 JSON 对象，并包含：

- `state_schema_version`：当前支持 `1.0`；
- `last_attempt.status`：`never_run`、`success`、`partial` 或 `failed`；
- `last_attempt.attempted_at` 与安全脱敏的 `error_summary`；
- `current_snapshot`：最近一次 success／partial 的完整快照，或 null。

状态解释：

- `current_snapshot=null`：没有观众证据，立即进入编辑选题；
- `last_attempt=failed` 且存在 `current_snapshot`：最近刷新失败，但旧的最近可用快照被保留。必须披露刷新失败，并独立检查保留快照的新鲜度与证据资格；
- `last_attempt=success／partial`：仍以 `current_snapshot.run_status`、`generated_at` 和实际字段为准；
- 顶层缺失、不可解析、版本不支持或状态矛盾：不自行修复，进入编辑选题。

默认把请求当日（Asia/Shanghai）生成的快照视为新鲜。跨日快照只有已有明确的新鲜度窗口或 `00｜项目总控` 的使用决定时才能提供观众证据；否则只说明当前未使用新鲜观众证据并进入编辑选题。入口始终是同一个 `current.json`，日期只用于判断证据年龄。

## current_snapshot 结构检查

要提供观众证据，快照必须同时满足：

- `output_contract.content_type` 为 `audience_desire_motif_candidates`；
- `output_contract.does_not_generate_daily_topic` 与 `long_and_short_separated` 为 true；
- `run_status.status` 为 `success` 或 `partial`，完成查询数大于 0；
- `run_stats.configured_query_count`、`completed_query_count`、`search_failures`、`comment_failures` 存在且一致；
- `segments.long_video` 与 `segments.short_video` 均存在，每栏都有 `candidates` 与 `rejected_candidates`；
- `generated_at`、市场、语言和时间尺度可核对。

`partial` 必须披露查询和评论失败范围，并把候选 confidence 降一级：high 按 medium，medium 按 low。降级后只有 medium/high 才可能提供观众证据。

## 候选证据资格

长视频与短视频分别检查，不因母题名称相同自动合并。候选必须全部满足：

- 位于 `candidates`，不在 `rejected_candidates`；
- 经 partial 降级后 confidence 为 medium 或 high；
- `desire_comment_evidence.desire_comment_count` 至少为 1，且计数与短摘录可核对；
- `recent_performance.support_video_count` 至少为 2；后续 schema 若更严格，从其规定；
- `recent_performance.multi_query_support_video_count` 至少为 1；
- `score_components.cross_query_support.normalized` 大于 0，并可核对代表视频覆盖查询数、重复命中视频数与代表视频数；
- `support_videos[*].query_ids` 能证明代表视频的真实跨查询支持；
- 每条 `support_videos[*].noise_flags` 都不含硬噪声。

硬噪声包括 `plot_conflict`、`ai_concept`、`duplicate_title`、`possible_repost`、`music_ambient`、`accidental_keyword`、`bulk_ultra_short`、`garden_ultra_short`、`farm_equipment_demo`、`non_residential_context`，以及后续 schema 明确加入的硬噪声。

候选级 `noise_flags` 是整个母题池的过滤／诊断计数，必须披露，但不能因非空就直接否决候选。只有分母明确时才计算污染比例并用于降级；它不能覆盖 confidence、愿望评论、代表视频跨查询支持和逐条硬噪声门槛。

`rejected_candidates` 永远只用于解释淘汰原因，不得重新评分、补理由或复活。不得用趋势网站、播放量、新鲜度、审美偏好或编辑判断补齐数据门槛。

## 返回主流程的结论

只返回以下两种数据结论之一：

1. **观众证据支持**：记录 current 路径、快照 `generated_at`、last_attempt、run_status、采用分栏、候选与降级后 confidence、愿望评论、代表视频跨查询支持、噪声审查及 partial 失败范围。
2. **当前未使用新鲜观众证据**：简述缺文件、null、刷新失败、过期、结构不合格、零候选、仅 low 或证据不足等原因，不输出修复要求。

无论返回哪一种，主流程都必须当次给出唯一主题。第二种结论自动使用 RestLife 编辑选题；无需用户处理 `current.json`、授权旧数据或选择降级路线。首次回复只显示选题路线、证据标签和必要的一句说明，不展开完整技术审计表。
