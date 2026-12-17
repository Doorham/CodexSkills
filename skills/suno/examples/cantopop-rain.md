# 示例：雨夜粤语 City Pop

> 这是原创交付格式示范，未做本轮音频实测，不是私人歌曲或效果认可案例。曲风、结构、句长和参数仅属本示例，可按需求改变。

## 示范需求（虚构）

> 写一首粤语 city pop，女声，雨夜，80–90 BPM，副歌要抓耳，3 分钟左右。

## 1. 推荐模型

`v6`。风格明确、要粤语咬字和稳定副歌，`v6` 的一致性比 `v6-wild` 更合适；目标 3 分钟，开 Max Mode。

## 2. Style prompt

```text
Cantopop city pop, 88 BPM, rain-soaked midnight, slap bass, clean chorus
guitar, Rhodes chords, tight 80s drums, female lead with clear Cantonese
diction, soft detached delivery, glossy analog production, wide neon-lit
reverb, bittersweet, understated.
```

## 3. Exclude

```text
Mandarin phrasing, EDM drop, over-compressed pop sheen
```

## 4. Lyrics

```text
[Short Instrumental Intro]

[Verse 1]
雨点敲打玻璃 像你未接嘅电话
霓虹浸住条街 影子比我更慢
便利店嘅灯 照住我两手空空
咖啡冻咗 好似等咗好耐

[Pre-Chorus]
我练习咗几次 点样开口
但每次行到你楼下 又掉头

[Chorus]
留低一把伞 喺你楼下
留低一句 未讲嘅话
如果今晚雨 唔会停
我可唔可以 陪你行返去

[Verse 2]
檐篷滴住水 数住我嘅脚步
对面马路 绿灯得几秒
我哋之间 隔住一条街
同一个雨夜 两种天气

[Chorus]
留低一把伞 喺你楼下
留低一句 未讲嘅话
如果今晚雨 唔会停
我可唔可以 陪你行返去

[Bridge]
如果听日 天气转晴
你会唔会 记得今晚
有一把伞 一直冇打开

[Final Chorus]
留低一把伞 喺你楼下
留低一句 未讲嘅话
如果今晚雨 唔会停
我可唔可以 陪你行返去

[Outro]
雨声收细 我仲企喺度
```

## 5. 参数

```text
Model: v6
Variety: 0
Style Influence: 80（试验起点，若界面提供）
Weirdness: 30（试验起点，若界面提供）
Max Mode: On
Vocal Gender: Female（若界面提供）
```

## 6. 迭代建议

1. **保守**：若某句实际出现吞字，只减少该句一个非必要词，比较清晰度；没有听音依据时不为所有句尾加助词。
2. **编曲**：在 Final Chorus 加 `[Final Chorus: wide drums, layered Cantonese harmonies]`，看副歌有没有真正抬起来。
3. **探索**：用 `v6-wild` 跑一版，style 只留 `rainy Cantopop city pop, 88 BPM, female Cantonese vocal`，看它会不会给出更好的 hook；赢了再用 `v6` 重建。

## 7. 为什么这样写

- **粤语**：使用自然粤语词汇和语序，按实际速度留呼吸；不能仅凭字数或助词证明可唱性。
- **副歌**：4 行，第一句就是画面（伞），第二句是情绪，第三四句是问句，容易重复。
- **City pop 配器**：slap bass + chorus guitar + Rhodes + 80s drums 是类型锚点，不堆更多。
- **雨夜**：不写「我很孤独」，写「咖啡冻咗」「绿灯得几秒」。
- **Exclude**：只排三个最破坏类型的元素；`Mandarin phrasing` 是粤语歌最容易被带偏的地方。

## 证据标注

- 模型、8 分钟、Max Mode、Variety：官方 v6 文档。
- 粤语按音写、句尾位置与自然口语：社区 Chinese Lyrics 建议；本歌词与具体句长未经过旋律验证。
- 参数数值：起点建议，不是官方规定；按实际听感微调。
