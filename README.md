# ZZZ H.D.D. Studio

Open-source **Zenless Zone Zero** toolkit (**MIT**) for Spanish agent infographics, ZZZ-styled YouTube thumbnails, deterministic 3-agent team synergy simulation, W-Engine comparison, and beta changelog tracking — built with **$0 API dependencies** and **zero private cookies**.

> Designed for creators, theorycrafters, and developers looking for a reproducible, open alternative to ad-hoc local HTML card scripts and manual image compositing.

---

## Why ZZZ H.D.D. Studio?

| Capability | Manual Creator Workflow | ZZZ H.D.D. Studio |
| :--- | :--- | :--- |
| **Game Data & Beta Diffs** | Scraping HTML + manual copy-paste | **`zzz-etl`**: Versioned Nanoka API (`static.nanoka.cc`) + automated diff JSON |
| **Spanish Localization** | Paid DeepL API | Official Spanish `TextMap` from `ZenlessData` (fallback dictionary included) |
| **Portrait Centering** | Manual X/Y coordinates per screenshot | **`alpha_crop`**: Automatic alpha-channel bounding box & scale normalization |
| **Text Highlighting** | Manual HTML `<span>` styling | Single-pass HTML-safe Spanish ZZZ token highlighter (Stats, DMG, Impact, Anomaly, etc.) |
| **Thumbnail Styling** | Photoshop / Photopea manual layers | **`zzz-card`**: Editorial / Dreamy / Glitch modes, 3-tone metallic titles, halftones, film grain |
| **Team & W-Engine Analysis** | Private local Vite scripts | **`apps/web`**: Pure TypeScript deterministic 3/3 Synergy Engine, W-Engine Comparator & Interactive Studio |
| **Distribution** | Private folders | MIT monorepo + GitHub Actions CI + GitHub Pages auto-deploy |

---

## Architecture

```text
zzz-hdd-studio/
├── packages/
│   ├── etl/                 # Python ETL CLI (`zzz-etl`): Nanoka + ZenlessData ES + EnkaNetwork + Beta Diff
│   └── renderer/            # Python Card & Thumbnail CLI (`zzz-card`): Alpha crop + Highlighter + Playwright PNG
├── apps/
│   └── web/                 # React + TypeScript + Vite SPA (`@zzz-hdd/web`)
├── scripts/
│   └── vps_test.sh          # End-to-end Linux CI/sandbox verification script
└── .github/workflows/
    └── ci-and-pages.yml     # Python + Web CI and GitHub Pages deploy
```

---

## Quick Start

### 1. Python Environment (`packages/etl` & `packages/renderer`)

