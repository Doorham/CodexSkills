# 场景规模、体块与配色

先从镜头里找出实际要交代的关系。场景范围、物件细节、人物占位可以分别选择。下文 `K` 指 `bx_kits`。

## 镜头需要搭到哪里

- 根据主体和相机的活动范围决定搭景边界，纳入会影响构图、尺度、视线或运动的场景元素。
- 画外空间参与叙事时，补出相关的来向、去向或遮挡层次。跟拍需要显示移动距离时，可保留固定地标。

- 群演、车流和额外街区按剧情、明确的环境密度或镜头纵深需要加入。群演也可以承担遮挡、分流、引导视线等表演任务。`K.crowd` 可用 `keep_clear` 给指定时段和区域留空，已有行人或车流可用 `K.mark_extra` 标识。
- 多镜共用一套空间位置，镜头数、时长和画幅取自分镜与实际动作。仅在明确使用场景预算时查下表。

## 可选的场景预算

上游工具为四种规模提供比较值。`K.audit_budget(level)` 按所选档位列出偏差，人物按角色计数。输出衡量与该档位的距离；具体任务可以保留超出或低于区间的设计。

| Level    | Footprint | Elements   | Heroes | Extras    | Shots   | Each shot  | One take   | Typical brief                                                  |
| -------- | --------- | ---------- | ------ | --------- | ------- | ---------- | ---------- | -------------------------------------------------------------- |
| simple   | 20 m      | 10 to 80   | 1 to 2 | 0 to 2    | 1       | 4 to 6 s   | 4 to 6 s   | one actor, one move, one place: a rider pulls up at a stall    |
| medium   | 40 m      | 50 to 250  | 1 to 2 | 0 to 12   | 1 to 2  | 3 to 8 s   | 5 to 10 s  | a dressed street, a few passers-by, one camera idea            |
| advanced | 80 m      | 150 to 800 | 2 to 4 | 10 to 60  | 2 to 4  | 2.5 to 6 s | 8 to 12 s  | a market with crowd and traffic, wide plus follow coverage     |
| expert   | 120 m +   | 500 +      | 2 to 6 | 50 to 300 | 3 to 12 | 2 to 5 s   | 10 to 15 s | a district in layers, cross traffic, a dense crowd, a cut plan |

## 体块与配色

`rough` 提供基础体块，适合摆位置、走路线。`shaped` 能靠门洞、车轮、车头等轮廓交代功能与朝向。`detailed` 增加窗、招牌和近看可见的零件。按画面里要读出的信息选，例如远处楼群可只给高度和间距，近处打开的门需要门轴、开启方向和把手。反复入镜的物体共用同一资产和尺度。人物按[人物占位](cast.md)单独选型。

`K.scheme("category")` 用低饱和度区分类别；`identity` 用灰阶简化环境；`material` 接近物件材质色。`K.tint` 可给同类实例少量明度变化。保留已指定的颜色、服装和身份特征；多人同色时，可从站位、朝向、轮廓或已有配件区分。

