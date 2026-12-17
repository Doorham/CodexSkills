# 08 · 来源、证据与核验范围

本轮访问日期：**2026-10-27**。只以官方产品文档和可追溯社区 Skill/指南完善方法；私人作品不进入证据。读取资料不等于生成或听审。

## 证据标签

| 标签 | 能证明什么 |
|---|---|
| official | 所读官方文档直接说明的能力、限制或控制项 |
| official-informed | 根据官方能力设计的操作方案，具体效果仍需验证 |
| community-guidance | 社区 Skill 或指南的建议，没有充分对照结果 |
| community-tested | 原始公开来源具备版本、条件、操作与结果，且已读取这些证据 |
| working-hypothesis | 本地试写、参数或推测，尚未验证效果 |
| legacy | 旧模型或旧界面的资料，当前适用性另核对 |

社区作者自称“实测”不足以自动升级证据。推测内部机制不当事实；静态检查不能提高音乐效果证据等级。

## 已读取的官方正文

| 来源 | 本轮核对的内容 | 使用边界 |
|---|---|---|
| [v6 公告](https://suno.com/blog/introducing-v6) | 三模型定位、多模态及自然语言编辑 | 发布于 2026-09-09，不代表所有入口当前截图 |
| [v6 FAQ](https://help.suno.com/en/articles/13924481) | 可用套餐、旧模型、Variety、Max Mode、普通生成 credits | Max 更贵但未给固定倍率，多视觉输入可能加费 |
| [时长](https://help.suno.com/en/articles/13924929) | 三模型单次最长 8 分钟及 Extend | 最长能力不保证精确目标长度 |
| [Creative Sliders](https://help.suno.com/en/articles/6141377) | Weirdness、Style Influence、Audio Influence 定义 | 2025-06-03 旧文，当前是否显示按界面 |
| [Exclude](https://help.suno.com/en/articles/3161921) | Custom Advanced Options 的排除入口 | 无“最多三项”或“超过就忽略”的官方结论 |
| [Replace Section](https://help.suno.com/en/articles/3271873) | 拖选、改词、两个候选、新 Whole Song | 文章注明 Pro/Premier，实际界面另核对 |
| [Extend](https://help.suno.com/en/articles/2409601) | 续接点、新内容、Get Whole Song | 拼接仍需回听连续性 |
| [Cover](https://help.suno.com/en/articles/2872257) | 换风格保旋律、自己创建的歌曲 | 2024 年旧文，首发免费批次不当当前优惠 |
| [Remaster](https://help.suno.com/en/articles/8105281) | Subtle / Normal / High，较高强度可改音乐与人声 | 不承诺只改音质、不改演唱 |
| [Stems](https://help.suno.com/en/articles/13925185) | Auto Split / Split from Mix / Advanced Split | 拆分模式有套餐和 credits 差异，操作前看界面 |

## 已读取的社区正文

- [MJorgin / Suno v6 Songwriter](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/SKILL.md)：任务分流、分开音乐与歌词、局部编辑、证据边界；许可与署名保留于 NOTICE。
- 该 Skill 的 [prompt-patterns](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/prompt-patterns.md)、[Chinese Lyrics](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/chinese-lyrics.md)、[edit-and-mashup](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/edit-and-mashup.md)、[quality-checklist](https://github.com/MJorgin/suno-v6-cookbook/blob/main/agents/skills/suno-v6-songwriter/references/quality-checklist.md)：用于四层表达、中文口语与呼吸、来源角色及局部修改。标签为 community-guidance，不称为已验证配方。
- [eas4ai / Meta Tags Guide](https://github.com/eas4ai/suno_ai_meta_tags_guide)：读取结构、标签位置、声音类别和工作流相关章节。它是社区指南，不能证明每个标签在当前版本有同样成功率。
- [bitwize-music-studio / claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills)：读取项目 README，了解歌词、提示词、后期模块的分工。具体子 Skill 正文未在本轮读取，不据此声称其具体规则已核验，不继承安装、MCP 或多代理流程。

## 尚未复核的既有资料

[mttkllr/suno-field-guide](https://github.com/mttkllr/suno-field-guide)、[daveshap/suno](https://github.com/daveshap/suno)仅保留来源溯源入口。本轮没有逐条复核其中的测试，既有特定时间阈值、EQ 数值、强弱标签和内部机制说法不作为现行事实。

原有零散社媒观察不作为本版的规则依据；需要重要经验时回到其原始内容核对版本、条件和结果，不为补充来源制造测试次数、评分或确认记录。

## 引用与更新

说明“文档事实 / 社区建议 / 未实测试写”，链接到直接支持该项的原文。页面与界面冲突时记录具体差异，不擅自选一个写成全局事实；只有差异确实影响当次使用才问用户。更新流程见 [10](10-maintenance.md)。
