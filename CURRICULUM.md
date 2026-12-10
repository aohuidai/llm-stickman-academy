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
| **EP08** | `ep08-dpo` | Rafailov et al., *Direct Preference Optimization* ([2305.18290](https://arxiv.org/abs/2305.18290)) | RLHF 四模型复杂度、KL 约束最优策略闭式解 $\pi^*\propto\pi_{\text{ref}}\exp(r/\beta)$、代数反解消去 Reward Model 与隐式奖励边际梯度 | ✅ 已发布 |
| **EP09** | `ep09-mamba-ssm` | Gu & Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces* ([2312.00752](https://arxiv.org/abs/2312.00752)) | $O(N^2)$ 注意力与 LTI 状态空间局限、输入依赖的选择性门控 $\Delta(x), B(x), C(x)$、SRAM 硬件感知并行结合律扫描（Parallel Scan） | ✅ 已发布 |
| **EP10** | `ep10-moe-routing` | Jiang et al., *Mixtral of Experts* ([2401.04088](https://arxiv.org/abs/2401.04088)) | 稠密 FFN 算力墙与稀疏 MoE（8 选 2 Top-K 门控）、47B 总参数 vs 13B 激活参数几何剖面、路由器负载均衡与实证专业分工 | ✅ 已发布 |

## Season 2 · 核心构建模块与高效扩展（持续自动扩列）

| 集数 | Slug | 原论文与 arXiv | 核心数形主线 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **EP11** | `ep11-rmsnorm-radial-geometry` | Zhang & Sennrich, *Root Mean Square Layer Normalization* ([1910.07467](https://arxiv.org/abs/1910.07467)) | 同射线两点对比 LayerNorm 减均值方向偏转 vs RMSNorm 径向收缩至 $\sqrt{n}$ 球面、逐维增益从圆到椭圆及 WMT14 Table 4 提速实测 | ✅ 已发布 |
| **EP12** | `ep12-lora-low-rank` | Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models* ([2106.09685](https://arxiv.org/abs/2106.09685)) | 冻结权重旁路低秩分解 $\Delta W = BA$、秩 1 共线 vs 秩 2 成面几何、零初始化与推理期无延迟合并 | ✅ 已发布 |
| **EP13** | `ep13-chinchilla-compute-optimal` | Hoffmann et al., *Training Compute-Optimal Large Language Models* ([2203.15556](https://arxiv.org/abs/2203.15556)) | 固定算力预算 $C \approx 6ND$ 的等算力曲线包络、参数量与词元数同比例缩放与 Chinchilla vs Gopher 对比 | ✅ 已发布 |
| **EP14** | `ep14-swiglu-gated-ffn` | Shazeer, *GLU Variants Improve Transformer* ([2002.05202](https://arxiv.org/abs/2002.05202)) | 标准两矩阵 FFN 与门控线性单元三矩阵双支路、Swish 门控乘法调制与等参数宽度 $2/3$ 缩减 | ✅ 已发布 |
| **EP15** | `ep15-albert-parameter-sharing` | Lan et al., *ALBERT: A Lite BERT for Self-supervised Learning of Language Representations* ([1909.11942](https://arxiv.org/abs/1909.11942)) | 因式分解词嵌入矩阵 $V \times E \times H$、跨层参数共享轨迹与句子顺序预测（SOP） | ✅ 已发布 |
| **EP16** | `ep16-bert-masked-pretraining` | Devlin et al., *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding* ([1810.04805](https://arxiv.org/abs/1810.04805)) | 双向自注意力上下文掩码语言建模（MLM `80/10/10` 策略）与下游统一微调范式 | ✅ 已发布 |
| **EP17** | `ep17-longformer-sliding-window` | Beltagy et al., *Longformer: The Long-Document Transformer* ([2004.05150](https://arxiv.org/abs/2004.05150)) | 滑动窗口局部注意力、空洞扩张窗口与全局词元组合实现 $O(N)$ 长文档注意力稀疏模式 | ✅ 已发布 |
| **EP18** | `ep18-switch-top-one-routing` | Fedus et al., *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity* ([2101.03961](https://arxiv.org/abs/2101.03961)) | Top-1 单专家路由简化、专家容量因子（Capacity Factor）与可微负载均衡辅助损失 | ✅ 已发布 |
| **EP19** | `ep19-gqa-shared-kv-heads` | Ainslie et al., *GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints* ([2305.13245](https://arxiv.org/abs/2305.13245)) | MHA 与 MQA 之间的分组键值头共享光谱、均值池化 Uptraining 与带宽-质量帕累托前沿 | ✅ 已发布 |
| **EP20** | `ep20-flashattention-two-work-partitioning` | Dao, *FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning* ([2307.08691](https://arxiv.org/abs/2307.08691)) | 延迟循环末缩放削减非矩阵乘 FLOPs、序列维并行调度与 Warp 级 Split-Q 零共享显存归约 | ✅ 已发布 |
| **EP21** | `ep21-transformer-xl-segment-memory` | Dai et al., *Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context* ([1901.02860](https://arxiv.org/abs/1901.02860)) | 段级递归缓存 $\mathrm{SG}(h_{\tau-1})$、相对位置编码四项分解与跨层线性扩展的有效上下文窗口 | ✅ 已发布 |
| **EP22** | `ep22-t5-span-corruption` | Raffel et al., *Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer* ([1910.10683](https://arxiv.org/abs/1910.10683)) | 统一文本到文本任务前缀、哨兵片段损坏目标、Teacher Forcing 掩码与完整标签序列路径概率 | ✅ 已发布 |
| **EP23** | `ep23-gshard-expert-routing` | Lepikhin et al., *GShard: Scaling Giant Models with Conditional Computation and Automatic Sharding* ([2006.16668](https://arxiv.org/abs/2006.16668)) | 组内 Top-2 局部重归一化、容量上限与次选随机路由、双程 AllToAll 通信及负载均衡辅助损失 | ✅ 已发布 |
| **EP24** | `ep24-gptq-weight-quantization` | Frantar et al., *GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers* ([2210.17323](https://arxiv.org/abs/2210.17323)) | 二维损失等高线切点补偿、逆海森 Cholesky 列块延迟更新与 OPT-175B 4-bit 困惑度对比 | ✅ 已发布 |
| **EP25** | `ep25-instructgpt-human-feedback` | Ouyang et al., *Training language models to follow instructions with human feedback* ([2203.02155](https://arxiv.org/abs/2203.02155)) | 同一代码题贯穿 SFT、成对排序奖励分差、KL 惩罚回报与 PPO 裁剪目标及人工偏好实测 | ✅ 已发布 |
| **EP26** | `ep26-pre-ln-post-ln` | Xiong et al., *On Layer Normalization in the Transformer Architecture* ([2002.04745](https://arxiv.org/abs/2002.04745)) | LayerNorm 几何、Post-LN vs Pre-LN 残差梯度通道、初始化梯度尺度定理 1 与预热曲线 | ✅ 已发布 |
| **EP27** | `ep27-rag-retrieval-generation` | Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* ([2005.11401](https://arxiv.org/abs/2005.11401)) | DPR 内积检索权重、RAG-Sequence vs RAG-Token 边缘化对比与跨文档证据路径展开 | ✅ 已发布 |
| **EP28** | `ep28-self-consistency-decoding` | Wang et al., *Self-Consistency Improves Chain of Thought Reasoning in Language Models* ([2203.11171](https://arxiv.org/abs/2203.11171)) | 同一算术题采样树对比贪心误括与多路径答案边际化投票（`P(19)=0.584 > P(9)=0.416`）及共同误读边界 | ✅ 已发布 |
| **EP29** | `ep29-llm-int8-outliers` | Dettmers et al., *LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale* ([2208.07339](https://arxiv.org/abs/2208.07339)) | 涌现离群特征列成对分离、FP16 外积与 Vector-wise INT8 乘积相加还原同一输出矩阵 | ✅ 已发布 |
| **EP30** | `ep30-qlora-quantized-finetuning` | Dettmers et al., *QLoRA: Efficient Finetuning of Quantized LLMs* ([2305.14314](https://arxiv.org/abs/2305.14314)) | NF4 正态分位 16 级码尺、Double Quantization `0.500→0.127 bit`、BF16 反量化双路低秩梯度与分页显存峰值 | ✅ 已发布 |
| **EP31** | `ep31-multi-query-attention` | Shazeer, *Fast Transformer Decoding: One Write-Head is All You Need* ([1911.02150](https://arxiv.org/abs/1911.02150)) | 正交双查询共享单一键值缓存、单层容量 `2htd → 2td`（缩至 $1/h$）与 WMT14 TPUv2 `12.11×` 解码提速实测 | ✅ 已发布 |
| **EP32** | `ep32-alibi-linear-bias` | Press et al., *Train Short, Test Long: Attention with Linear Biases Enables Input Length Extrapolation* ([2108.12409](https://arxiv.org/abs/2108.12409)) | 静态线性距离偏置因果矩阵、远词反超阈值、8 头几何斜率 $2^{-h}$ 与 WikiText-103 长度外推及滑窗评估辨析 | ✅ 已发布 |
| **EP33** | `ep33-induction-heads` | Olsson et al., *In-context Learning and Induction Heads* ([2209.11895](https://arxiv.org/abs/2209.11895)) | 双层注意力诱导头电路与上下文学习相变（注：arXiv 为纯 PDF 无 `.tex` 源码，待人工确认是否放宽源码门禁） | ⏸️ 暂搁（无 `.tex`） |
| **EP34** | `ep34-smoothquant-int8` | Xiao et al., *SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models* ([2211.10438](https://arxiv.org/abs/2211.10438)) | 异常通道挤占 INT8 零码、对角等价缩放 $s_j=A_j^\alpha/B_j^{1-\alpha}$、平滑前后 W8A8 误差热图与 OPT-175B Table 3 实测 | ✅ 已发布 |
| **EP35** | `ep35-streaming-attention-sinks` | Xiao et al., *Efficient Streaming Language Models with Attention Sinks* ([2309.17453](https://arxiv.org/abs/2309.17453)) | 首列逐出分母塌缩与输出漂移、固定 4 槽+环形尾 KV 缓存与连续 RoPE 重标、PG19 400K 实测及直接回看边界 | ✅ 已发布 |
| **EP36** | `ep36-kaplan-scaling-laws` | Kaplan et al., *Scaling Laws for Neural Language Models* ([2001.08361](https://arxiv.org/abs/2001.08361)) | 参数量、数据量与算力的幂律交叉熵缩放规律与瓶颈转换 | ⏳ 待恢复生产 |
| **EP37** | `ep37-zero-state-partitioning` | Rajbhandari et al., *ZeRO: Memory Optimizations Toward Training Trillion Parameter Models* ([1910.02054](https://arxiv.org/abs/1910.02054)) | 数据并行冗余剖析与 ZeRO-1/2/3 分片释放显存机制 | ⏳ 待恢复生产 |
| **EP38** | `ep38-chain-of-thought-prompting` | Wei et al., *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models* ([2201.11903](https://arxiv.org/abs/2201.11903)) | 中间推理步骤展开与多步算术/符号推理涌现 | ⏳ 待恢复生产 |
| **EP39** | `ep39-speculative-sampling` | Chen et al., *Accelerating Large Language Model Decoding with Speculative Sampling* ([2302.01318](https://arxiv.org/abs/2302.01318)) | 修改拒绝采样与并行草稿验证无损加速 | ⏳ 待恢复生产 |
| **EP40** | `ep40-ring-attention` | Liu et al., *Ring Attention with Blockwise Transformers for Near-Infinite Context* ([2310.01889](https://arxiv.org/abs/2310.01889)) | 跨设备环形 KV 传递与通信-计算重叠实现百万级上下文注意力 | ⏳ 待恢复生产 |
