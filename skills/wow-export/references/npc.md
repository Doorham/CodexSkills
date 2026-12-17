# 中文 NPC → 模型、贴图、预览

**定位**。按项目当前产品与本地 .build.info 的活动构建选择客户端。Windows 可由运行进程的 Path 查 wow.export 安装目录；recentLocal 只提供候选根。确认实际 package.json 版本。把任务放入项目素材目录的「产品 / 构建 / NPC名」，已有同构建、同外观的完整交付时先核对复用。确需新导出或上次只留下部分文件时，选用「交付」为空的新运行目录，成功后按项目约定归位。工具自行建「过程」和「交付」，工作文件不写进 Skill 或游戏目录。

**执行**。以下变量是执行端发现的真实路径和值。用 Node 20+ 和 Python 3（NumPy、Pillow）。缺少 Python 库时在任务的临时虚拟环境安装 numpy pillow。模块直读路线适配已实测的 Windows x64 wow.export 0.2.21 本地 CASC；其他版本、原生模块 ABI 不匹配或缺少本地 CASC 分块时走同版本软件的 Data、Creatures 页面。DBD 优先复用已验证适合该构建的三份表定义，放在本次「过程」目录；缺项时脚本从应用配置中的官方定义地址获取。若缺定义或 layout 不匹配，按 routes.md 核对 WoWDBDefs 当前定义，不能套其他构建的字段顺序。

```powershell
$result = node "$skill/scripts/export-npc.cjs" --app $appDir --client $clientRoot --product $product --build $build --name $npcName --run $runDir
if ($LASTEXITCODE -ne 0) { throw "导出失败，请按下方恢复路径处理" }
$stem = ($result | ConvertFrom-Json).stem
if (-not $stem) { throw "未取得本次模型名" }
python "$skill/scripts/preview-npc.py" "$runDir/交付/$stem.obj"
```

预览脚本在 OBJ 同目录写入「模型预览.jpg」，请在制作目录运行。预览失败先查同名 GLB、OBJ、MTL 和贴图，修复后单独重跑预览。只查记录或只取单项素材时直接使用对应入口。随附 NPC 脚本关闭动画导出，指定动作见 [模型与动作路线](routes.md)。

**身份和外观**。用 zhCN 的 Creature.Name_lang 精确匹配，取 Creature.DisplayID → CreatureDisplayInfo.ModelID → CreatureModelData.FileDataID。保留候选外观原始顺序与三个表的行、构建键。TextureVariationFileDataID 是外观变体，模型还可自带其他纹理；同时保留有效变体和实际导出的材质图。同名或多外观根据项目证据用 --npc-id、--display-id 指定。仍有歧义才给出具体候选。无精确命中时核对客户端语言、别名与已加载数据；Creature 可能仅含部分名字，其他同构建来源如本地 NPC 名称缓存可提供定位线索，但须注明名称来源并验证外观关联，不用近似名字交货。

**特殊外观和失败恢复**。角色定制型（ExtendedDisplayInfoID）、烘焙皮肤、装备和挂件用 Creatures 页按确切 NPC 及显示 ID 加载，检查完整外观后导出。需要 CDN 时用与目标构建匹配的数据源补本地缺块。导出器可能记录 Failed to export texture 后仍生成模型；检查本次过程日志和输出，修复实际缺图再交付。对于页面导出的材质布局或带多个附件的模型，预览脚本若无法直接读取，使用能加载完整交付模型与相对纹理的渲染工具出图，保持所选外观。

**交付**。校验 GLB 长度、网格与内嵌图像，OBJ 引用的 MTL 和材质 PNG 均可打开。预览脚本使用 OBJ 的 UV、材质和深度生成两个角度；查看预览，确认主体可辨、材质完整。若几何朝向与默认相机不合，调整视角再交付。在对话里直接显示预览，并给 GLB、独立贴图目录和 DB2 记录链接。实测覆盖 Windows x64、wow.export 0.2.21、wowf 1.60.1.71139 的本地普通 M2 路线，以及同构建中文名未命中时停止且不产出模型。角色定制型与 CDN 属于应用内接续路线。
