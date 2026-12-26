<div align="center">

# NJ Studio

**Build vertical videos with frame-driven animation, timed sound and word-aligned captions.**

<a href="examples/alloy/"><img src="examples/alloy/alloy.gif" width="24%" alt="Alloy metallic ribbon loop"></a>
<a href="examples/hello-short/"><img src="examples/hello-short/cinema.gif" width="72%" alt="Cinema timeline, route and kinetic type"></a>

[Render Alloy](examples/alloy/) · [Render Cinema](examples/hello-short/) · [Open Cut desk](examples/hello-short/DESK.md) · [Direct a short](skills/nj-cinema-cuts/SKILL.md)

[![CI](https://github.com/nikhiljangid120/nj-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/nikhiljangid120/nj-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Skills](https://img.shields.io/badge/agent_skills-13-purple.svg)](skills/README.md)

[Quick Start](#quick-start) · [Architecture](#architecture) · [Agent Skills](#agent-skills) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

</div>

---

## Flyeng Career launch film

[![Flyeng launch film with motion graphics](examples/flyeng/launch.gif)](https://github.com/nikhiljangid120/nj-studio/raw/refs/heads/main/examples/flyeng/launch.mp4)

**[Watch the MP4 with sound](https://github.com/nikhiljangid120/nj-studio/raw/refs/heads/main/examples/flyeng/launch.mp4)** · [Remotion source](examples/hello-short/flyeng.tsx) · [Interactive tour](examples/flyeng/)

A 12-second vertical edit with perspective card moves, a Runforge walkthrough and animated sorting bars. The GIF is silent. The video includes stereo effects generated from code. Run `npm run flyeng` in `examples/hello-short` after `npm ci`.

## Why NJ Studio?

Use the same timing across animation, sound and captions.

- **Deterministic frame-driven motion** · Remotion primitives, camera null rigs, bezier/spring curves, and animated SVG trim paths.
- **Broadcast audio pipeline** · TTS normalization, voice cleanup chain, micro-foley spotting, sidechain ducking, and two-pass EBU R128 mastering (`-14 LUFS`, `-1.5 dBTP`).
- **Word-locked captions** · Aligns canonical ground-truth scripts to Whisper timestamps so spelling, numbers, and spacing stay crisp.
- **Real web captures & codec bridge** · High-DPI Playwright captures plus automatic `.mov`/`.mkv` → browser-safe `.webm`/`.mp4` caching.
- **13 first-party agent skills** · Ready-to-use `SKILL.md` guides so coding agents can drive every subsystem cleanly.

## Architecture

```mermaid
flowchart LR
  A["Script & Blueprint"] --> B["Audio Pipeline (TTS / Voice / Whisper)"]
  B --> C["Caption Aligner (words.json)"]
  A --> D["Director & Style Tokens"]
  E["Web Capture & Local CC0 Assets"] --> F["Remotion + Three.js + GSAP Engine"]
  C --> F
  D --> F
  F --> G["EBU R128 Mix & Duck"]
  G --> H["Render CLI & QA Checks"]
```

## Agent Skills

Drop any folder from [`skills/`](skills/README.md) into your coding agent's skills directory:

| Skill | Covers |
|---|---|
| [`nj-motion-primitives`](skills/nj-motion-primitives/SKILL.md) | Frame-driven Remotion primitives, `TrimPathSVG`, `aeCurves`, finishing passes |
| [`nj-camera-rigs`](skills/nj-camera-rigs/SKILL.md) | Continuous multi-beat camera rigs, ambient drift, isolated shakes, aspect reframing |
| [`nj-style-packs`](skills/nj-style-packs/SKILL.md) | Cohesive palettes, cleared Google Fonts, and `>= 4.5:1` contrast via tokens |
| [`nj-storyboarding`](skills/nj-storyboarding/SKILL.md) | 2.5–5.0s beat pacing, layout rotation, schema validation, and blueprints |
| [`nj-shorts-hook`](skills/nj-shorts-hook/SKILL.md) | Frame-0 hooks, safe-zone discipline, and clean loopable endings |
| [`nj-audio-mastering`](skills/nj-audio-mastering/SKILL.md) | TTS normalizer, voice cleanup, SFX spotting, ducking, `-14 LUFS` mastering |
| [`nj-caption-aligner`](skills/nj-caption-aligner/SKILL.md) | Canonical script ↔ Whisper alignment and `FloatingCaptions.tsx` hygiene |
| [`nj-web-capture`](skills/nj-web-capture/SKILL.md) | Playwright captures, codec bridge, CC0 starter & SVGL icon fetchers |
| [`nj-3d-props`](skills/nj-3d-props/SKILL.md) | Three.js documentary props, animated map timelines, `.glb` staging |
| [`nj-render-qa`](skills/nj-render-qa/SKILL.md) | `render_cli.py` and sync, loudness, black-frame, and caption QA checklist |
| [`nj-cinema-cuts`](skills/nj-cinema-cuts/SKILL.md) | Three-way visual comparisons, presenter layers and timed foley |
| [`nj-product-tour`](skills/nj-product-tour/SKILL.md) | Build a clickable offline walkthrough |
| [`nj-transition-direction`](skills/nj-transition-direction/SKILL.md) | Choose and time camera cuts |

## Quick Start

### Render your first short

Use Node 22, Python 3.10+, FFmpeg and ffprobe. The first render may download a browser.

```sh
git clone https://github.com/nikhiljangid120/nj-studio.git
cd nj-studio/examples/hello-short
npm ci
npm run cinema
```

Open **out/cinema.mp4** for a 12-second, 1080 × 1920 film at 60 fps with generated stereo effects. For the visual Showreel editor, run `npm run desk` and open **out/desk.html**. See [Remotion licensing](https://www.remotion.dev/license).

For a text-free GPU loop, follow the [Alloy guide](examples/alloy/). It uses OpenGL 3.3 and Python.


### Requirements

- **Node.js** 18+
- **Python** 3.10+
- **FFmpeg** available on `PATH`

See [`docs/setup.md`](docs/setup.md) for Windows, macOS, and Linux installation steps and a first check.

### Install the full engine separately

```bash
git clone https://github.com/nikhiljangid120/nj-studio.git
cd nj-studio
npm install
```

### Add Your Own Local Assets

NJ Studio ships **no** copyrighted editing packs, proprietary fonts, or licensed SFX. Drop your own CC0 or licensed media into `assets/` · see [`assets/README.md`](assets/README.md) for the expected layout and open-licensed starter scripts.

## Repository Layout

```text
nj-studio/
├── engine/
│   ├── 3d/           # Three.js documentary props
│   ├── assets/       # Web capture, codec bridge, CC0 & SVGL fetchers
│   ├── audio/        # Whisper, TTS normalizer, SFX spotting, EBU R128 mastering
│   ├── blueprints/   # Example storyboard timing blueprints
│   ├── camera/       # 3D null camera & continuous world rigs
│   ├── captions/     # Canonical script ↔ Whisper aligner
│   ├── director/     # Camera presets, layout guard, choreography, tokens
│   ├── dist/         # Generated CSS/JSON design tokens
│   ├── media/        # Clip preparation helpers
│   ├── modules/      # Illustrated & 3D modules
│   ├── motion/       # After Effects-style easing curves
│   ├── post/         # Cinema compositor & film grain pass
│   ├── preprocess/   # Subject matting & velocity prep
│   ├── primitives/   # Core Remotion motion graphics & caption components
│   ├── v15/          # Map timeline, transitions, ambience FX
│   ├── video/        # Subject matte helpers
│   └── render_cli.py # CLI entry point
├── examples/         # Flyeng, Alloy, Cinema, Pulse, Presenter and Cut desk
├── skills/           # 13 original NJ Studio agent skills
├── assets/           # Local CC0 / licensed media (gitignored)
├── .github/          # CI workflow, issue & PR templates
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE           # MIT
├── ROADMAP.md
├── SECURITY.md
└── package.json
```

## Contributing

Contributions are welcome! Check [`ROADMAP.md`](ROADMAP.md) for open `good first issue` ideas and [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a PR.

## License

Released under the [MIT License](LICENSE). Third-party dependencies retain their respective licenses.
