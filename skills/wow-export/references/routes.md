# 0.2.21 源码与操作索引

[官方发行版](https://github.com/Kruithne/wow.export/releases/tag/0.2.21) · [各功能页源码](https://github.com/Kruithne/wow.export/tree/0.2.21/src/js/modules) · [客户端读取与索引](https://github.com/Kruithne/wow.export/tree/0.2.21/src/js/casc)

| 需求 | 定位与执行 | 核对 |
|---|---|---|
| 查技能、物品、地区、种族等记录 | Data 页按表名过滤，再在表内按名称或 ID 过滤。技能名可从 SpellName、物品文本从 ItemSparse、地区从 AreaTable 开始；按实际构建核字段。必要时选行复制 CSV 或导出后按键联查。 | 区分记录 ID、模型显示 ID、FileDataID。行过滤、行选中与整表导出分别控制。tab_data.js 的显示层对 BigInt 做 Number 转换，大整数精确匹配需回到原始表验证。 |
| 生物、人物、装备及建筑模型 | 已知角色或物品先看 Creatures、Characters、Items 的可用选择；已知文件进 Models。选择目标皮肤、装备外观、动画与导出格式。通用模型可选 glTF，静态几何可用 OBJ。 | 同模多皮肤时核对显示 ID 与材质。按需附 .bin、贴图或 .mtl，维持引用相对路径。需要原始 M2、WMO 时用原文件导出，并按用途补齐依赖。 |
| 图标、界面与贴图 | Textures 页按路径或文件树定位；需要可打开图像时选 PNG。需要原始 BLP 等文件时进 Raw，选择条目后 Export Selected。 | 用文件签名、尺寸和实际格式核对。图集内小图先核区域，整张图集与单独图标分别交付。 |
| 语音、音乐、音效、视频、字体、文本 | Audio、Videos、Fonts、Text 或 Raw 页按目标类型定位。给定 SoundKit 时先在 SoundKitEntry 查关联 FileDataID，可有多个变体。语音核语言。 | 保留真实封装；要指定播放格式时从导出原件转换并核实。有 ID 无文件名时仍保留 ID 与关联证据。 |
| 地图与场景 | 二维区域图看 Zones；三维地形看 Maps，选地图再选地块，按需导出地形、对象和放置数据。先从目标地点确认地图与瓦片范围。 | 导出的 ADT 地块、WMO 建筑、M2 摆件与区域图是不同对象；核对放置数据与各依赖文件。 |
| 历史 MPQ | Legacy 的 Files、Data、Textures、Audio 等入口取决于安装类型。单档读取脚本使用官方 MPQArchive.extractFile；档内路径用反斜杠规范化。 | 遇到缺项，检查语言包、资料片包、补丁覆盖。上游读取器不支持部分 ADPCM 压缩，遇到失败可换支持该压缩的读取器并注明。 |

指定角色动作时，先核对目标构建、旧式或高清模型、性别与变体。表情动作可从 Emotes.AnimID 定位，再查各自 M2 或关联骨架的序列。沿 aliasNext 解析别名并按需加载外部动画。通过应用导出带骨架动画的 GLB 或 glTF。若包含多个动作，在制作副本里按需求保留指定片段。回读时核对动作数、时长、蒙皮变形和道具是否另需挂接。

经典服 1.15.9.70576 的旧式人类男女挖矿曾用任务临时脚本提取，并在 Blender 3.6 验证导入、蒙皮关联和骨骼随时间变化。该脚本未随 Skill 分发，动作编号和时长需按目标版本重查。

DB2 打不开时先看当前表加载成功提示和行数，核构建、DBD 表定义、locale 及运行日志。选表失败后界面可能保留上次表格，不能引用旧行。CASC 资源缺失时分清本地未下载、CDN 访问失败、文件未命名及加密等情况，保留实际错误。程序版本变化时按对应 tag 检查同名模块。

[DB2 页面](https://github.com/Kruithne/wow.export/blob/0.2.21/src/js/modules/tab_data.js) · [Raw 导出](https://github.com/Kruithne/wow.export/blob/0.2.21/src/js/modules/tab_raw.js) · [音频关联](https://github.com/Kruithne/wow.export/blob/0.2.21/src/js/modules/tab_audio.js) · [MPQ 读取器和分发源码](https://github.com/Kruithne/wow.export/tree/0.2.21/src/js/mpq)。随附的五个上游 JS 文件按 scripts/upstream/LICENSE 分发。
