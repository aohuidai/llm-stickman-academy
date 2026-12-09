# EP02 · FlashAttention

## 备选标题

1. 大厨为什么在等菜？一块白板看懂 FlashAttention
2. 显存里的百万格表，去哪儿了？
3. 亲手拖一块数据，看懂片上计算
4. 最大值从二变五，Softmax 怎么接着算？
5. 每对词都算，显存怎么省？

## Bilibili / YouTube 简介

跟着厨房学徒，把一盘查询、键和值从冷库搬上灶台。用一个最大值从二变五的例子，看清分子、分母为什么要一起缩放，以及长序列计算怎样从更少的显存读写中获益。

论文：[Dao 等，NeurIPS 2022](https://arxiv.org/abs/2205.14135)

## 章节

- 00:00 等待冷库的大厨
- 00:24 平方级中间表
- 01:01 拖一块到灶台
- 01:29 在线更新最大值
- 02:10 精确注意力与长上下文

## 置顶评论

如果只把旧分母乘以新比例，却忘了旧分子，最后一行的输出会怎样？

#FlashAttention #大模型 #注意力机制 #GPU #算法可视化

# Selected audio credits

Only the following selected recordings are included in this project.

## Carefree (bgm-carefree)

Creator: Kevin MacLeod
Source: https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1400037
License: CC-BY-4.0 — https://creativecommons.org/licenses/by/4.0/
Required credit: "Carefree" Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0 License
http://creativecommons.org/licenses/by/4.0/
Source: https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1400037
Library copy: original MP3 unchanged. In a finished video, disclose actual edits/synchronization.

## Back 001 (kenney-interface-back-001)

Creator: Kenney
Source: https://kenney.nl/assets/interface-sounds
License: CC0-1.0 — https://creativecommons.org/publicdomain/zero/1.0/
Attribution is not required by the recorded license.

## Book Place1 (kenney-rpg-book-place1)

Creator: Kenney
Source: https://kenney.nl/assets/rpg-audio
License: CC0-1.0 — https://creativecommons.org/publicdomain/zero/1.0/
Attribution is not required by the recorded license.

## 本片实际编辑

《Carefree》取开头 169.167 秒，与白板动画同步，片头淡入 0.50 秒，片尾淡出 0.85 秒。以旁白驱动侧链压缩，音乐综合响度低于旁白 26 LU。

- Back 001 · 73.829 秒 · 选中小块。调整增益并混入立体声。
- Book Place1 · 77.682 秒 · 落在灶台。调整增益并混入立体声。
