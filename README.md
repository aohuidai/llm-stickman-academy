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
| **EP05** | [从 PPO 到 GRPO：用组内奖励估计优势](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep05-grpo) | Shao et al., 2024 ([arXiv:2402.03300](https://arxiv.org/abs/2402.03300)) | `3:29 · 10.77 MiB` | ✅ 已发布 |
| **EP06** | [PagedAttention 如何管理 KV 缓存](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep06-paged-attention) | Kwon et al., SOSP 2023 ([arXiv:2309.06180](https://arxiv.org/abs/2309.06180)) | `3:08 · 8.60 MiB` | ✅ 已发布 |
| **EP07** | [投机解码如何保持目标分布](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep07-speculative-decoding) | Leviathan et al., ICML 2023 ([arXiv:2211.17192](https://arxiv.org/abs/2211.17192)) | `2:59 · 8.55 MiB` | ✅ 已发布 |

---

### [EP07 · 投机解码如何保持目标分布](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep07-speculative-decoding)

![EP07 Cover](episodes/ep07_speculative_decoding/thumbnail.png)

- **成片下载**：[`ep07-speculative-decoding-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep07-speculative-decoding)（`1920×1080 · 60fps · 2 分 59 秒 · -16 LUFS`）
- **原论文溯源**：Leviathan et al., *Fast Inference from Transformers via Speculative Decoding* (ICML 2023 · [arXiv:2211.17192](https://arxiv.org/abs/2211.17192))
- **全片脉络**：围绕原论文 Figure 1 真例 `japan ' s benchmark bond → nikkei`，剖析自回归串行访存瓶颈、小模型草稿 + 大模型单次并行验证、接受概率 $\min(1, p/q)$ 与残差重采样 $p'=\mathrm{norm}((p-q)_+)$，用几何柱状图严格证明 $m(x)+(1-\beta)p'(x)=p(x)$ 零分布误差，并回扣期望加速公式与 Table 2 `2.6×` 实测。

![EP07 Highlight Preview](episodes/ep07_speculative_decoding/preview.gif)

---

### [EP06 · PagedAttention 如何管理 KV 缓存](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep06-paged-attention)

![EP06 Cover](episodes/ep06_paged_attention/thumbnail.png)

- **成片下载**：[`ep06-paged-attention-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep06-paged-attention)（`1920×1080 · 60fps · 3 分 08 秒 · -16 LUFS`）
- **原论文溯源**：Kwon et al., *Efficient Memory Management for Large Language Model Serving with PagedAttention* (SOSP 2023 · [arXiv:2309.06180](https://arxiv.org/abs/2309.06180))
- **全片脉络**：沿原论文 Fig. 6/8 的真例 `Four score and seven years ago our ...`，拆解 OPT-13B 单词元 `800 KiB` KV 缓存与连续分配的内外部碎片（Fig. 2 利用率 `20.4%–38.2%`），演示虚拟分页 `Block Table` 非连续映射、按需增块、并行采样的零拷贝前缀共享与写时复制（Copy-on-Write）及 `4.3×` 批量 / `1.7–2.7×` 请求率实测。

![EP06 Highlight Preview](episodes/ep06_paged_attention/preview.gif)

---

### [EP05 · 从 PPO 到 GRPO：用组内奖励估计优势](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep05-grpo)

![EP05 Cover](episodes/ep05_grpo/thumbnail.png)

- **成片下载**：[`ep05-grpo-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep05-grpo)（`1920×1080 · 60fps · 3 分 29 秒 · -16 LUFS`）
- **原论文溯源**：Shao et al., *DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models* ([arXiv:2402.03300](https://arxiv.org/abs/2402.03300))
- **全片脉络**：以 GSM8K 真题贯穿全片，对照原论文 Figure 4 拆解 PPO 价值网络显存重负与稀疏终局奖励难题，精确推演 GRPO 组内相对优势 $\hat{A}_i=(r_i-\mu)/\sigma$、正负优势裁剪代理目标曲线（$\epsilon=0.20$）、非负无偏 KL 估计器 $u-\log u-1$，以及结果监督 vs 过程监督步级回传与 Table 5 `MATH 51.7%` 实测。

![EP05 Highlight Preview](episodes/ep05_grpo/preview.gif)

---

### [EP04 · DeepSeek MLA：KV 压缩与矩阵吸收](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep04-deepseek-mla)

![EP04 Cover](episodes/ep04_deepseek_mla/thumbnail.png)

- **成片下载**：[`ep04-deepseek-mla-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep04-deepseek-mla)（`1920×1080 · 60fps · 3 分 08 秒 · 10.02 MiB`） · [arXiv:2405.04434](https://arxiv.org/abs/2405.04434)

### [EP03 · RoPE 旋转位置编码的复平面几何](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep03-rope)

![EP03 Cover](episodes/ep03_rope/thumbnail.png)

- **成片下载**：[`ep03-rope-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep03-rope)（`1920×1080 · 60fps · 3 分 16 秒 · 10.45 MiB`） · [arXiv:2104.09864](https://arxiv.org/abs/2104.09864)

### [EP02 · FlashAttention：同一行输出，两条显存路径](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep02-flash-attention)

![EP02 Cover](episodes/ep02_flash_attention/thumbnail.png)

- **成片下载**：[`ep02-flash-attention-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep02-flash-attention)（`1920×1080 · 60fps · 3 分 25 秒 · 10.02 MiB`） · [arXiv:2205.14135](https://arxiv.org/abs/2205.14135)

### [EP01 · Attention Is All You Need：自注意力的几何本质](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention)

![EP01 Cover](episodes/ep01_self_attention/thumbnail.png)

- **成片下载**：[`ep01-self-attention-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention)（`1920×1080 · 60fps · 3 分 12 秒 · 10.32 MiB`） · [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)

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
  ├── ep04_deepseek_mla/         # EP04 DeepSeek MLA 低秩 KV 压缩与矩阵吸收
  ├── ep05_grpo/                 # EP05 GRPO 组内相对优势与无偏 KL
  ├── ep06_paged_attention/      # EP06 PagedAttention 虚拟分页与写时复制
  └── ep07_speculative_decoding/ # EP07 Speculative Decoding 残差补抽与分布等价
tests/
  └── test_academy_ui.py         # 组件库与质检规则单元测试
```

完整排期见 [CURRICULUM.md](CURRICULUM.md)（接下来依次推进 **EP08 DPO** → **EP09 Mamba SSM** → **EP10 Mixtral MoE** 及后续扩列专题）。
