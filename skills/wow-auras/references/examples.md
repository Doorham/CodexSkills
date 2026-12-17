# 可粘贴示例

每段按指定输入框使用，独立示例互不依赖。示例不读取受限战斗数值。下面的自定义事件仅在对应显示已加载时接收。测试命令由玩家在游戏聊天框执行。

## 一、骑乘时显示文字

新建文字，内容“已骑乘”。自定义 → 状态 → 按事件，事件填 `PLAYER_ENTERING_WORLD PLAYER_MOUNT_DISPLAY_CHANGED`。触发器框填入

```lua
function(event)
    return IsMounted() == true
end
```

先骑乘再重载应直接显示，下马后消失。验证目标版本对特殊载具的 IsMounted 定义，载具另有需求时独立处理。

## 二、进战提醒两秒

新建文字“进入战斗”。自定义 → 事件，注册 `PLAYER_REGEN_DISABLED`，隐藏设定时 2 秒。触发器框填入

```lua
function(event)
    return event == "PLAYER_REGEN_DISABLED"
end
```

若要求一直显示到脱战，改为自定义隐藏，同时监听 `PLAYER_REGEN_DISABLED PLAYER_REGEN_ENABLED`，保留上面触发器。自定义取消触发框填入

```lua
function(event)
    return event == "PLAYER_REGEN_ENABLED"
end
```

事件版不会补发已经过去的进战事件。要求战斗中重载恢复时优先选内置战斗状态或可查询的 Status。

## 三、多条独立倒计时

动态组内建一个进度条，名称 `%n`、剩余时间 `%p`，动态信息来自触发器 1。自定义 → 触发器状态更新器（TSU）→ 按事件。注册 `PACK_TIMER_START PACK_TIMER_STOP PACK_TIMER_CLEAR PLAYER_ENTERING_WORLD`。触发器框填入

```lua
function(states, event, key, seconds, label)
    if event == "PACK_TIMER_CLEAR" or event == "PLAYER_ENTERING_WORLD" then
        return states:RemoveAll()
    end
    if event == "OPTIONS" then
        return states:Replace("preview", {
            name = "预览", progressType = "timed", duration = 8,
            expirationTime = GetTime() + 8, autoHide = true
        })
    end
    if type(key) ~= "string" or key == "" or key == "preview" then
        return false
    end
    if event == "PACK_TIMER_STOP" then
        return states:Remove(key)
    end
    if event ~= "PACK_TIMER_START" or type(seconds) ~= "number"
        or not (seconds > 0 and seconds <= 86400) then
        return false
    end
    return states:Replace(key, {
        name = type(label) == "string" and label or key,
        progressType = "timed", duration = seconds,
        expirationTime = GetTime() + seconds, autoHide = true
    })
end
```

这组示例约定最长一天，进入世界时清空，所有输入由同一套自定义事件发送。依次测试

```text
/run WeakAuras.ScanEvents("PACK_TIMER_START","A",15,"集合")
/run WeakAuras.ScanEvents("PACK_TIMER_START","B",20,"出发")
/run WeakAuras.ScanEvents("PACK_TIMER_START","A",8,"集合")
/run WeakAuras.ScanEvents("PACK_TIMER_STOP","B")
/run WeakAuras.ScanEvents("PACK_TIMER_CLEAR")
```

预期两条并存，A 刷新不新增，撤掉 B 后 A 继续，最后清空。单独再启动 A，验证到期自动消失。生产使用时按插件包更换唯一事件前缀。

## 四、给第三例增加可配置文字

作者选项添加字符串，键名 `prefix`，默认值“提醒”。名称文字改为 `%c`，更新选择触发器更新。自定义文字框填入

```lua
function()
    local state = aura_env.state
    if not state or not state.name then return "" end
    local prefix = aura_env.config and aura_env.config.prefix
    if type(prefix) ~= "string" or prefix == "" then return state.name end
    return prefix .. " " .. state.name
end
```

这里 name 只来自第三例普通字符串。不能直接换成保密名称。

## 五、固定宽度图标居中横排

图标宽 36，间距 4。动态组 → 自定义增长。只按当前活动数量和顺序定位，不读取任何额外状态字段。

```lua
function(newPositions, activeRegions)
    local center = (#activeRegions + 1) / 2
    for i = 1, #activeRegions do
        newPositions[i] = { (i - center) * 40, 0 }
    end
end
```

需要按子项列表顺序排列时可直接选内置顺序。若使用自定义排序，以下示例仅用于不同 dataIndex 的子项，同一子项的多个克隆另加稳定次序。

```lua
function(a, b)
    return a.dataIndex < b.dataIndex
end
```

两项中心为 -20 和 20，三项为 -40、0、40。检查移除中间项后是否回到对称位置。