Requirements: **Python 3.11+**, [`uv`](https://docs.astral.sh/uv/) (recommended), and optional Chromium/Playwright for browser-grade HTML/CSS PNG rendering.

```bash
uv sync
uv run pytest -v
```

#### Sync ZZZ Data (`zzz-etl`)

Fetch the latest manifest (`3.5.2+...`), build normalized `agents.json`, `wengines.json`, and `changelog.json` directly into `apps/web/public/data`:

```bash
uv run zzz-etl sync --version latest --out apps/web/public/data --cache-dir .cache/nanoka
```

Offline smoke sync (uses built-in sample dataset):

```bash
uv run zzz-etl sync --mock-sample --out .cache/sample_data
uv run zzz-etl inspect --file .cache/sample_data/agents.json
```

#### Render Passive Cards & Thumbnails (`zzz-card`)

**1920x1080 Passive Infographic (`--mode passive`)**

```bash
uv run zzz-card 1011 \
  --mode passive \
  --style editorial \
  --agent-name "ANBY DEMARA" \
  --element "Eléctrico" \
  --specialty "Aturdimiento" \
  --faction "Liebres Astutas" \
  --accent-color "#AECE32" \
  --image-path ./path/to/anby.png \
  --text "Al golpear con Ataque Especial EX, inflige 35% más de Aturdimiento durante 12 s." \
  --watermark "H.D.D. STUDIO" \
  --offset-x 0 \
  --offset-y 0 \
  --width 1920 \
  --height 1080 \
  --out ./out
```

Optional positioning/dimensions flags supported in both `passive` and `thumbnail` modes: `--offset-x` (default `0`), `--offset-y` (default `0`), `--width` (`1920` passive / `1280` thumbnail), `--height` (`1080` passive / `720` thumbnail).

**1280x720 YouTube Thumbnail (`--mode thumbnail`)**

Incorporates ZZZ creator compositing techniques: desaturated accent-tinted backdrop, dual halftone overlays, optional monochrome Mindscape art (`--mindscape-path`), tight tracking (`-0.05em`), 3-tone metallic title gradient, W-Engine/Drive Disc pills, subtle film grain, and `editorial` / `dreamy` / `glitch` modes:

```bash
uv run zzz-card 1011 \
  --mode thumbnail \
  --style glitch \
  --title "ANBY DEMARA" \
  --subtitle "GUÍA DEFINITIVA · BUILD F2P" \
  --wengine "Batería de Demara II" \
  --discs "4x Electro Shock" \
  --accent-color "#AECE32" \
  --image-path ./path/to/anby.png \
  --mindscape-path ./path/to/anby_m6.png \
  --font-path ./path/to/your_local_font.ttf \
  --out ./out
```

> **Note:** If Playwright Chromium is not installed, `zzz-card` automatically falls back to Pillow rendering. For full CSS filter/backdrop fidelity, install Chromium (`playwright install chromium` or system `chromium`).

---

### 2. Web Studio (`apps/web`)

Requirements: **Node.js 20+**.

```bash
cd apps/web
npm ci
npm test -- --run
npm run build
npm run dev
```

When `apps/web/public/data/*.json` is populated via `zzz-etl sync`, the web UI automatically loads live roster/W-Engine/changelog datasets; otherwise it boots cleanly with the built-in sample roster so GitHub Pages always renders out of the box.

#### Modules Included
1. **Agentes (`AgentGrid`)**: Filter by attribute, specialty, and search query across names, factions, and Spanish passive text, then add directly to the team or open in the studio.
2. **Simulador de Equipo 3/3 (`TeamSimulator`)**: Deterministic evaluation of **Additional Ability** triggers (`sameFaction`, `attributes`, `specialties`), active passive count (`activeCount / totalCount`), tactical role coverage (`dps`, `breakerOrAnomaly`, `supportOrDefense`), missing synergy hints, and ranked partner suggestions (`suggestPartners`).
3. **Comparador W-Engine (`WEngineTable`)**: Sorts W-Engines by `atkBase` descending, calculates `deltaPct` against the base A-Rank reference (`55.2` at Lv.1 or `624` automatically at Lv.60), filters by tactical role (`dps`, `breakerOrAnomaly`, `supportOrDefense`), and displays secondary stats, Spanish effects, and recommended roles.
4. **Beta Diff (`BetaChangelog`)**: Structured change tracking (`entityName`, `field`, `oldValue -> newValue`, `versionFrom -> versionTo`) with live alert banners that auto-dismiss informational notices after 5 seconds while keeping `breaking` changes pinned.
5. **Studio Preview (`StudioPreview`)**: Live interactive browser preview for passive cards and `16:9` thumbnails (`editorial`, `dreamy`, `glitch`), adjustable halftone/grain/kerning sliders, browser **Canvas PNG export**, and exact `zzz-card` CLI command generator.

---

## Asset, Font & Redistribution Policy

This repository contains **zero** copyrighted game sprites, portraits, icons, or proprietary game fonts (`RoGSanSrfStd` / `Inpin Hongmeng`):
- **Metadata & Localization:** Fetched dynamically at runtime by the user via `static.nanoka.cc`, `git.mero.moe/dimbreath/ZenlessData`, and `enka.network`.
- **Fonts:** Defaults cleanly to system sans-serif stacks and SVG-safe typography. Creators wishing to use a custom `.ttf`/`.otf` locally can pass `--font-path` to `zzz-card` without bundling proprietary files in Git.
- **Generated Data & Renders:** `apps/web/public/data/*.json` and `*.png` outputs are excluded by `.gitignore`.

---

## GitHub Pages Deployment

The included workflow [`.github/workflows/ci-and-pages.yml`](.github/workflows/ci-and-pages.yml) runs on every push to `main`:
1. `uv sync && uv run pytest -v`
2. `npm ci && npm test -- --run && npm run build`
3. Uploads `apps/web/dist` and deploys to **GitHub Pages** (`environment: github-pages`).

To enable deployment on a fork or new repository, go to **Settings → Pages → Build and deployment → Source** and select **GitHub Actions**.

---

## Full Verification Suite

Run both Python and Web suites together:

```bash
bash scripts/vps_test.sh
```

## License

Released under the [MIT License](LICENSE).
