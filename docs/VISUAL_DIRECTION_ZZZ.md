# Dirección Visual de Zenless Zone Zero — Arte Conceptual y de Personajes

Investigación específica para rediseñar **ZZZ H.D.D. Studio** (`apps/web` y `packages/renderer`) abandonando la estética genérica de terminal verde/scanlines en favor del lenguaje visual auténtico de **Zenless Zone Zero** (HoYoverse).

## 1. Arte Conceptual y Dirección de Arte (New Eridu)

### Principios de las entrevistas oficiales
- **Diseño gráfico y de packaging urbano:** El productor Li Zhenyu señaló que la dirección visual nace de su formación en packaging y diseño gráfico; al no apoyarse en paisajes naturales, New Eridu construye atmósfera mediante señalización, tipografía callejera, rótulos comerciales y graffiti (Sixth Street).
- **Retro-futurismo analógico Y2K / Cassette-punk:** Dentro de la ficción, la corrupción por Éter limita la tecnología digital moderna, justificando el uso de cintas VHS (videoclub Random Play), monitores CRT, cabinas arcade, walkmans y etiquetas impresas en papel.
- **Equilibrio de composición:** En pantallas densas de desarrollo de personaje, cuando el panel de datos ocupa el lado derecho, el retrato del lado izquierdo mantiene aire y encuadre relajado para equilibrar la lectura.
- **Pulido material sin blur:** La regla estética descrita por análisis especializados es **"una revista hip-hop / zine callejero pegado a un CRT"**: superficies planas de metal pintado o cartón impreso, **cero glassmorphism, cero blur difuminado, cero sombras blandas**.

### Referencias verificadas
- HoYoverse — *Ridu Creator Notes Vol. 1*: https://zenless.hoyoverse.com/en-us/news/123577
- Game*Spark — entrevista de diseño y animación: https://www.gamespark.jp/article/2024/12/11/147674.html
- Famitsu — diseño de facciones y Hoshimi Miyabi: https://www.famitsu.com/article/202501/279600
- Design by Curio — guía de estilo ZZZ / New Eridu: https://designbycurio.com/learn/zenless-zone-zero-new-eridu-2024
- Xunjian Lab — archivo estético, facciones y paleta: https://xunjianlab.com/en/games/mihoyo/zzz

## 2. Arte de Personajes, Drip Marketing y Mindscape Cinema

### Características clave
- **Cel-shading de alto contraste y efecto sticker:** bloques de sombra nítidos, contorno exterior grueso en tinta oscura (`#0A0A0A`) y trazo interior fino, más tramas de **semitonos (halftone / Ben-Day)** en zonas de sombra.
- **Silueta e identidad de facción:** cada facción comparte código cromático y silueta (Sección 6: índigo + motivo de mano; Liebres Astutas: streetwear ámbar/crema/denim; Victoria Housekeeping: azul marino + guantes blancos; Hijos de Calydon: naranja óxido/industrial; N.E.P.S.: azul grisáceo táctico; Escuadrón Obol: negro + neón eléctrico).
- **Color de acento único por agente:** cada agente gobierna bordes, etiquetas y resaltados con su color oficial (`Colors.Accent` / `Colors.Mindscape` desde EnkaNetwork `avatars.json`), contrastado sobre **Void Black (`#0A0A0A`)**, **Asphalt (`#141418`)** y **Urban White (`#F0EDE4`)**.
- **Codificación de atributos:** Físico (amarillo), Fuego (naranja), Hielo (cian), Eléctrico (azul eléctrico), Éter (rojo-púrpura), Viento (periwinkle/menta).
- **Tipografía de póster/Agent Record:** titulares condensados en mayúsculas e inclinados/oblicuos (`Anton`, `Chakra Petch` o `Impact`), tracking apretado (`-0.03em` a `-0.05em`), relleno sólido o degradado lima→ámbar/acento→blanco, trazo oscuro grueso y **sombra offset dura sin blur** (`4px 4px 0 #0A0A0A`). Nombre gigante decorativo de fondo detrás del retrato.
- **Composición diagonal / asimétrica y viñetas:** cortes tipo recorte de revista, cinta de peligro (*hazard tape* diagonal en uso quirúrgico, no omnipresente), paneles de cómic y contraste de bloques oscuros (`#0A0A0A`) con tarjetas claras tipo ticket/impreso (`#F0EDE4`) con tinta `#0A0A0A`.
- **Mindscape Cinema (M0–M2 vs M3+):** estética de canal de TV / fotograma VHS con **modo bicromo B&N + único color focal (M0–M2)** alternable a **color completo (M3+)**.

