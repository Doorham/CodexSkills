---
name: ae-character-lighting
description: 在 After Effects 中用 Surehand 为 Puppet 角色配光、调色并合成到背景，处理轮廓光、地面投影和景深。绑定与表演交给 ae-puppet-animation。
metadata:
  version: "1.0.0"
---

# AE 角色配光与融合

以下方法可用于用户已有的合成。具体素材、灯光参数和效果栈按当前工程重测。


把已经做好表演的角色放进背景里：先让角色的明暗冷暖和背景一致，再加会发散的轮廓光和地面投影，最后处理景深。只管光影与合成，不改绑定和表演；绑定、小包、道标、表演节奏见 `ae-puppet-animation`，工程规范见该技能的 [工程规范](../ae-puppet-animation/references/project-standards.md)。

## 实际配光或合成前

1. 只查方法不启动 AE。实际配光按 [Surehand 连接流程](../surehand-ae/SKILL.md#桌面-ae-的识别与连接) 复用桌面版或等它启动。后台进程不算桌面版；确认未开时自行正常启动一次。用 `ae_status` 核对实例、工程完整路径和权限，再读取目标合成、角色小包、道标和用户手调效果。改用户工程沿用指定工作副本（默认 `<名>_Claude.aep`），写入前核对完整路径，保留用户未保存的修改。同角色同标签色成组，一个角色一个道标。共用细节见[工程规范](../ae-puppet-animation/references/project-standards.md)。
3. 已有背景直接用。只在明确委托生成背景时进入生图流程。先看背景：光源在哪、多高、什么颜色；背景里现有阴影多深、多虚；地面线在哪。

## 规则

1. 角色底子：在角色层自己的效果栈里用四色渐变（相乘，头部暖 → 脚底冷暗），不用外部纯色 + 轨道遮罩（边缘会留亮圈）；色相/饱和度约 −25；不加高斯模糊（景深走 QD 流程）。
2. 轮廓光：复制角色层、相加：填充黑 → Shadow Studio 2 内阴影 → **两道线性擦除**（一道从受光侧往暗面渐隐，一道从腰部往下渐隐、不照到脚）→ Deep Glow 发散。
3. 轮廓光方向来自光源：角色移动时，Shadow Studio 角度、线性擦除角度、亮边强度都按光源位置打关键帧。
4. 地面阴影只用 Red Giant Shadow（离角色越远越虚），混合模式“背后”，压在身体下面；不用复制层倒置、不加椭圆或纯色接触阴影；每个角色只有一种地面阴影。
5. 阴影深浅虚实参照背景；投影轴放进袍底里面，让袍底整面压在影子上（“根”）。
6. 光影层都放在本角色那一组、用本角色的标签色。
7. 写入异常先按[验证与保留现场](../ae-puppet-animation/references/mcp-workflow.md#验证与保留现场)查执行状态和已写对象，核实前不重试、撤销或修复。
8. 改完先[回读目标效果](references/current-method.md#检查)，再经过摄像机合成渲染检查：边缘、接地、亮边方向、全程跟随；如实说明只看了静帧还是回放过。

## 按需读取

| 任务 | 读取 |
|---|---|
| 给角色配光、轮廓光、投影 | [当前方法](references/current-method.md) |
| 需要写实背景、把背景放进场景 | [背景生成与放置](references/plate.md) |
| 景深、虚实 | [QD 深度与景深](references/depth-of-field.md) |
| 纠正历史与原话 | `ae-puppet-animation` 的 [正负例](../ae-puppet-animation/references/positive-negative.md)（N22–N24）与 `knowledge/metadata.json`（F72–F80、F82） |

## 依赖插件

按本次效果核实 Shadow Studio 2、Deep Glow v1（Plugin Everything）、Red Giant Shadow 及所需景深插件。缺插件或许可异常时说明受影响的层和交付，保留原效果与可用部分，不自行换插件。曾出现 Deep Glow 显示 Unlicensed 的情况，按当前机器实际渲染核对水印。
