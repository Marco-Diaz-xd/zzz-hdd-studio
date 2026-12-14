# ZZZ H.D.D. Studio

Open-source Zenless Zone Zero toolkit (MIT) for Spanish agent infographics, ZZZ-style YouTube thumbnails, deterministic 3-agent team synergy simulation, W-Engine comparison, and beta changelog tracking — with zero paid APIs or private cookies.

## Features

- **ETL (`zzz-etl`)**: Ingests versioned data from Nanoka (`static.nanoka.cc`), official Spanish `TextMap` localization from `ZenlessData` (no DeepL), and official agent accent colors/icons from `EnkaNetwork`.
- **Card & Thumbnail Studio (`zzz-card`)**: Auto-centers agent portraits via alpha-channel bounding box, applies semantic Spanish keyword highlighting, desaturated accent-tinted backgrounds, halftones, film grain, 3-tone metallic titles, and deterministic Playwright PNG export.
- **H.D.D. Studio Web (`apps/web`)**: Static Vite + TypeScript app deployable to GitHub Pages with Agent Grid, 3/3 Team Synergy Simulator, W-Engine Comparator, Interactive Studio Preview, and Beta Diff Tracker.

## Quick Start

```bash
uv sync
uv run pytest -v
uv run zzz-etl sync --version latest --out apps/web/public/data
```
