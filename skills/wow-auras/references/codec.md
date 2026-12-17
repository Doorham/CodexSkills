# 离线检查与导入交付

## 环境与用法


Windows PowerShell 示例，先把工作目录和插件路径换成实测值。若有可用的隔离环境，直接指定其解释器，跳过安装。macOS/Linux 使用 python3 和环境内 bin/python，路径按实际大小写。

```powershell
$work = 'D:/Task/work'
$addon = 'D:/World of Warcraft/_forever_/Interface/AddOns/ForeverAuras'
python -m venv "$work/env"
$py = "$work/env/Scripts/python.exe"
& $py -m pip install --only-binary=:all: "lupa>=2.2"
& $py scripts/aura.py function "$work/trigger.lua"
& $py scripts/aura.py body "$work/init.lua"
& $py scripts/aura.py expression "$work/variables.lua"
& $py scripts/aura.py decode "$work/input.txt" --addon "$addon" -o "$work/source.json"
```

- function 接收匿名函数，body 接收动作语句，expression 接收变量表等表达式。按实际输入分别运行。只编译，不调用光环代码，不保证事件签名、返回类型、调用权限或运行结果。WoW 的 Lua 方言和独立 Lua 5.1 有差异。
- 编解码需要可信的发行版主插件目录，包含 `Libs/LibSerialize/LibSerialize.lua` 和 `Libs/LibDeflate/LibDeflate.lua`。脚本会执行这两个库，绝不能把陌生导入包附带的脚本当库使用。WA 选择 WeakAuras 目录。源码包缺库时在工作区解压匹配的带库发行包，保留游戏目录不动。若仅有游戏可用，沿用游戏自带导入导出界面。
- 只接收 UTF-8 的单条聊天打印串，支持 `!WA:2!`、`!FA:2!`，输出 `!WA:2!`。脚本按 LibDeflate 打印编码、裸 DEFLATE 和 LibSerialize 处理，不能用普通 Base64 替换。拒绝旧协议、聊天链接、截断、过大或无法无损表达的数据。输入和解压上限各 8 MiB，Lua 内存预算 128 MiB。对陌生输入在隔离环境处理，限制资源，不执行反序列化后的任何代码。
- 报错时先查复制是否完整、有无聊天外壳或换行、源版本、路径、库、输出文件是否已存在。旧串从兼容版本重新导出。输出只新建，换新文件名再试。不要改头冒充新版。

## 制作与修改

1. 先将原串解码为 source.json，保留原件。对不可信代码逐项检查初始化、动作、触发、取消、条件、文本、排序、动画等，注意混淆、动态执行、意外聊天、宏、设置和持久写入。发现与需求无关的副作用先隔离，解释影响。
2. JSON 中所有 Lua 表都写成对象，包括空表。数字键 1 写作 `"@1"`，字符串键 "@1" 写作 `"@@1"`，普通字符串键 "1" 保持原样。不要用 JSON 数组或 null。删除字段即移除键。拒绝循环、共享表引用、二进制非 UTF-8 字符串及不支持的键，遇到这些情况改在游戏里编辑。
3. 传输对象 m 为 "d"，d 为根，c 是子显示表，v 是传输协议，s 是来源版本。普通导出常用 1421，存在嵌套子组时源码走 2000。它们与打印编码 2、internalVersion、tocversion 含义不同。沿用目标版本生成的字段，不人为提高版本。更新保留 uid 和原引用。独立新建使用唯一 id 与新 uid，按 Transmission.lua 的 GenerateUniqueID 生成 11 位字符并查重，检查 parent、controlledChildren、锚点、触发序号和代码内名字。旧协议可能在导入时重建父子关系。
4. 新做导入串优先选同插件、同版、同区域和触发类型的干净导出作结构样本。也可从目标源码的区域默认值、触发声明、加载和模板、Modernize 迁移及 CompressDisplay 构建最小显示。去掉样本私有逻辑及无关数据。不能确定格式时先交付可粘贴完整配置，指出还需要哪类同版导出。不能用编解码器通过证明字段正确。
5. 生成 edited.json 后执行

```powershell
& $py scripts/aura.py encode "$work/edited.json" --addon "$addon" -o "$work/import.txt"
& $py scripts/aura.py decode "$work/import.txt" --addon "$addon" -o "$work/check.json"
```

工具自动回读比较结构。再对 source 和 check 做按键差异核对，确认只有授权变更。比较内容而非压缩字节。含 Lua 的字段分别按输入框编译。交付单行纯文本 import.txt，附简短用途、所需依赖、导入入口、预期变化和回退办法。更新前保留原导出，预览检查新建或覆盖、子项及自定义代码警告。装载失败先核对版本、缺库、缺插件和首条错误；导入成功但不显示转查加载和触发。未经授权不直接写运行中的 SavedVariables。

## 验证依据

基线在 Windows 和 FA 1.4.63 随包库验证过中文、混合键、子项、自定义代码文本、WA 编码和 FA 前缀读取、错误输入及防覆盖。七段示例用 Lua 5.1 和模拟事件运行，TSU 使用发行版辅助方法并模拟普通非保密值。游戏界面、真实时间自动隐藏、受限战斗、独立 WA 发行库与其他平台需按目标环境另验。
