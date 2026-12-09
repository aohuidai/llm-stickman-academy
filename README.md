# LLM Stickman Academy · 大模型火柴人白板科普实验室

> 用「火柴人 + 白板手绘动画」深入浅出讲透大语言模型（LLM）核心架构与高引论文算法。  
> 基于开源 AI Agent Skill [`kaomei/stickman-video-director`](https://github.com/kaomei/stickman-video-director)（**B9 · 白板图解风** & **B · Code Engine**）由服务端 Codex (`codex-aeon/gpt-6.2-astra`) 自主研发、编码渲染与质量自检。

---

## 🎯 项目目标

把大模型领域引用最高、最容易被公式劝退的奠基论文，转化为**适合 YouTube / B站 / 视频号 / Shorts 的不露脸火柴人白板科普视频**：
- **纯代码驱动分层矢量动画（0 外部视频生成费用）**：严格遵循 `directing-stickman-videos` 的 **B9 · 白板图解风** 规范——全局单笔逐画书写、可视化选中拖拽对齐编辑、累积式白板推理图谱、无黑场干净切镜。
- **声音驱动节奏 + 中文手写语义字幕**：基于真实中文旁白语音时间戳驱动画面动作（绝不拉伸语速），搭配开源中文字体 **LXGW WenKai（霞鹜文楷）** 单行手写字幕与官方授权 B 模式音效/背景音乐库。
- **完全可复现与开源**：每集交付完整脚本、分镜时间轴、可编辑矢量笔画工程代码、自动化质检报告、关键帧接触表（Contact Sheet）、高点击率封面与发布文案包，以及最终成片 `.mp4`（已发布的版本见 GitHub Releases）。

---

## 📚 Season 1 课程编排（从底层架构到强化学习推理）

| 集数 | 主题 | 核心奠基论文 | 核心视觉隐喻与讲解主线 |
| :---: | --- | --- | --- |
| **EP01** | **Transformer 与自注意力机制** | *Attention Is All You Need* (Vaswani et al., 2017) | 从“排队传话的 RNN 忘事火柴人”到“图书馆 Q/K/V 精准查书派对”、Multi-Head 8 副视角眼镜、位置编码与残差快车道 |
| **EP02** | **FlashAttention 与 IO 感知加速** | *FlashAttention* (Dao et al., 2022) | 揭秘 GPU 算力过剩却卡在“搬运”：巨大仓库（HBM）vs 小灶台（SRAM）、$O(N^2)$ 内存墙、分块 Tiling + 在线 Softmax 增量结算 |
| **EP03** | **现代 LLM 架构三件套：RoPE、GQA 与 MoE** | *RoFormer* (2021) / *GQA* (2023) / *Mixtral & DeepSeekMoE* (2024) | 时钟指针旋转编码相对距离（RoPE）、多头共用 KV 笔记本省显存（GQA）、路由门控按需请专家出山（Sparse MoE） |
| **EP04** | **对齐范式演进：RLHF / PPO vs DPO** | *InstructGPT* (2022) / *DPO* (Rafailov et al., 2023) | 为什么“续写下一个词”不等于听懂人话？拆解 PPO 的四模型杂技团（Actor/Ref/Reward/Critic），看 DPO 如何用数学消元直接拿偏好对优化 |
| **EP05** | **GRPO 与推理模型顿悟时刻** | *DeepSeekMath* (2024) / *DeepSeek-R1* (2025) | 扔掉庞大 Critic 模型！按规则给同题回答评分，再用组内均值和标准差算出相对优势（Group Relative Advantage），配可验证规则奖励与 KL 锚点 |

---

## 🏗️ 仓库结构

```text
llm-stickman-academy/
├── README.md                  # 项目总览与成品索引
├── CREDITS.md                 # 第三方音频、字体与导演技能署名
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

时长取自已核对 SHA-256 的本地成片视频轨，保留三位小数。各集自动质检均通过，完整交付仍待 1× 全片画面与成片音轨复核。

| 集数 | 核验时长 | 质检 | 预览 | 复现成片 |
| :---: | ---: | --- | --- | --- |
| EP01 | 194.333 秒 | [自动通过，视听待复核](episodes/ep01_transformer/qa-report.json) | [GIF](previews/ep01_transformer/preview.gif) · [封面](previews/ep01_transformer/thumbnail.png) | `python episodes/ep01_transformer/full_episode.py` |
| EP02 | 169.167 秒 | [自动通过，视听待复核](episodes/ep02_flash_attention/qa-report.json) | [GIF](previews/ep02_flash_attention/preview.gif) · [封面](previews/ep02_flash_attention/thumbnail.png) | `python episodes/ep02_flash_attention/full_episode.py` |
| EP03 | 183.958 秒 | [自动通过，视听待复核](episodes/ep03_rope_gqa_moe/qa-report.json) | [GIF](previews/ep03_rope_gqa_moe/preview.gif) · [封面](previews/ep03_rope_gqa_moe/thumbnail.png) | `python episodes/ep03_rope_gqa_moe/full_episode.py` |
| EP04 | 178.167 秒 | [自动通过，视听待复核](episodes/ep04_ppo_vs_dpo/qa-report.json) | [GIF](previews/ep04_ppo_vs_dpo/preview.gif) · [封面](previews/ep04_ppo_vs_dpo/thumbnail.png) | `python episodes/ep04_ppo_vs_dpo/full_episode.py` |
| EP05 | 185.167 秒 | [自动通过，视听待复核](episodes/ep05_grpo_reasoning/qa-report.json) | [GIF](previews/ep05_grpo_reasoning/preview.gif) · [封面](previews/ep05_grpo_reasoning/thumbnail.png) | `python episodes/ep05_grpo_reasoning/full_episode.py` |
| EP01 试片 | 20.000 秒 | [自动通过，视听待复核](episodes/ep01_transformer/qa-pilot.json) | [GIF](previews/preview-pilot.gif) · [封面](episodes/ep01_transformer/pilot/thumbnail.png) | `python episodes/ep01_transformer/pilot_20s.py` |

### 本地复现

在仓库根目录使用项目虚拟环境运行表中命令（服务器上的解释器为 `/opt/stickman-llm-studio/.venv/bin/python`）。需要 Python 3.12、Pillow、NumPy、edge-tts、FFmpeg、ffprobe 和 Fontconfig（`fc-query`），以及项目约定路径下的 Node 22、导演技能（含离线音频库）和 LXGW WenKai Medium 字体。安装路径见 [SPEC.md](SPEC.md) 与 [engine/media.py](engine/media.py)。首次生成旁白需要联网访问 Edge TTS，新生成的语音时长可能随服务输出变化。

成片写入各集的 `output/`。EP01 正片和试片会同时生成交付材料。EP02–EP05 渲染后，用同一解释器直接执行同目录下的 `full_handoff.py`（例如 `python episodes/ep02_flash_attention/full_handoff.py`），生成质检报告、预览和发布材料。一次只渲染一集。

### EP01 · 同一个苹果，怎么变了意思？

从“吃苹果”和“苹果发布会”出发，跟着同一张 Q 卡走过三个键，算出权重，再把多头注意力拼回 2017 年的编码器与解码器。

[![查看 EP01 封面](previews/ep01_transformer/thumbnail.png)](previews/ep01_transformer/thumbnail.png)

![查询卡依次对齐三个键的动画节选](previews/ep01_transformer/preview.gif)

[全片关键帧](previews/ep01_transformer/contact-sheet.png) · [脚本](episodes/ep01_transformer/script.md) · [中文字幕](episodes/ep01_transformer/ep01-transformer.srt) · [发布文案与章节](episodes/ep01_transformer/publishing-kit.md) · [自动质检](episodes/ep01_transformer/qa-report.json) · [B9 审看记录](episodes/ep01_transformer/b9-review.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.1-ep01-transformer`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.1-ep01-transformer)（含 `ep01-transformer.mp4` 720p 成片 + `ep01-preview-20s.mp4` 20s 试片）。

