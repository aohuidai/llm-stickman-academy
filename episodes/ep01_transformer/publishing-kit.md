# EP01 · Transformer 与自注意力

## 五个备选标题

1. 同一个“苹果”，怎么就从水果变成了公司？
2. 把 Q 卡拖过三个键，算出你的第一行自注意力
3. Transformer 为什么要除以根号？从 0、2、4 三个分数讲起
4. 火柴人戴上八副眼镜之后，终于读懂了这句话
5. 三分钟拼回 2017 年的 Transformer，从小明到下一个词

## B 站 / YouTube 简介

“我吃苹果”和“我去苹果发布会”里的苹果，怎样得到不同的向量？把句子搬进图书馆，看每个词如何用 Query 找 Key，再带回 Value。跟着同一张查询卡算一遍点积、缩放和 Softmax，最后从八头注意力、位置编码、残差连接和 LayerNorm，拼回原论文的编码器与解码器。

片里的 0、2、4 是为了让你能手算的示例分数。权重是四舍五入后的近似值。[原论文 · Vaswani 等，2017](https://arxiv.org/abs/1706.03762)

## 视频章节

00:00 排队传话，小明的名字去哪了
00:17 图书馆里的 Q、K、V
00:39 吃苹果，还是苹果发布会
00:58 同一张 Q 卡走过三个键
01:13 为什么点积要除以根号维度
01:28 Softmax 权重与值的加权和
01:53 八个头如何拼成一个结果
02:14 用座位号记住词序
02:24 残差近路与层归一化
02:35 拼回编码器和解码器

## 置顶评论

“苹果开花了”和“苹果开店了”，只换一个字。假如你拿着“苹果”的 Q 卡，两个句子里你分别会给哪个词更高的权重？说说理由。

## 标签

Transformer, 自注意力, Self-Attention, QKV, Softmax, Multi-Head Attention, 位置编码, LayerNorm, 深度学习, 大语言模型, Attention Is All You Need

## 发布时随附的署名

“Carefree” Kevin MacLeod (incompetech.com). Licensed under Creative Commons Attribution 4.0. 本片截取音乐开头，与动画同步，调整增益，添加淡入淡出和旁白侧链压缩。[原曲](https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1400037) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

选中与落位音效取自 Kenney 的 Interface Sounds 和 RPG Audio，按动作调整音量、对齐画面，授权为 CC0 1.0。白板汉字笔画使用 Make Me a Hanzi 的 Arphic 字形中线。[音频完整署名](music-credits.md) · [汉字笔画授权](ARPHICPL.TXT)
