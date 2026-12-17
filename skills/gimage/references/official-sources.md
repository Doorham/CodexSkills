# 官方来源与维护

本包版本：2.6.2。2026-12-14 对照图像生成指南和生成、编辑 API 参考核验了 [GIF 参数](api-params.md#按需使用的输出与编辑能力)，未发起生成请求。2.6 其余选型与参数核验日期：2026-11-13；实操学习机制更新日期：2026-10-20。独立 Skill 名称继续为 `gimage`，不是图像生成模型版本号。

| 来源 | 用途 |
|---|---|
| [GPT Image 提示词指南](https://developers.openai.com/api/docs/guides/image-prompting) | 2.6/2.5 提示词方法、选型与结果检查 |
| [图像生成说明](https://developers.openai.com/api/docs/guides/image-generation) | 输出能力、旧型号差异和限制 |
| [生成 API](https://developers.openai.com/api/reference/resources/images/methods/generate) | 参数和尺寸约束 |
| [编辑 API](https://developers.openai.com/api/reference/resources/images/methods/edit) | 编辑字段支持范围 |
| [2.6 Sunburst](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst)、[2.6 Flare](https://developers.openai.com/api/docs/models/gpt-image-2.6-flare) | 2.6 型号与定位 |
| [Sunburst](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst)、[Flare](https://developers.openai.com/api/docs/models/gpt-image-2.5-flare) | 完整型号与定位 |
| [图像生成工具](https://developers.openai.com/api/docs/guides/tools-image-generation) | Responses API的工具模型字段 |
| [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) | 精简触发描述、按需读取、减少过细流程 |
| [Using GPT-6](https://developers.openai.com/api/docs/guides/latest-model) | 排查含混或冲突指令、明确用户要求优先 |
| [Build skills](https://learn.chatgpt.com/docs/build-skills) | Skill目录与元数据结构 |

官方关于旧 Skill 的建议是审查其内容，不是按创建时所用模型一律判废。本包用官方方法替换旧通用口诀，保留用户约定与案例标注；这项取舍属于本次维护实施，不冒称官方要求删除知识库。

用户要求重新核查、迁移或交付依赖新能力时，查当前官方页面，更新受影响内容及核验日期。普通写词直接使用已核验资料。发现文档不明确时记录未知项，不用社区推测补成确定能力。

本用户已授权在真实使用中持续收集反馈、保存案例并改进后续配合，执行方式见 [案例约定](case-annotations.md)。这是本地使用约定，不冒称官方要求，也不代表已完成各主模型的实测认证。

日常积累仅更新当前任务所属案例与相关偏好，不顺手改全局指令、其他项目知识库、平台配置或生成已有素材。案例使用相对引用；搬运至其他设备时须携带实际文件，或保留该任务可访问的既有知识库入口。仅把本包交给另一台设备，不等于外部案例已经随包转移。
