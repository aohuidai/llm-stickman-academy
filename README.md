# LLM Visual Academy · 大模型数形结合视觉科普

> 面向 AI 研究生、算法工程师与爱思考的年轻人：从 **arXiv 原始论文源码与原图** 出发，用 **Manim 暖白学术纸面风**（`#F8F5EE`）将大模型核心架构与数学机制做成「静音也能一眼看懂」的数形结合动画。

---

## 🎬 已发布成片（Season 1 & 2 · 1080p60）

| 集数 | 主题与成片下载 | 原论文 | 时长 / 体积 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **EP01** | [自注意力的几何本质（Self-Attention & $\sqrt{d_k}$）](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep01-self-attention) | Vaswani et al., 2017 ([arXiv:1706.03762](https://arxiv.org/abs/1706.03762)) | `3:12 · 10.32 MiB` | ✅ 已发布 |
| **EP02** | [FlashAttention：同一行输出，两条显存路径](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep02-flash-attention) | Dao et al., 2022 ([arXiv:2205.14135](https://arxiv.org/abs/2205.14135)) | `3:25 · 10.02 MiB` | ✅ 已发布 |
| **EP03** | [RoPE 旋转位置编码的复平面几何](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep03-rope) | Su et al., 2021 ([arXiv:2104.09864](https://arxiv.org/abs/2104.09864)) | `3:16 · 10.45 MiB` | ✅ 已发布 |
| **EP04** | [DeepSeek MLA：KV 压缩与矩阵吸收](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep04-deepseek-mla) | DeepSeek-AI, 2024 ([arXiv:2405.04434](https://arxiv.org/abs/2405.04434)) | `3:08 · 10.02 MiB` | ✅ 已发布 |
| **EP05** | [从 PPO 到 GRPO：用组内奖励估计优势](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep05-grpo) | Shao et al., 2024 ([arXiv:2402.03300](https://arxiv.org/abs/2402.03300)) | `3:29 · 10.77 MiB` | ✅ 已发布 |
| **EP06** | [PagedAttention 如何管理 KV 缓存](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep06-paged-attention) | Kwon et al., SOSP 2023 ([arXiv:2309.06180](https://arxiv.org/abs/2309.06180)) | `3:08 · 8.60 MiB` | ✅ 已发布 |
| **EP07** | [投机解码如何保持目标分布](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep07-speculative-decoding) | Leviathan et al., ICML 2023 ([arXiv:2211.17192](https://arxiv.org/abs/2211.17192)) | `2:59 · 8.55 MiB` | ✅ 已发布 |
| **EP08** | [DPO 直接偏好优化：从策略概率读出隐式奖励](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep08-dpo) | Rafailov et al., NeurIPS 2023 ([arXiv:2305.18290](https://arxiv.org/abs/2305.18290)) | `3:21 · 10.33 MiB` | ✅ 已发布 |
| **EP09** | [Mamba 选择性状态空间：从固定核到输入门控](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep09-mamba-ssm) | Gu & Dao, 2023 ([arXiv:2312.00752](https://arxiv.org/abs/2312.00752)) | `3:07 · 9.68 MiB` | ✅ 已发布 |
| **EP10** | [Mixtral 的稀疏路由：47B 总参数，每个词元激活约 13B](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep10-moe-routing) | Jiang et al., 2024 ([arXiv:2401.04088](https://arxiv.org/abs/2401.04088)) | `3:09 · 8.25 MiB` | ✅ 已发布 |
| **EP11** | [RMSNorm：沿射线做归一化](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep11-rmsnorm) | Zhang & Sennrich, NeurIPS 2019 ([arXiv:1910.07467](https://arxiv.org/abs/1910.07467)) | `3:16 · 7.72 MiB` | ✅ 已发布 |

---

### [EP11 · RMSNorm：沿射线做归一化](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep11-rmsnorm)

![EP11 Cover](episodes/ep11_rmsnorm_radial_geometry/thumbnail.png)

- **成片下载**：[`ep11-rmsnorm-radial-geometry-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep11-rmsnorm)（`1920×1080 · 60fps · 3 分 16 秒 · -16 LUFS`）
- **原论文溯源**：Biao Zhang & Rico Sennrich, *Root Mean Square Layer Normalization* (NeurIPS 2019 · [arXiv:1910.07467](https://arxiv.org/abs/1910.07467))
- **全片脉络**：以同射线两点 $A=(3,1),\,B=(6,2)$ 贯穿二维几何与 512 维特征行：对比 LayerNorm 沿对角线 $y=x$ 减均值投影至 $x+y=0$ 引发的方向偏转，推导 RMSNorm 直接按 $\mathrm{RMS}(\mathbf a)=\sqrt{5}$ 沿原射线收缩到圆 $u_1^2+u_2^2=2$（$n$ 维半径 $\sqrt{n}$）、可学习增益 $g=(2,1/2)$ 将圆变形为椭圆 $z_1^2/8+2z_2^2=1$ 仍保持正缩放不变性，并回扣 Table 4 WMT14 EN–DE 提速 `6.9%`（`248s → 231s`）且 SacreBLEU 持平实测。

![EP11 Highlight Preview](episodes/ep11_rmsnorm_radial_geometry/preview.gif)

---

### [EP10 · Mixtral 的稀疏路由：47B 总参数，每个词元激活约 13B](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep10-moe-routing)

![EP10 Cover](episodes/ep10_moe_routing/thumbnail.png)

- **成片下载**：[`ep10-moe-routing-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep10-moe-routing)（`1920×1080 · 60fps · 3 分 09 秒 · -16 LUFS`）
- **原论文溯源**：Jiang et al., *Mixtral of Experts* ([arXiv:2401.04088](https://arxiv.org/abs/2401.04088))
- **全片脉络**：从 Fig. 8 Python 缩进真例 `self.gate = gate` 切入，逐步演算出 8 专家门控打分 $\ell=xW_g$、Top-2 掩码 Softmax（$0.73/0.27$）与加权向量合流 $y=(1.46,1.08)$；按 Table 1 拆解每专家 $3dh$ 参数与共享注意力如何造成 $13/47 > 2/8$；用原论文 Fig. 7 真实向量柱高与 Table 5 Github 相邻词元复选率（`14.9% / 28.1% / 19.7%` vs `12.5%` 均匀基线）呈现路由实证，并以 Season 1 十集架构图谱收束。

![EP10 Highlight Preview](episodes/ep10_moe_routing/preview.gif)

---

### [EP09 · Mamba 选择性状态空间：从固定核到输入门控](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep09-mamba-ssm)

![EP09 Cover](episodes/ep09_mamba_ssm/thumbnail.png)

- **成片下载**：[`ep09-mamba-ssm-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep09-mamba-ssm)（`1920×1080 · 60fps · 3 分 07 秒 · -16 LUFS`）
- **原论文溯源**：Albert Gu & Tri Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces* ([arXiv:2312.00752](https://arxiv.org/abs/2312.00752))
- **全片脉络**：围绕 Selective Copying 穿插噪声序列，先揭示固定步长 LTI 状态空间（$\bar A=0.5$）在无关词元上盲目衰减的几何局限；再演示输入依赖的选择性步长 $\Delta_t=\mathrm{softplus}(z_t)$ 如何在噪声步近乎冻结状态、在信号步立刻覆写，拆解仿射复合结合律如何让时变递推以 $O(\log L)$ 树深度在 SRAM 内完成硬件感知并行扫描，并对应 Table 1 `56.4% → 99.8%` 实证。

![EP09 Highlight Preview](episodes/ep09_mamba_ssm/preview.gif)

---

### [EP08 · DPO 直接偏好优化：从策略概率读出隐式奖励](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep08-dpo)

![EP08 Cover](episodes/ep08_dpo/thumbnail.png)

- **成片下载**：[`ep08-dpo-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep08-dpo)（`1920×1080 · 60fps · 3 分 21 秒 · -16 LUFS`）
- **原论文溯源**：Rafailov et al., *Direct Preference Optimization: Your Language Model is Secretly a Reward Model* (NeurIPS 2023 · [arXiv:2305.18290](https://arxiv.org/abs/2305.18290))
- **全片脉络**：沿论文 Table 6 真例 `x low-cal → cut back on calories vs lose weight`，拆解 RLHF 两阶段四模型优化链条；严格推演 KL 约束最优策略闭式解 $\pi^*(y|x)\propto \pi_{\mathrm{ref}}(y|x)\exp(r(x,y)/\beta)$、反解 $r$ 后在 Bradley-Terry 差值中直接消去配分函数 $Z(x)$，并可视化梯度权重 $\sigma(\hat r_\theta(y_l)-\hat r_\theta(y_w))$ 如何自动放大误排序样本的纠正力度。

![EP08 Highlight Preview](episodes/ep08_dpo/preview.gif)

---

### [EP07 · 投机解码如何保持目标分布](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep07-speculative-decoding)

![EP07 Cover](episodes/ep07_speculative_decoding/thumbnail.png)

- **成片下载**：[`ep07-speculative-decoding-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep07-speculative-decoding)（`1920×1080 · 60fps · 2 分 59 秒 · 8.55 MiB`） · [arXiv:2211.17192](https://arxiv.org/abs/2211.17192)

### [EP06 · PagedAttention 如何管理 KV 缓存](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep06-paged-attention)

![EP06 Cover](episodes/ep06_paged_attention/thumbnail.png)

- **成片下载**：[`ep06-paged-attention-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep06-paged-attention)（`1920×1080 · 60fps · 3 分 08 秒 · 8.60 MiB`） · [arXiv:2309.06180](https://arxiv.org/abs/2309.06180)

### [EP05 · 从 PPO 到 GRPO：用组内奖励估计优势](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep05-grpo)

![EP05 Cover](episodes/ep05_grpo/thumbnail.png)

- **成片下载**：[`ep05-grpo-1080p60.mp4`](https://github.com/aohuidai/llm-stickman-academy/releases/tag/v1.0-ep05-grpo)（`1920×1080 · 60fps · 3 分 29 秒 · 10.77 MiB`） · [arXiv:2402.03300](https://arxiv.org/abs/2402.03300)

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
  ├── ep07_speculative_decoding/ # EP07 Speculative Decoding 残差补抽与分布等价
  ├── ep08_dpo/                  # EP08 DPO KL 约束闭式反解与隐式奖励梯度
  ├── ep09_mamba_ssm/            # EP09 Mamba 选择性状态空间与并行结合律扫描
  ├── ep10_moe_routing/          # EP10 Mixtral 8选2稀疏门控与架构全景
  └── ep11_rmsnorm_radial_geometry/ # EP11 RMSNorm 沿射线归一化与增益椭圆
tests/
  └── test_academy_ui.py         # 组件库与质检规则单元测试
```

完整排期见 [CURRICULUM.md](CURRICULUM.md)（Season 1 十集全员完结，现已进入 Season 2：**EP11 RMSNorm** 已发布，接下来持续推进 **EP12 LoRA** → **EP13 Chinchilla Scaling Laws** → **EP14 SwiGLU** → **EP15 ALBERT** 及自动扩列专题）。
