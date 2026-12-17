# SPEC · 通用证据条目契约

本文件定义社区公开音乐测试如何登记、如何区分局部效果与整体结论。契约和索引独立于任何具体作品；清退条目不删除通用字段、结构与验收方法。

机器可读字段见 [schema](knowledge/schema.json)，登记入口见 [index](knowledge/index.md)。产品与方法来源清单仍统一在 [08](references/08-sources-and-evidence.md)，不复制一份事实库。

## 收录边界

仅收录有可追溯原始来源的社区 Skill、公开测试或官方示例。没有真实结果的本地 prompt 示范留在 examples/references，不冒充测试案例。私人作品及其名称、参数、认可记录与衍生模板不进入本库。

## 目录与 ID

```text
knowledge/
  index.md
  schema.json
  cases/<ID>/entry.md      # 仅有合格来源后建立
```

ID 为 P/N 加两位编号和简短小写后缀。P 表示存在可继承的正向属性，N 表示主要登记负向问题；partial 可用 P 或 N，但须解释具体维度。ID 不代表整首歌曲验收。没有合格条目时索引可为空，不为凑数量补案例。

## 必填 front matter

- id、title：唯一内部 ID 与公开来源中的原名；不编造作品名。
- verdict：positive / negative / partial，只说明本条主要结论。
- dimensions：arrangement、structure、timbre、vocal、lyrics、mix、originality 中至少一项有依据的判定；未知用 unrated。
- evidence：按 08 分级，资料引用不自动获得 community-tested。
- snapshot：核对日期。
- source：原始公开页面或官方文档链接；没有来源只能列作待查线索，不能登记为合格证据。

可选：audio（路径或链接、时长、SHA256）、params、bpm、key、language、inherit、do_not_inherit、applies_to、open_questions。未知可选字段不填写，并在正文缺口解释；不以伪造值通过 schema。

## 正文结构

1. 对象与证据：来源 URL、具体片段、输入与输出的对应关系；有可用音频时填链接、时长、哈希，缺失就说明。
2. 条件：实际模型、参数、歌词/Style/Exclude、任务和版本；未公开者标未知。
3. 判定依据：原始报告的具体观察、日期和范围；区分来源自述与本次实际听查。
4. 应继承：每条对应可操作方法，不从一个属性推断整套成功。
5. 不应误继承：单曲参数、固定配器、特定题材与其他无证据的维度。
6. 适用范围：什么条件下可参考，什么条件尚未覆盖。
7. 缺口：尚未听查、对照不充分、参数缺失等。

## 验收

- ID 唯一，维度结论能追溯到具体证据；没有结论的维度不代填。
- source 必填且指向原始材料，证据级别与条件匹配。
- schema 通过只证明字段有效，不证明音乐效果或来源结论正确。
- 每条继承项能落实为操作；局部反馈不泛化为全部歌曲规则。
- 音频、参数、用户或作者反馈不编造；缺失保留在正文。
- 公开资料的引用与许可保留，未取得可复制原件时只放链接。

## 从证据到提示词

把本次相关的声音特征写入 Style，把确实不要的声音写入独立 Exclude。需要的段落变化写局部 cue；不是每段都要乐器指派、升调或静默。保留完整需求与当前素材分工，证据条目本身不是可直接粘贴的 prompt。
