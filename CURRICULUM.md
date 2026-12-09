# Season 1 Curriculum · 大模型数形结合视觉科普（暖白学术纸面风）

> 面向 AI/CS 研究生、算法工程师与爱思考的年轻人：每集严格溯源 **arXiv 原始论文 PDF 与 `.tex` 源码/原图**，遵循「单一真例一竿到底 + 严格可复算数学 + 暖白学术纸面美学（`#F8F5EE`）+ 静音也能看懂」四大铁律。

| 集数 | Slug | 原论文与 arXiv | 核心数形主线 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **EP01** | `ep01-self-attention` | Vaswani et al., *Attention Is All You Need* ([1706.03762](https://arxiv.org/abs/1706.03762)) | Fig. 4 跨词指代、$Q/K/V$ 平面投影、Footnote 4 $\sqrt{d_k}$ 方差与梯度塌缩、多头并轨与架构总览 | ✅ 已发布 |
| **EP02** | `ep02-flash-attention` | Dao et al., *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness* ([2205.14135](https://arxiv.org/abs/2205.14135)) | GPU HBM/SRAM 带宽悬崖、$O(N^2)$ 显存读写瓶颈、片上分块 Tiling 与零误差 Online Softmax 增量重缩放（Algorithm 1） | ✅ 已发布 |
| **EP03** | `ep03-rope` | Su et al., *RoFormer: Enhanced Transformer with Rotary Position Embedding* ([2104.09864](https://arxiv.org/abs/2104.09864)) | 绝对加性编码局限、二维复平面旋转矩阵 $R_{\Theta,m}^d$、相对位置内积不变性 $(R_m q)^\top (R_n k)=q^\top R_{n-m}k$、多频时钟与长程衰减 | ✅ 已发布 |
| **EP04** | `ep04-deepseek-mla` | DeepSeek-AI, *DeepSeek-V2* ([2405.04434](https://arxiv.org/abs/2405.04434)) | MHA/GQA/MQA/MLA 的 KV Cache 对比（Fig. 3）、低秩联合压缩 $c_t^{KV}$、推理期矩阵吸收 $W^{UQ\top}W^{UK}$ 与 Decoupled RoPE 解耦 | ✅ 已发布 |
| **EP05** | `ep05-grpo` | Shao et al., *DeepSeekMath* ([2402.03300](https://arxiv.org/abs/2402.03300)) | PPO vs GRPO 架构对比（Fig. 4）、去掉 Critic 价值网络、组采样 $\{o_1,\dots,o_G\}$ 与组内相对优势 $\hat{A}_i=(r_i-\mu)/\sigma$ | ✅ 已发布 |
| **EP06** | `ep06-paged-attention` | Kwon et al., *PagedAttention / vLLM* ([2309.06180](https://arxiv.org/abs/2309.06180)) | 连续 KV 预分配的内外部碎片浪费、操作系统虚拟分页映射到 KV Block Table、前缀共享与 Copy-on-Write | ✅ 已发布 |
| **EP07** | `ep07-speculative-decoding` | Leviathan et al., *Fast Inference from Transformers via Speculative Decoding* ([2211.17192](https://arxiv.org/abs/2211.17192)) | 自回归访存带宽墙、草稿模型提议 $\gamma$ 步 + 目标模型单次并行验证、无损拒绝采样 $\min(1, p/q)$ 与残差重采样严格分布等价证明 | ✅ 已发布 |
| **EP08** | `ep08-dpo` | Rafailov et al., *Direct Preference Optimization* ([2305.18290](https://arxiv.org/abs/2305.18290)) | RLHF 四模型复杂度、KL 约束最优策略闭式解 $\pi^*\propto\pi_{\text{ref}}\exp(r/\beta)$、代数反解消去 Reward Model 与隐式奖励边际梯度 | 🔜 生产中 |
| **EP09** | `ep09-mamba-ssm` | Gu & Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces* ([2312.00752](https://arxiv.org/abs/2312.00752)) | $O(N^2)$ 注意力与 LTI 状态空间局限、输入依赖的选择性门控 $\Delta(x), B(x), C(x)$、SRAM 硬件感知并行结合律扫描（Parallel Scan） | ⏳ 排队 |
| **EP10** | `ep10-moe-routing` | Jiang et al., *Mixtral of Experts* ([2401.04088](https://arxiv.org/abs/2401.04088)) | 稠密 FFN 算力墙与稀疏 MoE（8 选 2 Top-K 门控）、47B 总参数 vs 13B 激活参数几何剖面、路由器负载均衡与实证专业分工 | ⏳ 排队 |
