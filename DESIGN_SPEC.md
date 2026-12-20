# ZZZ H.D.D. Studio — Especificación Técnica y Visual Unificada

Proyecto open-source (licencia MIT) para Zenless Zone Zero que unifica y supera las herramientas privadas vistas en Indexcast #1 y #2:

## 1. Arquitectura y Reglas Inmutables
- **Cero secretos, cero cookies privadas (sin HoYoLAB), cero APIs de pago (sin DeepL, sin Upscayl propietario).**
- **Cero redistribución de assets con copyright:** El repositorio no incluye fuentes propietarias (`SDK_ES_Web.ttf`) ni sprites/retratos descargados; se resuelven en tiempo de ejecución desde fuentes públicas o rutas locales opcionales.
- **Autoría Git:** `Marco-Diaz-xd <marco@diaz.xd>`. Cero marcas de IA en código, comentarios o commits.
- **Presupuesto RAM X260:** Todo render Playwright corre en una única instancia Chromium secuencial (`--disable-dev-shm-usage`).

## 2. Módulo ETL (`packages/etl`, paquete `zzz_hdd_etl`)
1. `url_parser.py`: `parse_agent_target(raw: str) -> AgentTarget` acepta ID numérico (`"1671"`), nombre (`"Anby"`) o URL de GachaBase (`https://zzz.gachabase.net/agents/1671/1671/beta?lang=en`).
2. `nanoka_client.py`: `NanokaClient` consume `https://static.nanoka.cc/manifest.json`, `/zzz/{version}/character.json`, `/zzz/{version}/weapon.json` y `/zzz/{version}/en/character/{id}.json` con caché en disco bajo `.cache/nanoka/`.
3. `textmap_es.py`: `SpanishTextMap` carga `TextMap_ESTemplateTb.json` y `TextMap_ESOverwriteTemplateTb.json` (el Overwrite tiene prioridad) desde `https://git.mero.moe/dimbreath/ZenlessData/raw/branch/master/TextMap/`, limpia etiquetas Unity (`<color=#...>`, `</color>`) con `sanitize_game_markup`, y aplica glosario determinista ZZZ cuando una entrada beta aún no existe en `TextMap`.
4. `enka_assets.py`: `EnkaAssetResolver` consume `EnkaNetwork/API-docs/store/zzz/avatars.json`, extrae colores oficiales (`Accent`, `AccentExtra`, `Mindscape`), mapea URLs `https://enka.network/ui/zzz/<icon>.png` manejando limpiamente 404 en personajes beta, y acepta `--portrait /ruta/local.png`.
5. `builder.py` y `beta_diff.py`: Normalizan agentes (`AgentRecord`), W-Engines (`WEngineRecord`) y calculan diffs entre versiones de Nanoka (`BetaDiffRecord`) exportando a `apps/web/public/data/{agents,wengines,changelog}.json`.
6. `cli.py`: Comando `zzz-etl sync --version latest --out apps/web/public/data`.

## 3. Módulo Renderer (`packages/renderer`, paquete `zzz_hdd_renderer`) — Indexcast #1 + #2
Incorpora todas las técnicas de composición editorial estilo Zenless Zone Zero descritas en Indexcast #1 (sin depender de Photoshop/Affinity/Upscayl):
1. `alpha_crop.py`: `compute_visual_anchor(image: Image.Image) -> VisualAnchor` calcula el bounding box no transparente (`alpha > 10`) y el centro visual ponderado de la parte superior (torso/rostro) para autocentrar retratos irregulares sin editar HTML a mano.
2. `highlighter.py`: `highlight_passive_es(text: str) -> str` escapa HTML inseguro y resalta semánticamente porcentajes (`35%`), duraciones (`12 s`), atributos (`Daño Eléctrico`, `Etéreo`, `Fuego`, `Hielo`, `Físico`, `Viento`), y mecánicas (`Aturdimiento`, `Anomalía`, `Energía`, `Tasa CRIT`, `Daño CRIT`).
3. `postprocess.py`: Generación procedural en Pillow/NumPy/SVG (100% open-source, cero descargas pirata):
   - Fondo desaturado y oscurecido (`HSL` -> B&N oscuro) + tinte en modo fusión con color de acento del personaje.
   - Semitonos (`halftone`) sutiles en fondo + semitono global (~3-4% opacidad) para estética New Eridu.
   - Granulado / ruido fílmico sutil (intensidad configurable 0-10, default ~4%).
   - Viñeta radial dual (separación de fondo + contraste general).
   - Overlays SVG procedurales: chispas/notas del color del agente y patrón glitch/CRT sutil.
4. `template.py` + plantillas HTML (`passive_card.html`, `thumbnail_card.html`):
   - **Modo `passive` (1920x1080):** Evolución de *Gacha Base Graphs*: retrato autocentrado, sombra paralela + outer glow del color de acento + inner glow opcional ("dreamy"), sombra fantasma de fondo, insignia de clase/atributo/facción, texto en español con resaltado semántico y regla estricta de legibilidad (tildes ES intactas).
   - **Modo `thumbnail` (1280x720 o 1920x1080):** Automatiza el flujo completo de Indexcast #1: titular protagonista con **kerning apretado (-0.05em)** y **degradado metálico de 3 tonos** (`accent -> #ffffff -> accent`), subtítulo secundario en peso light ("GUÍA DEFINITIVA"), tipografía gigante decorativa en el fondo, capa M6/Mindscape en B&N al 20% opacidad, slots opcionales de W-Engine y Discos de Impulso con sombra paralela, y soporte `--font-path` para usar fuentes locales (como `SDK_ES_Web.ttf` si el usuario tiene el juego) sobre un stack open-source legal (`Space Grotesk`, `Anton`, `Cinzel`, `JetBrains Mono`, `DejaVu Sans`).
