# LLM Stickman Academy · 大模型火柴人白板科普实验室

> 用「火柴人 + 白板手绘动画」深入浅出讲透大语言模型（LLM）核心架构与高引论文算法。  
> 基于开源 AI Agent Skill [`kaomei/stickman-video-director`](https://github.com/kaomei/stickman-video-director)（**B9 · 白板图解风** & **B · Code Engine**）由服务端 Codex (`codex-aeon/gpt-6.2-astra`) 自主研发、编码渲染与质量自检。

---

## 🎯 项目目标

把大模型领域引用最高、最容易被公式劝退的奠基论文，转化为**适合 YouTube / B站 / 视频号 / Shorts 的不露脸火柴人白板科普视频**：
- **纯代码驱动分层矢量动画（0 外部视频生成费用）**：严格遵循 `directing-stickman-videos` 的 **B9 · 白板图解风** 规范——全局单笔逐画书写、可视化选中拖拽对齐编辑、累积式白板推理图谱、无黑场干净切镜。
- **声音驱动节奏 + 中文手写语义字幕**：基于真实中文旁白语音时间戳驱动画面动作（绝不拉伸语速），搭配开源中文字体 **LXGW WenKai（霞鹜文楷）** 单行手写字幕与官方授权 B 模式音效/背景音乐库。
- **完全可复现与开源**：每集交付完整脚本、分镜时间轴、可编辑矢量笔画工程代码、自动化质检报告、关键帧接触表（Contact Sheet）、高点击率封面与发布文案包，以及最终成片 `.mp4`（发布在 GitHub Releases）。

---

## 📚 Season 1 课程编排（从底层架构到强化学习推理）

| 集数 | 主题 | 核心奠基论文 | 核心视觉隐喻与讲解主线 | 状态 |
| :---: | --- | --- | --- | :---: |
| **EP01** | **Transformer 与自注意力机制** | *Attention Is All You Need* (Vaswani et al., 2017) | 从“排队传话的 RNN 忘事火柴人”到“图书馆 Q/K/V 精准查书派对”、Multi-Head 8 副视角眼镜、位置编码与残差快车道 | ✅ 制作完成 |
| **EP02** | **FlashAttention 与 IO 感知加速** | *FlashAttention* (Dao et al., 2022) | 揭秘 GPU 算力过剩却卡在“搬运”：巨大仓库（HBM）vs 小灶台（SRAM）、$O(N^2)$ 内存墙、分块 Tiling + 在线 Softmax 增量结算 | [成片预览](previews/ep02_flash_attention/preview.gif) · [质检记录](episodes/ep02_flash_attention/qa-report.json) |
| **EP03** | **现代 LLM 架构三件套：RoPE、GQA 与 MoE** | *RoFormer* (2021) / *GQA* (2023) / *Mixtral & DeepSeekMoE* (2024) | 时钟指针旋转编码相对距离（RoPE）、多头共用 KV 笔记本省显存（GQA）、路由门控按需请专家出山（Sparse MoE） | 已成片 · 待全片视听复核 |
| **EP04** | **对齐范式演进：RLHF / PPO vs DPO** | *InstructGPT* (2022) / *DPO* (Rafailov et al., 2023) | 为什么“续写下一个词”不等于听懂人话？拆解 PPO 的四模型杂技团（Actor/Ref/Reward/Critic），看 DPO 如何用数学消元直接拿偏好对优化 | 已成片 · 待全片视听复核 · [拖拽预览](previews/ep04_ppo_vs_dpo/preview.gif) |
| **EP05** | **GRPO 与推理模型顿悟时刻** | *DeepSeekMath* (2024) / *DeepSeek-R1* (2025) | 扔掉庞大 Critic 模型！按规则给同题回答评分，再用组内均值和标准差算出相对优势（Group Relative Advantage），配可验证规则奖励与 KL 锚点 | 已成片 · 待全片视听复核 |

---

## 🏗️ 仓库结构

```text
llm-stickman-academy/
├── README.md                  # 项目总览与成品索引
├── SPEC.md                    # 工程规范、B9 画风契约与资源护栏
├── CURRICULUM.md              # 5 集高引论文科普大纲与分镜策略
├── STATUS.json                # 自动化进度追踪与里程碑状态
├── engine/                    # 可复用 B9 白板火柴人渲染与音频合成引擎
│   ├── strokes.py             # 单笔全局笔画调度器 + B9 笔画合规校验
│   ├── stickman.py            # 火柴人角色/表情/手势与白板图解组件库
│   ├── editor_ops.py          # 可视化选中、连续拖拽、对齐落位编辑器动效
│   ├── renderer.py            # 720p 单线程流式管道渲染器 (Pillow -> FFmpeg)
│   ├── tts_align.py           # edge-tts 旁白生成与语义单行字幕对齐
│   ├── audio_mix.py           # B-mode 授权音效库导出、人声优先混音与署名生成
│   └── qa_verify.py           # 笔画并发检查、字幕越界检查、接触表与音频响度自检
├── episodes/
│   ├── ep01_transformer/      # EP01 脚本、笔画场景、音轨配置、质检报告与发布包
│   ├── ep02_flash_attention/  # EP02 ...
│   ├── ep03_rope_gqa_moe/     # EP03 ...
│   ├── ep04_ppo_vs_dpo/       # EP04 ...
│   └── ep05_grpo_reasoning/   # EP05 ...
└── previews/                  # 轻量预览 GIF、封面图与 Contact Sheet（成片 MP4 见 Releases）
```

---

## 🎬 成片与预览

### EP01 · 同一个苹果，怎么变了意思？

3 分 14 秒中文白板动画。从“吃苹果”和“苹果发布会”出发，跟着同一张 Q 卡走过三个键，算出权重，再把多头注意力拼回 2017 年的编码器与解码器。

[![查看 EP01 封面](previews/ep01_transformer/thumbnail.png)](previews/ep01_transformer/thumbnail.png)

![查询卡依次对齐三个键的动画节选](previews/ep01_transformer/preview.gif)

[全片关键帧](previews/ep01_transformer/contact-sheet.png) · [脚本](episodes/ep01_transformer/script.md) · [中文字幕](episodes/ep01_transformer/ep01-transformer.srt) · [发布文案与章节](episodes/ep01_transformer/publishing-kit.md) · [自动质检](episodes/ep01_transformer/qa-report.json) · [B9 审看记录](episodes/ep01_transformer/b9-review.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.1-ep01-transformer`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.1-ep01-transformer)（含 `ep01-transformer.mp4` 194.3s 720p 成片 + `ep01-preview-20s.mp4` 20s 试片）。自动质检已通过。

### EP02 · FlashAttention：大厨为什么在等菜？

2 分 49 秒中文白板动画。从“切菜 1 秒、等冷库搬菜 9 秒”的厨房隐喻切入，亲手把蓝色 `Q_i K_j V_j` 小块从 HBM 冷库拖进 SRAM 灶台，再用最大值从 2 变 5 的手算例子讲透 Online Softmax 缩放因子 $e^{-3}$ 与零近似 IO 感知加速。

[![查看 EP02 封面](previews/ep02_flash_attention/thumbnail.png)](previews/ep02_flash_attention/thumbnail.png)

![把 Q/K/V 小块从 HBM 拖到 SRAM 灶台的动画节选](previews/ep02_flash_attention/preview.gif)

[全片关键帧](previews/ep02_flash_attention/contact-sheet.png) · [脚本](episodes/ep02_flash_attention/script.md) · [中文字幕](episodes/ep02_flash_attention/ep02-flash-attention.srt) · [发布文案与章节](episodes/ep02_flash_attention/publishing-kit.md) · [自动质检](episodes/ep02_flash_attention/qa-report.json) · [B9 审看记录](episodes/ep02_flash_attention/b9-review.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.2-ep02-flash-attention`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.2-ep02-flash-attention)（含 `ep02-flash-attention.mp4` 169.2s 720p 成片）。自动质检与视觉巡检已通过。

### EP03 · 一个词经过大模型，会遇到谁？

3 分 04 秒中文白板动画。跟着两根钟针一起换座，把八个查询头拖进两个键值共享组，再看路由器为一个词选出两位专家。已完成逐帧媒体检查，待全片原速视听复核。

![八个查询头分组](previews/ep03_rope_gqa_moe/preview.gif)

[关键帧](previews/ep03_rope_gqa_moe/contact-sheet.png) · [封面](previews/ep03_rope_gqa_moe/thumbnail.png) · [中文字幕](episodes/ep03_rope_gqa_moe/ep03-rope-gqa-moe.srt) · [发布文案](episodes/ep03_rope_gqa_moe/publishing-kit.md) · [质检记录](episodes/ep03_rope_gqa_moe/qa-report.json)

### EP04 · 为什么问模型一道题，它却接着出题？

从“冰为什么浮在水上”出发，看同一道题的两份回答怎样成为偏好数据。PPO 让演员采样、裁判打分、参考模型约束偏移、教练估计回报。DPO 把奖励反解式拖入 Bradley–Terry 比较式，同题常数相消，直接用胜负回答相对参考策略的对数概率比训练。全片 2 分 58 秒，已核验 35 条字幕及拖拽轨迹，待正常速度视听复核。

[拖拽预览](previews/ep04_ppo_vs_dpo/preview.gif) · [关键帧](previews/ep04_ppo_vs_dpo/contact-sheet.png) · [封面](previews/ep04_ppo_vs_dpo/thumbnail.png) · [中文字幕](episodes/ep04_ppo_vs_dpo/ep04-ppo-vs-dpo.srt) · [发布文案](episodes/ep04_ppo_vs_dpo/publishing-kit.md) · [质检记录](episodes/ep04_ppo_vs_dpo/qa-report.json)

### EP05 · 四份答案，一把尺子

[拖拽预览](previews/ep05_grpo_reasoning/preview.gif) · [关键帧](previews/ep05_grpo_reasoning/contact-sheet.png) · [封面](previews/ep05_grpo_reasoning/thumbnail.png) · [中文字幕](episodes/ep05_grpo_reasoning/ep05-grpo-reasoning.srt) · [发布文案](episodes/ep05_grpo_reasoning/publishing-kit.md) · [质检记录](episodes/ep05_grpo_reasoning/qa-report.json)

> 完整 `.mp4` 成片（1280×720 16:9 横屏 & 精选 9:16 竖屏预告）随里程碑发布至本仓库 [**GitHub Releases**](../../releases)，本仓库主分支仅保留轻量源码、脚本、字幕、封面图与预览 GIF。

---

## ⚙️ 技术栈与致谢

- 导演方法论与 B 模式授权音频库：[`kaomei/stickman-video-director`](https://github.com/kaomei/stickman-video-director)（MIT License）
- 中文字体：[LXGW WenKai 霞鹜文楷](https://github.com/lxgw/LxgwWenKai)（SIL OFL 1.1）与 Noto Sans CJK SC
- 视频与音频合成：Python 3.12 (`Pillow`, `numpy`, `edge-tts`) + `FFmpeg`（低占用单线程软编，适配 2C ARM64 云主机）
- 开源协议：代码与脚本采用 MIT License；第三方背景音乐与音效署名详见各集 `music-credits.md` 与 `audio/CREDITS.md`。
