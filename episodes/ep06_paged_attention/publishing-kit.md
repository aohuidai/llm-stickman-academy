# EP06 · KV Cache 与 PagedAttention

## 备选标题

1. 六把椅子空着，为什么还要等位？
2. vLLM 如何给第五个词元找座位？
3. 两个回答，一份前缀：白板演示写时复制
4. 九个词元占几页？算清 KV Cache 尾页浪费
5. 从餐厅订座到 GPU 页表，读懂 PagedAttention

## Bilibili / YouTube 简介

餐厅给四个人圈出十把椅子，门外又来了一桌。跟着老板把连续预留改成按需分页，再把第五个词元拖到物理二号槽。分叉产生两个回答时，哪一页可以一直共用，哪一页要先复制？片尾用九个词元算一笔尾页账。

[Kwon 等，SOSP 2023](https://doi.org/10.1145/3600006.3613165)

## 章节

- 00:00 餐厅等位
- 00:18 键值缓存
- 00:53 页表与物理槽
- 01:36 共享前缀
- 01:52 写时复制
- 02:07 尾页账单
- 02:35 按需分配

## 置顶评论

如果分叉时最后一页刚好写满，乙追加一个词元时，还需要复制旧页吗？

#PagedAttention #vLLM #KVCache #大模型推理 #显存管理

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

《Carefree》取开头 178.542 秒，与白板动画同步，片头淡入 0.50 秒，片尾淡出 0.85 秒。以旁白驱动侧链压缩，音乐综合响度低于旁白 26 LU。

- Back 001 · 79.631 秒 · 选中新键值块。调整增益并混入立体声。
- Book Place1 · 83.639 秒 · 物理二号槽落位。调整增益并混入立体声。
