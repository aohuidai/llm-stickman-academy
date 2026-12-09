# AGENTS.md — LLM Stickman Academy (Server Codex Workspace)

You are developing **LLM Stickman Academy**, an open-source stickman whiteboard explainer video studio for foundational LLM architectures & algorithms, built on top of the installed `directing-stickman-videos` skill (`B9 · 白板图解风`).

## Hard Operating Boundaries
1. **Workspace boundary**: Only create/modify files inside `/opt/stickman-llm-studio/project/`. Never modify `/opt/compose`, `/srv`, `/etc`, Docker containers, or system services. Never run `sudo`.
2. **No secrets ever**: Never read, print, log, or commit any credentials, tokens, `.env` files, or `/home/ubuntu/.codex/auth.json`.
3. **Resource discipline (2 vCPU / 11 GiB RAM / 0 Swap host)**:
   - ALWAYS pass `-threads 1` to `ffmpeg` and encode at `1280x720`, `24 fps`, `libx264 -preset medium -crf 22 -pix_fmt yuv420p -movflags +faststart`.
   - ALWAYS stream raw frames to `ffmpeg` via stdin pipe — never buffer all frames in RAM or dump thousands of uncompressed PNGs to disk.
   - NEVER run parallel video renders. Render one video at a time sequentially.
   - Keep peak RAM usage under 600 MB per script.
4. **Toolchain paths**:
   - Python venv: `/opt/stickman-llm-studio/.venv/bin/python` and `/opt/stickman-llm-studio/.venv/bin/edge-tts`
   - Node 22 LTS: `/opt/stickman-llm-studio/tools/node22/bin/node`
   - Installed skill: `/home/ubuntu/.codex/skills/directing-stickman-videos`
   - B9 stroke checker: `/home/ubuntu/.codex/skills/directing-stickman-videos/scripts/b9_check_stroke_schedule.py`
   - B audio library CLI: `/home/ubuntu/.codex/skills/directing-stickman-videos/scripts/audio-library.mjs`
   - B delivery completeness CLI: `/home/ubuntu/.codex/skills/directing-stickman-videos/scripts/b-delivery-completeness.mjs`
   - Chinese handwritten fonts: `/opt/stickman-llm-studio/fonts/LXGWWenKai-Regular.ttf` and `/opt/stickman-llm-studio/fonts/LXGWWenKai-Medium.ttf`
   - System CJK fallback: `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`
5. **Quality gates (read `SPEC.md` and `CURRICULUM.md` carefully)**:
   - Every episode MUST pass `b9_check_stroke_schedule.py` (`peak_simultaneous_writing <= 1`).
   - Every episode MUST include real expressive hand-drawn stickman characters + clear diagrams + at least one meaningful continuous **Select → Drag → Align/Land → Release** editor animation with recorded pixel-bound evidence.
   - Every episode MUST use actual measured `edge-tts` voice timestamps (`zh-CN-YunxiNeural`, native 1× rate), static single-line `#565656` LXGW WenKai captions in the bottom safe band (`y >= 648`), restrained B-mode licensed SFX + ducked CC-BY BGM exported via `audio-library.mjs`, plus `contact-sheet.png`, `preview.gif`, `thumbnail.png`, `publishing-kit.md`, `music-credits.md`, and `qa-report.json`.
   - Always update `STATUS.json` honestly at phase start and completion. Never fabricate review passes.

## Director QA Guardrails (Lessons from EP01 Audit — Mandatory for M3–M7)
1. **No crowded stacking on stickmen**: Never stack > 2–3 props/icons on top of one stickman head or torso (avoid tangling like stacked glasses). Fan multi-item groups (HBM/SRAM tiles, GQA head groups, MoE experts, PPO 4 models, GRPO G rollouts) across spacious grid/arc slots with **>= 24 px margin** between stickman bounds, prop cards, labels, and arrows.
2. **Clean character-to-diagram clearance**: Keep stickman feet >= 20 px above any box border below them, and place held props beside the hand rather than overlapping the torso or face.
3. **Git hygiene for audio assets**: `episodes/**/audio/audio/*.{mp3,ogg,wav}` are gitignored so raw multi-MB audio files never bloat Git history. Always keep `audio-selection.json`, `CREDITS.md`, `licenses/`, and `music-credits.md` tracked for full reproducibility and license compliance.
4. **Dry reusable handoff & tests**: Extract shared episode handoff/delivery verification logic cleanly into `engine/` without breaking existing EP01 tests, and run `python -m unittest` after every engine change.
5. **Visual self-audit**: After rendering each episode, inspect bounding-box spacing and `contact-sheet.png` / `thumbnail.png` to verify zero overlapping labels, zero clipped Hanzi strokes, and clear visual hierarchy before marking the milestone `done`.
