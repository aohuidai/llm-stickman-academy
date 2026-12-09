# LLM Visual Academy · 大模型数形结合视觉科普

> 面向 AI 研究生、算法工程师与爱思考的年轻人：从 **arXiv 原始论文源码与原图** 出发，用 **Manim 暖白学术纸面风**（`#F8F5EE`）将大模型核心架构与数学机制做成「静音也能一眼看懂」的数形结合动画。

---

## 🎬 最新成片 · EP01

### [EP01 · Attention Is All You Need：自注意力的几何本质](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention)

![EP01 Cover](episodes/ep01_self_attention/thumbnail.png)

- **成片下载（GitHub Release）**：[`ep01-self-attention-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention)（`1920×1080 · 60fps · 3 分 12 秒 · 10.32 MiB · -16 LUFS 沉稳中文旁白 + 暖白单行字幕`）
- **原论文溯源**：Vaswani et al., *Attention Is All You Need* (NeurIPS 2017 · [arXiv:1706.03762](https://arxiv.org/abs/1706.03762))
- **全片核心脉络（零割裂比喻，单一论文真句一竿到底）**：
  1. **跨越六格的一条线（Figure 4 & Table 1）**：重现论文 Figure 4 原句 `The Law will never be perfect, but its application should be just.` 中 `its → Law` 的第 5 头紫弦，对比循环网络 $O(n)$ 串行衰减链与自注意力 $O(1)$ 并行直连；
  2. **查询与键的平面几何（§ 3.2.1）**：用可复算的五词教学矩阵展开二维向量平面与有符号垂直投影，直观看见点积 $q \cdot k = \|q\|\|k\|\cos\theta$；
  3. **缩放因子 $\sqrt{d_k}$ 的统计本质（Footnote 4）**：推演独立分量乘积方差可加性 $\mathrm{Var}(q \cdot k) = d_k$，实时动态演示 $d_k: 1 \to 16 \to 64$ 时高斯分布展宽、Softmax 柱状图尖峰塌缩与 Sigmoid 切线斜率 $p_1(1-p_1) \to 0.000$ 梯度消失，再以 $/\sqrt{d_k}$ 瞬间拉回健康梯度；
  4. **值的语义流动与八头并行（Figure 3 & Figure 4）**：演示加权求和让 `its` 在二维值平面从 $(0, 0)$ 漂移向 `Law (2, 0)`；展示基础模型 $h=8, d_k=64$（$8 \times 64 = 512$），顺序还原原论文 Figure 4（指代消解）与 Figure 3（跨 5 词短语 `making ... more difficult`）的真实多头注意力强度；
  5. **回到 2017 原论文架构（Figure 2 & Figure 1）**：折回 Scaled Dot-Product / Multi-Head 与 Encoder-Decoder 双栈（含严格上三角 $j>i$ 因果掩码），并引出 $O(n^2)$ 分数矩阵带来的 **EP02 · FlashAttention 显存墙**。

#### 动图预览 & 12 帧终版审片接触表

![EP01 Highlight Preview](episodes/ep01_self_attention/preview.gif)

![EP01 12-Frame Contact Sheet](episodes/ep01_self_attention/contact-sheet.png)

---

## 🏛️ 工程与多智能体生产架构

```text
academy_ui/                      # 暖白学术风 Manim 设计系统（唯一配色/安全区/组件/音画/质检真源）
  ├── theme.py                   # #F8F5EE 纸底、安全区约束、AcademicScene 绝对拍点时钟
  ├── components.py              # Token 词卡、连续色阶向量条、自动对比度热力矩阵、权重弦线、多段着色公式卡
  ├── audio_pipeline.py          # 沉稳中文 TTS 对齐、Pillow 暖白单行字幕合成、-16 LUFS 双遍响度母带
  └── qa_inspector.py            # AST 反台词复读静态门禁、ffprobe/静音检测、接触表生成
episodes/
  └── ep01_self_attention/
      ├── paper_brief.json       # Agent 1 从 arXiv 原始 .tex 源码抽取的唯一事实简报
      ├── storyboard.md          # Agent 2 双栏视觉分镜剧本
      ├── critic_review.md       # Agent 3 独立对抗式审稿报告（VERDICT: PASS）
      ├── narration.json         # 41 拍旁白与单行字幕清单
      ├── scene_01_hook.py       # 5 幕并行 Manim 编码（严格按 narration_timings.json 锁帧）
      ├── scene_02_qkv_geometry.py
      ├── scene_03_sqrt_dk.py
      ├── scene_04_value_multihead.py
      ├── scene_05_synthesis.py
      ├── build_episode.py       # 1080p60 多路并行终渲 + 锁帧拼接 + 母带合成 + 硬质检
      ├── ep01-self-attention.srt
      ├── qa-report.json
      ├── thumbnail.png / contact-sheet.png / preview.gif
tests/
  └── test_academy_ui.py         # 暖白学术组件库单元测试与全家福样张验证
```

## 📅 规划路线（一集一精品，严控论文溯源与视觉验收）

| 集数 | 主题 | 原论文 | 状态 |
| :--- | :--- | :--- | :--- |
| **EP01** | 自注意力的几何本质（Self-Attention & $\sqrt{d_k}$） | Vaswani et al., 2017 (`arXiv:1706.03762`) | ✅ [1080p60 已发布](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention) |
| **EP02** | FlashAttention：HBM/SRAM 显存墙与分块 Online Softmax | Dao et al., 2022 (`arXiv:2205.14135`) | 🔜 筹备中 |
| **EP03** | RoPE 旋转位置编码与长上下文外推的复平面几何 | Su et al., 2021 (`arXiv:2104.09864`) | ⏳ 待排 |
| **EP04** | DeepSeek MLA：低秩 KV 压缩与矩阵吸收的线性代数魔术 | DeepSeek-AI, 2024 (`arXiv:2405.04434`) | ⏳ 待排 |
| **EP05** | 从 PPO 到 GRPO：去掉 Critic 网络的组内相对优势 | Shao et al., 2024 (`arXiv:2402.03300`) | ⏳ 待排 |
