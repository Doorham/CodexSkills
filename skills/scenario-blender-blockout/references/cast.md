# 人物占位与动作控制

从镜头必须拍到的动作选择每个人物的表示。同场的远处行人、前景表演者可以有不同控制能力。

先用已确认的对应角色模型。简化时从主机位看头身比例、朝向、体厚和遮挡，按角色姿态与受力方向选轮廓。所有角色预演禁用棋子、带底座的替身和球头叠柱身。

- **普通胶囊**是一个两端圆润的连续体块。`K.figure(..., style="capsule")` 提供这种形体。自定比例或长轴方向可用 `K.Parts().add("capsule", size, center, rgb, rot=...).to_object(name)`。游动躯干可横置，划水、蹬水或接触需要短肢才能看清时，加上承担动作的短肢。道具轨迹已能说明操作时，可给道具独立打键。
- **Cross人偶**专指球形脑袋、胶囊体身体、面部带网格 Cross 的人偶。使用时沿用对应实物或按这三项构造，标记随头转动。向下游描述时说明标记指向头部正面。普通胶囊与带配件的 `featured` 依画面里实际可见的特征指认。
- **换形**适用于明确委托替换造型，或现用造型确需按已定角色要求纠正的镜头。仅调节奏、运镜时沿用已定造型。换形时在制作副本保留角色和道具的世界空间运动，关闭被替换模型的视口与渲染可见性，从成片机位核对姿态、接触与遮挡。

| 镜头需要读到什么 | 可用占位 | 要实际做出的动作 |
| --- | --- | --- |
| 人在哪里、走向哪、何时到达 | `capsule` | 用根节点安排行进、停留和朝向。步频起伏只能表示移动节奏。 |
| 几个人中谁走在前面、谁带着道具 | `featured` | 保留已有身高差、轮廓或道具特征；需要简单抬手时可加 `arms`。 |
| 需要辨认肢体姿势与节拍 | `jointed` | 分节部件可独立旋转，用关键姿势表现动作的方向和幅度。 |
| 连续表演涉及多处关节联动 | `mannequin` 或已有合用骨骼 | 根据表演所需的活动范围、控制方式和已有动画选择绑定。 |

## 脚本接口

`K.figure(name, height, location, facing_deg, rgb, style=..., features=...)` 可显式指定占位。`style` 省略时，旧接口按 `fidelity` 映射，未给精度或 rough 为胶囊，shaped/detailed 为关节体。新制作明确传所需的 style 即可。已有名字切换不兼容的类型会报错；capsule 与 featured 可互换。

Features (`K.FEATURES`): worn ones merged into the capsule mesh (`hair`, `long_hair`, `hood`, `hat`,
`helmet`, `goggles`, `nose`, `scarf`, `backpack`, `cape`, `coat`, `skirt`, `belt`, `ears`, `tail`,
`bag`, `sword`) and held ones built as child objects that swing with the stride and take `K.pose`
keys (`arms`, `lantern`, `staff`, `shield`). Two or three features per character are enough: they
exist to tell characters apart and anchor the one object the story needs (the lantern a girl
carries, the staff of the tallest), not to model a costume. `colors={"hood": (r, g, b)}` overrides a
feature's color; defaults are a darker shade of the figure's color or a material color.


## 行走、姿势与道具

- `K.walk_path(fig, [(frame, (x, y)), ...], stride=...)` 按时点布置路线。胶囊可用 `bob=False` 关闭起伏；启用起伏时，工具的离地读数会包含根节点上下移动。关节体和人台的程序步态有腿长限制，步长超过约半个身高时支撑脚会滑。
- `K.pose(fig, frame, **joints_deg)` 可驱动关节体的部件、人台的同名骨骼，以及 featured 的手臂或手持道具。关节体可将物件挂在前臂，人台可使用前臂骨。
- 在坡地或起伏路面上，将地面高度叠加到已有根节点高度。骑行用 `K.pedal`：关节体或人台能踩踏板，胶囊只表示乘坐位置与倾斜。有手部表演时在骑行设置后补姿势。详见[场景与相机](contract.md)的 Vehicles 小节。
