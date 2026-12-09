# SPEC.md — Engineering Specification & Quality Gates

## 1. Environment & Non-Negotiable Server Safety Guardrails

This project runs on an Oracle Cloud ARM64 host (**2 vCPU, 11 GiB RAM, 0 Swap**) hosting critical production Docker containers (`sub2api`, `grok2api`, `aohuidai-blog`, proxies, etc.).

**Mandatory rules for every script, tool, and render job:**
1. **Stay strictly inside `/opt/stickman-llm-studio/project/`** (and read-only access to `/opt/stickman-llm-studio/vendor/stickman-video-director/skills/directing-stickman-videos`, `/opt/stickman-llm-studio/fonts`, `/opt/stickman-llm-studio/.venv`, `/opt/stickman-llm-studio/tools/node22`). NEVER touch `/opt/compose`, `/srv`, `/etc`, Docker containers, or system configs.
2. **Single-threaded rendering & encoding ONLY**:
   - Every `ffmpeg` invocation MUST include `-threads 1` and `nice -n 15` (already inherited when launched via `run-throttled.sh`).
   - Render at **1280×720 (16:9), 24 fps**, `libx264 -preset medium -crf 22 -pix_fmt yuv420p -movflags +faststart`.
   - Stream raw RGB/RGBA frames directly over a pipe to `ffmpeg` (DO NOT dump thousands of uncompressed PNG frames to disk or hold full frame arrays in RAM!). Peak RAM per render MUST stay **< 600 MB**.
   - NEVER spawn parallel render processes or multi-video concurrent encodes. Produce **one episode at a time**, sequentially.
3. **Never print or commit secrets**: No API keys, tokens, cookies, or `/home/ubuntu/.codex/auth.json` contents anywhere in code, logs, or commits.
4. **Keep Git tree clean and lightweight**:
   - Source code, scripts, storyboards, subtitle `.srt`, QA reports `.json`, contact sheets `.png/.jpg`, thumbnails `.png`, and short preview `.gif` (< 5 MB) belong in Git.
   - Full `.mp4` videos and large intermediate `.wav` / `.cache` artifacts go in `episodes/<ep>/output/` (gitignored for raw build cache; finished `.mp4` files are uploaded to GitHub Releases by the coordinator on the Mac).

## 2. Installed Skill Contract (`directing-stickman-videos` · B9 Whiteboard Animation)

Read `/home/ubuntu/.codex/skills/directing-stickman-videos/SKILL.md` and these exact references before writing engine code:
- `references/b9-live-sketch.md`
- `references/b9-live-sketch-acceptance.md`
- `references/b9-live-sketch-review-template.json`
- `references/b-audio-library.md`
- `references/b-delivery-completeness.md`
- `scripts/b9_check_stroke_schedule.py`
- `scripts/audio-library.mjs`
- `scripts/b-delivery-completeness.mjs`

### Mandatory B9 Creative & Technical Standards
1. **True Single-Pen Global Stroke Schedule**:
   - Clean off-white whiteboard `#FDFDFC`, fine dark-ink hand-drawn strokes (`#1C1E21`), restrained semantic accent colors (Cobalt `#2563EB`, Coral `#DC2626`, Emerald `#059669`, Amber `#D97706`).
   - **Global serial drawing**: At any timestamp on a canvas, AT MOST ONE stroke path is actively growing (`peak_simultaneous_writing <= 1`), verified programmatically by running the installed `scripts/b9_check_stroke_schedule.py` on the episode's exported stroke ledger JSON!
   - Visible pen nib/tip indicator moving smoothly along the active stroke, with realistic speed, micro-jitter hand-drawn wobble (deterministic per stroke, NEVER flickering frame-to-frame!), lifts, and readable holds.
   - Useful previous ink stays on the whiteboard and accumulates into a complete visual explanation before clean white-canvas cuts (NO crossfades, NO ghost trails, NO fade-to-black ending!).
2. **Genuine Stickman Acting & Visual Metaphors**:
   - Every episode MUST feature expressive hand-drawn stickman characters (round head, expressive eyes/eyebrows/mouth, dynamic arms/hands pointing/carrying/thinking/reacting) interacting with paper diagrams, matrices, arrows, and props — NOT dry sterile boxes!