### EP02 · FlashAttention：大厨为什么在等菜？

从“切菜 1 秒、等冷库搬菜 9 秒”的厨房隐喻切入，亲手把蓝色 `Q_i K_j V_j` 小块从 HBM 冷库拖进 SRAM 灶台，再用最大值从 2 变 5 的手算例子讲透 Online Softmax 缩放因子 $e^{-3}$ 与零近似 IO 感知加速。

[![查看 EP02 封面](previews/ep02_flash_attention/thumbnail.png)](previews/ep02_flash_attention/thumbnail.png)

![把 Q/K/V 小块从 HBM 拖到 SRAM 灶台的动画节选](previews/ep02_flash_attention/preview.gif)

[全片关键帧](previews/ep02_flash_attention/contact-sheet.png) · [脚本](episodes/ep02_flash_attention/script.md) · [中文字幕](episodes/ep02_flash_attention/ep02-flash-attention.srt) · [发布文案与章节](episodes/ep02_flash_attention/publishing-kit.md) · [自动质检](episodes/ep02_flash_attention/qa-report.json) · [B9 审看记录](episodes/ep02_flash_attention/b9-review.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.2-ep02-flash-attention`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.2-ep02-flash-attention)（含 `ep02-flash-attention.mp4` 720p 成片）。

### EP03 · 一个词经过大模型，会遇到谁？（RoPE / GQA / MoE）

3 分 04 秒中文白板动画。跟着两根时钟指针一起换座看懂 RoPE 相对位置不变性，把八个查询头逐一拖进两个 KV 共享组对比 MHA/GQA/MQA，再看路由器门卫按需唤醒 Top-2 专家火柴人。

[![查看 EP03 封面](previews/ep03_rope_gqa_moe/thumbnail.png)](previews/ep03_rope_gqa_moe/thumbnail.png)

![八个查询头分组拖动动画节选](previews/ep03_rope_gqa_moe/preview.gif)

[全片关键帧](previews/ep03_rope_gqa_moe/contact-sheet.png) · [脚本](episodes/ep03_rope_gqa_moe/script.md) · [中文字幕](episodes/ep03_rope_gqa_moe/ep03-rope-gqa-moe.srt) · [发布文案与章节](episodes/ep03_rope_gqa_moe/publishing-kit.md) · [自动质检](episodes/ep03_rope_gqa_moe/qa-report.json) · [B9 审看记录](episodes/ep03_rope_gqa_moe/b9-review.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.3-ep03-rope-gqa-moe`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.3-ep03-rope-gqa-moe)（含 `ep03-rope-gqa-moe.mp4` 720p 成片）。

