# 资料索引与更新路线

以下是插件维护团队和分支作者的一手资料。FA 是独立分支。游戏 API 的权限由客户端决定。版本不符时先看目标安装包、对应发布标签和项目更新日志。当前主分支可能早于或晚于已安装发行包。

## WeakAuras

[项目仓库](https://github.com/WeakAuras/WeakAuras2) · [发行记录](https://github.com/WeakAuras/WeakAuras2/releases) · [Wiki 首页](https://github.com/WeakAuras/WeakAuras2/wiki)

- [Custom Triggers](https://github.com/WeakAuras/WeakAuras2/wiki/Custom-Triggers) 对照 事件、取消触发、单位过滤与监听
- [Trigger State Updater (TSU)](https://github.com/WeakAuras/WeakAuras2/wiki/Trigger-State-Updater-%28TSU%29) 对照 状态字段、克隆和变量声明
- [aura_env](https://github.com/WeakAuras/WeakAuras2/wiki/aura_env) 对照 运行环境、动态状态与保存
- [Custom Code Blocks](https://github.com/WeakAuras/WeakAuras2/wiki/Custom-Code-Blocks) 对照 输入框签名和返回类型
- [Custom Actions](https://github.com/WeakAuras/WeakAuras2/wiki/Custom-Actions) 对照 初始化、显示和隐藏
- [Dynamic Information](https://github.com/WeakAuras/WeakAuras2/wiki/Dynamic-Information) 对照 进度与覆盖段
- [Text Replacements](https://github.com/WeakAuras/WeakAuras2/wiki/Text-Replacements) 对照 替换符和自定义文本
- [Custom Options](https://github.com/WeakAuras/WeakAuras2/wiki/Custom-Options) 对照 作者选项与配置键
- [Custom Dynamic Group](https://github.com/WeakAuras/WeakAuras2/wiki/Custom-Dynamic-Group) 对照 子项数据、排序、增长与更新依赖
- [Custom Animation Functions](https://github.com/WeakAuras/WeakAuras2/wiki/Custom-Animation-Functions) 对照 位移、缩放、透明度和颜色
- [Useful variables and functions within WeakAuras](https://github.com/WeakAuras/WeakAuras2/wiki/Useful-variables-and-functions-within-WeakAuras) 对照 辅助函数、单位迭代与自定义事件

[WA 核心源码](https://github.com/WeakAuras/WeakAuras2/tree/main/WeakAuras) 内按 GenericTrigger.lua、TSUHelpers.lua、AuraEnvironment.lua、RegionTypes/DynamicGroup.lua、Transmission.lua 查调用方。动态组排序以实际插入方向为准，搜索 `self.sortFunc(regionData, otherRegionData)` 并顺读移动分支。

## ForeverAuras

[作者仓库与 FAQ](https://github.com/neroxrw/foreverauras) · [版本变更](https://github.com/neroxrw/foreverauras/blob/main/CHANGELOG.MD) · [项目发行包](https://www.curseforge.com/wow/addons/foreverauras) · [问题跟踪](https://github.com/neroxrw/foreverauras/issues)

核对基线为 2026-12-15，FA 1.4.63。对照过 GitHub 和安装包中的 TSUHelpers、AuraEnvironment、SecretAuraTrigger、BlizzardAuraDisplay、CooldownViewerTrigger、Modernize 六份实现。以下路径相对于[主插件目录](https://github.com/neroxrw/foreverauras/tree/main/ForeverAuras)，设置项另查 [ForeverAurasOptions](https://github.com/neroxrw/foreverauras/tree/main/ForeverAurasOptions)。

| 现象 | 先定位 | 核对内容 |
|---|---|---|
| 兼容名称、接口 | Init.lua、ForeverAuras.toc、ForeverAuras.lua | 全局表、Interface、InternalVersion |
| 自定义代码与事件 | AuraEnvironment.lua、GenericTrigger.lua | FakeWeakAuras、ScanEvents、force_events、statesParameter、参数顺序及注册限制 |
| 克隆残留 | TSUHelpers.lua | fixMissingFields、replaceOrUpdate、RemoveAll、SetChanged |
| 现代光环不显示 | SecretAuraTrigger.lua、BlizzardAuraDisplay.lua、选项 AuraTriggerOptions.lua | 候选单位、过滤适用性、Found 与 Missing、计时和群体结果 |
| 条件滞后 | 选项 ConditionOptions.lua、BlizzardAuraDisplay.lua | 搜索 restrictions、Aura Active，区分活动图标与缺失外观 |
| CDM 不匹配 | CooldownViewerTrigger.lua、CDMAuraProgress.lua、CDMSetup.lua | 目录、来源、精确 ID、布局和游戏绘制进度 |
| 数据迁移 | Transmission.lua、Modernize.lua | DisplayToString、StringToTable、CompressDisplay、协议和版本迁移 |

## 维护方式

先看目标版本到当前版本之间与任务相关的变更，再查同一功能的设置控件、运行时代码和实际返回。发布页与同名仓库冲突时用项目编号、Source 链接和实物核对。仓库访问失败可按路径取 GitHub Raw 单文件，Wiki 原文路径为 `https://raw.githubusercontent.com/wiki/WeakAuras/WeakAuras2/页面名.md`。无法联网时用本地安装代码并注明版本。Issue 是复现线索，只有已合入且目标版本包含的变更才作为行为依据。