3. **Mandatory Live Editor Drag Operation (per B9 acceptance contract)**:
   - Every episode (including the 20s pilot preview) MUST include at least one semantically meaningful **Select → Continuous Owner Drag → Align/Land → Release** operation:
     - Writing pauses cleanly throughout the drag.
     - A dashed selection box + hand/cursor icon attaches to the completed element, moves it continuously across intermediate frames to its target slot/alignment guides, snaps cleanly, releases UI, and retains the landed object while writing resumes!
     - Export exact `editor_drag_evidence` (owner_id, select/motion/land/release intervals, source/intermediate/dest pixel bounds) into the episode QA report.
4. **Voice-First Timing + Semantic Single-Line Chinese Captions**:
   - Synthesize continuous Chinese narration via `/opt/stickman-llm-studio/.venv/bin/edge-tts` (`zh-CN-YunxiNeural`, native 1× rate, zero stretching!).
   - Align every visual beat and subtitle cue to the **actual measured audio timestamps** (using `edge-tts` WordBoundary/SentenceBoundary metadata + exact `ffprobe` segment timings — never fake equal-time splits!).
   - Render **static, single-line gray handwritten captions** (`#565656`, font `/opt/stickman-llm-studio/fonts/LXGWWenKai-Medium.ttf`) cleanly in the dedicated bottom safe band (`y ≈ 648–700` on 1280×720) with generous breathing space below the diagram (`diagram safe area: x ∈ [60, 1220], y ∈ [48, 605]`). No subtitle panel box, no drop shadow, no word-pop bounce.
   - Verify programmatically that zero captions wrap to 2 lines, zero glyphs are missing, and zero diagram strokes intrude into the caption band!
5. **Licensed B-Mode Audio Mix & Credits**:
   - Use `/opt/stickman-llm-studio/tools/node22/bin/node /home/ubuntu/.codex/skills/directing-stickman-videos/scripts/audio-library.mjs` to query and **export** real CC0/CC-BY SFX (restrained soft taps, whooshes, pops, chimes tied to real visual actions/drag landings — never noisy pencil scraping on every stroke!) and a suitable light CC-BY 4.0 background music track from the bundled offline B-mode audio library!
   - Mix voice-first (`narration` loud & clear at ~`-16 LUFS`, `SFX` ~`-14 to -18 dB` below voice, `BGM` ducked cleanly at ~`-24 to -28 dB` below voice with clean fade-in/out).
   - Keep exported `audio/CREDITS.md`, `audio/audio-selection.json`, and episode `music-credits.md` with full license/edit disclosures.
6. **Automated QA & Publishing Kit per Episode**:
   - Generate `contact-sheet.png` (grid of key frames covering opening, drag operation intermediate frames, middle beats, and ending white canvas), `preview.gif` (crisp 640×360 short preview loop < 4 MB for GitHub README), `thumbnail.png` (1280×720 high-CTR whiteboard cover), `publishing-kit.md` (5 titles, Bilibili/YouTube description, verified timestamps, pinned comment hook, tags), `qa-report.json` (stroke schedule pass, drag bounds, caption bounds, ffprobe stream & loudness stats), and a B9 review JSON!

## 3. Milestone Execution Plan & `STATUS.json`

Always keep `/opt/stickman-llm-studio/project/STATUS.json` updated at the start and end of every milestone so the remote coordinator can audit progress cleanly:
- **M1 (Engine + EP01 20s Pilot Preview)**: Build reusable `engine/` + unit tests + EP01 script + render & verify `ep01-preview-20s.mp4` + contact sheet + stroke schedule check + drag check.
- **M2 (Full EP01: Transformer)**: Complete 2.5–3.5 min 16:9 `ep01-transformer.mp4` + `.srt` + `preview.gif` + `thumbnail.png` + `contact-sheet.png` + `publishing-kit.md` + full QA verification.
- **M3 (Full EP02: FlashAttention)**: Complete 2.5–3.5 min 16:9 `ep02-flash-attention.mp4` + full bundle + QA.
- **M4 (Full EP03: RoPE, GQA & MoE)**: Complete 2.5–3.5 min 16:9 `ep03-rope-gqa-moe.mp4` + full bundle + QA.
- **M5 (Full EP04: RLHF / PPO vs DPO)**: Complete 2.5–3.5 min 16:9 `ep04-ppo-vs-dpo.mp4` + full bundle + QA.
- **M6 (Full EP05: GRPO & Reasoning Models)**: Complete 2.5–3.5 min 16:9 `ep05-grpo-reasoning.mp4` + full bundle + QA + final repo polish.