### EP04 · 为什么问模型一道题，它却接着出题？（RLHF / PPO vs DPO）

2 分 58 秒中文白板动画。从“冰为什么浮在水上”出发，拆解 PPO 的四位搭档（演员/裁判/参考安全绳/价值教练），再亲手把奖励反解式拖入 Bradley–Terry 比较公式完成配分常数相消，推导出直接偏好优化（DPO）。

[![查看 EP04 封面](previews/ep04_ppo_vs_dpo/thumbnail.png)](previews/ep04_ppo_vs_dpo/thumbnail.png)

![DPO 反解奖励公式拖入比较式动画节选](previews/ep04_ppo_vs_dpo/preview.gif)

[全片关键帧](previews/ep04_ppo_vs_dpo/contact-sheet.png) · [脚本](episodes/ep04_ppo_vs_dpo/script.md) · [中文字幕](episodes/ep04_ppo_vs_dpo/ep04-ppo-vs-dpo.srt) · [发布文案与章节](episodes/ep04_ppo_vs_dpo/publishing-kit.md) · [自动质检](episodes/ep04_ppo_vs_dpo/qa-report.json) · [B9 审看记录](episodes/ep04_ppo_vs_dpo/b9-review.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.4-ep04-ppo-vs-dpo`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.4-ep04-ppo-vs-dpo)（含 `ep04-ppo-vs-dpo.mp4` 720p 成片）。

### EP05 · 四份答案，一把尺子（GRPO 与推理模型顿悟时刻）

3 分 05 秒中文白板动画。直击长思维链训练中 Critic 估分员占去一半显存的痛点，展示 DeepSeekMath / DeepSeek-R1 如何同题采样四解、用可验证规则打分 `[0, 0, 2, 2]`、整组拖到组内相对标尺算出 `[-1, -1, +1, +1]` 优势从而彻底撤掉 Critic，并以 `R1-ZERO` 顿悟验算与第一季五集全图收官。

[![查看 EP05 封面](previews/ep05_grpo_reasoning/thumbnail.png)](previews/ep05_grpo_reasoning/thumbnail.png)

![GRPO 四张分数卡拖到组内相对标尺动画节选](previews/ep05_grpo_reasoning/preview.gif)

[全片关键帧](previews/ep05_grpo_reasoning/contact-sheet.png) · [脚本](episodes/ep05_grpo_reasoning/script.md) · [中文字幕](episodes/ep05_grpo_reasoning/ep05-grpo-reasoning.srt) · [发布文案与章节](episodes/ep05_grpo_reasoning/publishing-kit.md) · [自动质检](episodes/ep05_grpo_reasoning/qa-report.json) · [B9 审看记录](episodes/ep05_grpo_reasoning/b9-review.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.5-ep05-grpo-reasoning`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.5-ep05-grpo-reasoning)（含 `ep05-grpo-reasoning.mp4` 720p 成片）。