### Referencias verificadas (personajes y Mindscape)
- Applied Analog — cel-shading, tinta y halftone en ZZZ: https://appliedanalog.com/why-zenless-zone-zero-official-art-hits-different-than-every-other-gacha-1m27
- ONE Esports — Mindscape Cinema B&N → color: https://www.oneesports.gg/zenless-zone-zero/mindscape-cinema
- HoYoLAB — galería Mindscape Cinema: https://www.hoyolab.com/article/30745283
- GameVika — Mindscape Cinema M0–M6: https://gamevika.com/en/zzz/wiki/mindscapes
- Agent Record oficial ZZZ: https://zenless.hoyoverse.com/en-us/character?id=164866
- TVTropes / Eurogamer — atributos y códigos de color: https://eurogamer.net/zenless-zone-zero-agent-specialties-attributes

## 3. Tokens de Diseño Traducidos a CSS / SVG / HTML

```css
:root {
  --zzz-void: #0A0A0A;          /* Fondo principal plano */
  --zzz-asphalt: #151519;       /* Paneles oscuros secundarios */
  --zzz-ink: #0A0A0A;           /* Contornos y sombras offset duras */
  --zzz-paper: #F0EDE4;         /* Urban White: tickets, fichas claras, lectura */
  --zzz-paper-dim: #DED9CC;     /* Superficie impresa secundaria */
  --zzz-yellow: #FFE000;        /* Brand Yellow: CTAs, cinta de riesgo */
  --zzz-orange: #FF6B00;        /* Impact Orange: acentos de degradado y aviso */
  --zzz-red: #FF2E43;           /* Signal Red: breaking / combate / peligro */
  --zzz-cyan: #00C8FF;          /* Electric Cyan: datos / Éter-Hielo */
  --zzz-green: #22C55E;         /* Estado activo / sinergia 3/3 */
  --zzz-shadow-hard: 5px 5px 0 #0A0A0A;
  --zzz-shadow-sm: 3px 3px 0 #0A0A0A;
  --zzz-font-display: "Anton", "Impact", "Arial Narrow", sans-serif;
  --zzz-font-ui: "Chakra Petch", system-ui, -apple-system, sans-serif;
  --zzz-font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}
```

### Reglas estrictas de ejecución visual (anti-slop)
1. **Cero blur, cero glassmorphism, cero scanlines fijas sobre toda la pantalla.**
2. **Alternancia real de superficies:** base Void Black `#0A0A0A` + bloques de lectura/tarjetas en **Urban White `#F0EDE4`** con tinta `#0A0A0A` para lograr contraste brutal de revista/póster impreso (WCAG AA >= 4.5:1).
3. **Sombras exclusivamente offset duras** (`3px–6px` sin desenfoque) en lugar de `box-shadow: 0 14px 36px rgba(...)`.
4. **Cinta de riesgo quirúrgica:** solo en el encabezado o separadores tácticos puntuales, nunca repetida en cada tarjeta.
5. **Retratos reales con efecto sticker + Mindscape toggle:** mostrar `iconUrl` de EnkaNetwork (`object-contain` + drop-shadow duro) con fallback tipográfico geométrico si es 404/offline, y toggle **M0 B&N / M3 Color** en vistas de personaje y Studio.
6. **Sin emojis como iconos:** solo iconos SVG de `lucide-react`.
7. **Sin guiones largos (`—`) en copy de UI**, sin etiquetas `ALL-CAPS` repetitivas sobre cada sección, y `prefers-reduced-motion: reduce` respetado.
8. **Jerarquía de radios diferenciada:** controles rectos/compactos (`2px`), etiquetas tipo sticker inclinadas o chaflanadas selectivamente, paneles principales sólidos (`0px`–`4px`) con borde de tinta de `2.5px`.
