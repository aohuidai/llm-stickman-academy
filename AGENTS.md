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