> 已发布的 1280×720 成片见 [GitHub Releases](https://github.com/aohuidai/llm-stickman-academy/releases)。

---

### Season 2 · EP06 · KV Cache 与 PagedAttention（vLLM 显存分页术）

从十把椅子只坐四人的餐桌，到逻辑页表里的五号、二号物理块。跟着一次分叉，看两个回答怎样共用前缀，又在追加词元时各写各的尾页。

[![查看 EP06 封面](previews/ep06_paged_attention/thumbnail.png)](previews/ep06_paged_attention/thumbnail.png)

![将新 KV 块拖入空闲物理页](previews/ep06_paged_attention/preview.gif)

[关键帧](previews/ep06_paged_attention/contact-sheet.png) · [脚本](episodes/ep06_paged_attention/script.md) · [中文字幕](episodes/ep06_paged_attention/ep06-paged-attention.srt) · [发布包](episodes/ep06_paged_attention/publishing-kit.md) · [质检](episodes/ep06_paged_attention/qa-report.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.6-ep06-paged-attention`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.6-ep06-paged-attention)

### Season 2 · EP07 · DeepSeek MLA（多头潜在注意力显存压缩）

[![出差要带一整柜衣服吗？](previews/ep07_deepseek_mla/thumbnail.png)](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.7-ep07-deepseek-mla)

![键上投影吸收进查询投影的白板演示](previews/ep07_deepseek_mla/preview.gif)

[分镜总览](previews/ep07_deepseek_mla/contact-sheet.png) · [中文脚本](episodes/ep07_deepseek_mla/script.md) · [字幕](episodes/ep07_deepseek_mla/ep07-deepseek-mla.srt) · [发布资料](episodes/ep07_deepseek_mla/publishing-kit.md) · [质量报告](episodes/ep07_deepseek_mla/qa-report.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.7-ep07-deepseek-mla`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.7-ep07-deepseek-mla)

### Season 2 · EP08 · 投机采样（Speculative Decoding 无损加速）

助手写下「雨、点、落、下」。教授一次批改四格，第三格被拒后，该从哪里补一个字？跟着三项概率算清这笔账。

[![教授一次能审几个词？](previews/ep08_speculative_decoding/thumbnail.png)](previews/ep08_speculative_decoding/thumbnail.png)

![四张候选词卡对齐并行验证尺](previews/ep08_speculative_decoding/preview.gif)

[分镜总览](previews/ep08_speculative_decoding/contact-sheet.png) · [中文脚本](episodes/ep08_speculative_decoding/script.md) · [字幕](episodes/ep08_speculative_decoding/ep08-speculative-decoding.srt) · [发布资料](episodes/ep08_speculative_decoding/publishing-kit.md) · [质量报告](episodes/ep08_speculative_decoding/qa-report.json)

🎬 **完整成片下载 / 在线观看**：[GitHub Release `v0.8-ep08-speculative-decoding`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v0.8-ep08-speculative-decoding)

## ⚙️ 技术栈与致谢

- 导演方法论与 B 模式授权音频库：[`kaomei/stickman-video-director`](https://github.com/kaomei/stickman-video-director)（技能代码采用 MIT License）
- 中文字体：[LXGW WenKai 霞鹜文楷](https://github.com/lxgw/LxgwWenKai)（SIL OFL 1.1）与 Noto Sans CJK SC
- 视频与音频合成：Python 3.12 (`Pillow`, `numpy`, `edge-tts`) + `FFmpeg`（低占用单线程软编，适配 2C ARM64 云主机）
- 项目代码与脚本采用 MIT License。第三方素材的许可证、原始来源及各集编辑记录见 [CREDITS.md](CREDITS.md)。