5. `png_export.py` + `cli.py`: Exporta PNG determinista vía Playwright (`chromium.launch(headless=True, args=["--disable-dev-shm-usage"])`) con verificación de dimensiones y CLI `zzz-card <id|nombre|url-gachabase> --mode [passive|thumbnail] --style [editorial|dreamy|glitch]`.

## 4. Web App H.D.D. Studio (`apps/web`) — Vite + TypeScript + Tailwind + Vitest
1. **Motor de Compatibilidad 3/3 (`src/engine/synergy.ts`):**
   - Evalúa las reglas reales de Habilidad Adicional de cada agente (misma Facción, Atributo requerido, Especialidad requerida) contra sus 2 compañeros de escuadrón.
   - Calcula Cobertura Táctica (`dps`, `breakerOrAnomaly`, `supportOrDefense`), señala exactamente qué agente rompe la sinergia y sugiere reemplazos del roster que completan el 3/3.
2. **Comparador de W-Engines (`src/engine/wengine_compare.ts`):**
   - Compara ATK base, stat secundario, efecto y calcula delta porcentual frente al W-Engine Rango A base, resaltando recomendaciones por rol.
3. **Estudio Visual Interactivo (`src/components/StudioPreview.tsx`):**
   - Vista previa en vivo estilo Indexcast #1 & #2 (alternando modo Infografía de Pasiva y modo Miniatura ZZZ) con controles de tinte, semitonos, ruido, resplandor, kerning, texto 3-tonos, W-Engine/Discos y exportación directa a PNG desde navegador (`html-to-image` / `<canvas>` nativo sin backend).
4. **4 Vistas Principales en `App.tsx`:** Base de Agentes, Compatibilidad & Simulador 3/3, Estudio Gráfico (Cards + Miniaturas), Comparador de W-Engines y Tracker Beta (diffs + notificaciones auto-desvanecibles o fijas para alertas críticas).

## 5. Dirección Visual v1.0 (New Eridu Zine / Arte Conceptual & Personajes)
Ver [docs/VISUAL_DIRECTION_ZZZ.md](docs/VISUAL_DIRECTION_ZZZ.md) para fuentes verificadas y tokens completos.
- **Estilo:** revista hip-hop / zine callejero pegado a un CRT (Random Play / Sixth Street). Prohibido el look genérico de terminal hacker verde con scanlines en pantalla completa, glassmorphism o sombras difuminadas.
- **Paleta y contraste:** Void Black `#0A0A0A` + Asphalt `#151519` alternando con fichas claras **Urban White `#F0EDE4`** (tinta `#0A0A0A`), Brand Yellow `#FFE000`, Impact Orange `#FF6B00`, Signal Red `#FF2E43` y un **acento dinámico único por agente**.
- **Tipografía:** `Anton` (display condensada oblicua para titulares póster/Agent Record), `Chakra Petch` (UI legible y técnica) y `JetBrains Mono` (solo números tabulares/IDs/CLI).
- **Detalles obligatorios:** contornos de tinta `2.5px`, sombras offset duras (`4px 4px 0 #0A0A0A`), semitonos Ben-Day puntuales en fondos/sombras, retratos reales `iconUrl` con efecto sticker + fallback geométrico limpio, interruptor **Mindscape M0 (B&N + color focal) / M3 (color completo)**, y `StudioPreview` con carga local de retrato PNG/WebP y exportación Canvas 1:1 respetando `halftoneOpacity`, `grainOpacity`, `kerningEm` y `style` (`editorial`, `dreamy`, `glitch`).

## 6. Datos Reales, Beta Diff y CI v1.0
- **`beta_diff` campo por campo:** normalizar dataclasses (`asdict`) y dicts antes de comparar, emitiendo cambios reales por campo (`name`, `element`, `faction`, `rarity`, `specialty`, `passive`, `stats`, `additional_ability_rules`, etc.), más altas/bajas, y cero falsos positivos entre `dict` y `AgentRecord`.
- **Soporte de esquemas reales de Nanoka (`static.nanoka.cc`) + EnkaNetwork (`avatars.json` / `weapons.json` / `locs.json["es"]`) + `ZenlessData` TextMap ES:** soportar tanto el formato mock/legacy de tests como el formato real (`rank`, `type`, `element`, `camp`, `en`, `atk`, `sub`, `desc`, y detalle `/en/character/{id}.json`), con caché en disco y fallback silencioso si falla red.
- **Tests herméticos:** `test_cli.py` no debe contaminar `apps/web/public/data/*.json` al correr `pytest`.
- **CI + Pages con sync real:** `.github/workflows/ci-and-pages.yml` sincroniza datos reales (con fallback no bloqueante si falla el API externo) y soporta `workflow_dispatch` + `schedule` semanal.
