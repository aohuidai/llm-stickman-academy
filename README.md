# LLM Visual Academy · 大模型数形结合视觉科普

> 面向 AI 研究生、算法工程师与爱思考的年轻人：从 **arXiv 原始论文源码与原图** 出发，用 **Manim 暖白学术纸面风**（`#F8F5EE`）将大模型核心架构与数学机制做成「静音也能一眼看懂」的数形结合动画。

---

## 🎬 已发布成片（Season 1 · 1080p60）

| 集数 | 主题与成片下载 | 原论文 | 时长 / 体积 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **EP01** | [自注意力的几何本质（Self-Attention & $\sqrt{d_k}$）](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention) | Vaswani et al., 2017 ([arXiv:1706.03762](https://arxiv.org/abs/1706.03762)) | `3:12 · 10.32 MiB` | ✅ 已发布 |
| **EP02** | [FlashAttention：同一行输出，两条显存路径](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep02-flash-attention) | Dao et al., 2022 ([arXiv:2205.14135](https://arxiv.org/abs/2205.14135)) | `3:25 · 10.02 MiB` | ✅ 已发布 |
| **EP03** | [RoPE 旋转位置编码的复平面几何](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep03-rope) | Su et al., 2021 ([arXiv:2104.09864](https://arxiv.org/abs/2104.09864)) | `3:16 · 10.45 MiB` | ✅ 已发布 |
| **EP04** | [DeepSeek MLA：KV 压缩与矩阵吸收](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep04-deepseek-mla) | DeepSeek-AI, 2024 ([arXiv:2405.04434](https://arxiv.org/abs/2405.04434)) | `3:08 · 10.02 MiB` | ✅ 已发布 |

---

### [EP04 · DeepSeek MLA：KV 压缩与矩阵吸收](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep04-deepseek-mla)

![EP04 Cover](episodes/ep04_deepseek_mla/thumbnail.png)

- **成片下载**：[`ep04-deepseek-mla-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep04-deepseek-mla)（`1920×1080 · 60fps · 3 分 08 秒 · 10.02 MiB · -16 LUFS`）
- **原论文溯源**：DeepSeek-AI, *DeepSeek-V2* ([arXiv:2405.04434](https://arxiv.org/abs/2405.04434))
- **全片脉络**：从原论文 Figure 3（MHA → GQA → MQA → MLA）出发，用 DeepSeek-V2 真实维度（`5120 → 512` 潜在向量 `c_n^{KV}`、`128×128` 多头升维）讲清低秩联合压缩、推理期矩阵吸收 $A_i=(W_i^{UQ})^\top W_i^{UK}$ 与 $B_i=W_i^O W_i^{UV}$、旋转矩阵 $R_{n-m}$ 夹在中间如何破坏吸收及 **Decoupled RoPE** 共享位置键 $k_n^R$ 解法，最终回扣每词元 `34,560` 元素、KV 缓存下降 `93.3%` 与 `5.76×` 生成吞吐实测。

![EP04 Highlight Preview](episodes/ep04_deepseek_mla/preview.gif)

---

### [EP03 · RoPE 旋转位置编码的复平面几何](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep03-rope)

![EP03 Cover](episodes/ep03_rope/thumbnail.png)

- **成片下载**：[`ep03-rope-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep03-rope)（`1920×1080 · 60fps · 3 分 16 秒 · 10.45 MiB · -16 LUFS`）
- **原论文溯源**：Su et al., *RoFormer: Enhanced Transformer with Rotary Position Embedding* ([arXiv:2104.09864](https://arxiv.org/abs/2104.09864))
- **全片脉络**：从词序盲区与加性位置编码交叉项切入，在单位圆复平面直观展现 $(R_m q)^\top (R_n k) = q^\top R_{n-m} k$ 的相对位移不变性，展开 4 维双频分块旋转（$\theta_0=1, \theta_1=0.01$）与 $50\times$ 微角放大，用矢量解析曲线精确重现原论文 Figure 2 的长程衰减上界 $B(t)$（式 37），收束于完整注意力流与 Table 1 / Table 5 实测。

![EP03 Highlight Preview](episodes/ep03_rope/preview.gif)

---

### [EP02 · FlashAttention：同一行输出，两条显存路径](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep02-flash-attention)

![EP02 Cover](episodes/ep02_flash_attention/thumbnail.png)

- **成片下载**：[`ep02-flash-attention-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep02-flash-attention)（`1920×1080 · 60fps · 3 分 25 秒 · 10.02 MiB · -16 LUFS`）
- **原论文溯源**：Dao et al., *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness* (NeurIPS 2022 · [arXiv:2205.14135](https://arxiv.org/abs/2205.14135))
- **全片脉络**：以可精确有理数复算的四词真例贯穿全片，从 A100 真实存储层级（`108 SM · 192 KB/SM ≈ 20 MB SRAM · 19 TB/s` vs `40 GB HBM · 1.5 TB/s`）与标准实现 $O(N^2)$ 显存往返切入，动态推演 Algorithm 1 的 $B_r=1, B_c=2$ 片上分块双循环与 Online Softmax 增量基准重缩放（$m=\ln 2 \to \ln 4$，精确复原 $o_4=2.00$），最后回扣反向按块重算的 $O(N)$ 辅存与 Fig. 5 `2–4×` 加速实测。

![EP02 Highlight Preview](episodes/ep02_flash_attention/preview.gif)

---

### [EP01 · Attention Is All You Need：自注意力的几何本质](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention)

![EP01 Cover](episodes/ep01_self_attention/thumbnail.png)

- **成片下载**：[`ep01-self-attention-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention)（`1920×1080 · 60fps · 3 分 12 秒 · 10.32 MiB · -16 LUFS`）
- **原论文溯源**：Vaswani et al., *Attention Is All You Need* (NeurIPS 2017 · [arXiv:1706.03762](https://arxiv.org/abs/1706.03762))
- **全片脉络**：还原原论文 Figure 4 跨词指代 `its → Law`、二维 $Q/K$ 点积投影、Footnote 4 $\sqrt{d_k}$ 方差展宽与 Softmax 梯度消失实验、Value 语义漂移与 8 头并行及 Figure 1/2 完整架构。

![EP01 Highlight Preview](episodes/ep01_self_attention/preview.gif)

---

## 🏛️ 工程与多智能体生产架构

```text
academy_ui/                      # 暖白学术风 Manim 设计系统（唯一配色/安全区/组件/音画/质检真源）
  ├── theme.py                   # #F8F5EE 纸底、安全区约束、AcademicScene 绝对拍点时钟
  ├── components.py              # Token 词卡、连续色阶向量条、自动对比度热力矩阵、权重弦线、多段着色公式卡
  ├── audio_pipeline.py          # 沉稳中文 TTS 对齐、Pillow 暖白单行字幕合成、-16 LUFS 双遍响度母带
  ├── qa_inspector.py            # AST 防台词复读/防 Unicode 豆腐块门禁、字幕长度校验、暖白密度检测
  └── episode_builder.py         # 通用 1080p60 并行终渲、锁帧、逐句同步字幕、封面与硬质检
episodes/
  ├── ep01_self_attention/       # EP01 自注意力的几何本质
  ├── ep02_flash_attention/      # EP02 FlashAttention 片上分块与 Online Softmax
  ├── ep03_rope/                 # EP03 RoPE 旋转位置编码复平面几何
  └── ep04_deepseek_mla/         # EP04 DeepSeek MLA 低秩 KV 压缩与矩阵吸收
tests/
  └── test_academy_ui.py         # 组件库与质检规则单元测试
```

完整排期见 [CURRICULUM.md](CURRICULUM.md)（接下来依次推进 **EP05 GRPO** → **EP06 PagedAttention** → **EP07 Speculative Decoding** → **EP08 DPO** → **EP09 Mamba SSM** → **EP10 Mixtral MoE**）。
