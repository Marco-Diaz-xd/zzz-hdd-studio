import { type CSSProperties, type ChangeEvent, type DragEvent, useEffect, useMemo, useRef, useState } from "react";
import { Contrast, Download, ImagePlus, Trash2 } from "lucide-react";
import type { AgentRecord } from "../types/zzz";

interface StudioPreviewProps {
  agents: AgentRecord[];
  selectedAgent: AgentRecord;
  onSelectAgent: (agent: AgentRecord) => void;
}

function drawSpacedText(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  letterSpacingPx: number
) {
  let cursorX = x;
  for (const ch of text) {
    ctx.fillText(ch, cursorX, y);
    cursorX += ctx.measureText(ch).width + letterSpacingPx;
  }
}

function loadImage(src: string, crossOrigin?: string): Promise<HTMLImageElement | null> {
  return new Promise((resolve) => {
    const img = new Image();
    if (crossOrigin) img.crossOrigin = crossOrigin;
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = src;
  });
}

export function StudioPreview({ agents, selectedAgent, onSelectAgent }: StudioPreviewProps) {
  const [mode, setMode] = useState<"passive" | "thumbnail">("thumbnail");
  const [style, setStyle] = useState<"editorial" | "dreamy" | "glitch">("editorial");
  const [mindscapeMode, setMindscapeMode] = useState<"m0" | "m3">("m3");
  const [title, setTitle] = useState(selectedAgent.name.toUpperCase());
  const [subtitle, setSubtitle] = useState("GUÍA DEFINITIVA · BUILD F2P");
  const [wengineInput, setWengineInput] = useState(selectedAgent.recommendedWEngine || "");
  const [discsInput, setDiscsInput] = useState(selectedAgent.recommendedDiscs || "");
  const [halftoneOpacity, setHalftoneOpacity] = useState(0.22);
  const [grainOpacity, setGrainOpacity] = useState(0.05);
  const [kerningEm, setKerningEm] = useState(-0.04);
  const [localPortraitUrl, setLocalPortraitUrl] = useState<string | null>(null);
  const [localMindscapeUrl, setLocalMindscapeUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [exportStatus, setExportStatus] = useState<string | null>(null);
  const portraitInputRef = useRef<HTMLInputElement>(null);
  const mindscapeInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    setTitle(selectedAgent.name.toUpperCase());
    setWengineInput(selectedAgent.recommendedWEngine || "");
    setDiscsInput(selectedAgent.recommendedDiscs || "");
  }, [selectedAgent.id, selectedAgent.name, selectedAgent.recommendedWEngine, selectedAgent.recommendedDiscs]);

  useEffect(() => {
    return () => {
      if (localPortraitUrl) URL.revokeObjectURL(localPortraitUrl);
    };
  }, [localPortraitUrl]);

  useEffect(() => {
    return () => {
      if (localMindscapeUrl) URL.revokeObjectURL(localMindscapeUrl);
    };
  }, [localMindscapeUrl]);

  const accent = selectedAgent.accentColor || "#FFE000";
  const activePortrait = localPortraitUrl || selectedAgent.iconUrl || null;

  const cliCommand = useMemo(() => {
    const portraitFlag = localPortraitUrl ? ' --image-path "./retrato.png"' : "";
    const msFlag = localMindscapeUrl ? ' --mindscape-path "./mindscape_m6.png"' : "";
    const wFlag = wengineInput.trim() ? ` --wengine "${wengineInput.trim()}"` : "";
    const dFlag = discsInput.trim() ? ` --discs "${discsInput.trim()}"` : "";
    if (mode === "passive") {
      return `zzz-card ${selectedAgent.id} --mode passive --style ${style} --agent-name "${selectedAgent.name}" --element "${selectedAgent.element}" --specialty "${selectedAgent.specialty}" --faction "${selectedAgent.faction}" --accent-color "${accent}"${portraitFlag}`;
    }
    return `zzz-card ${selectedAgent.id} --mode thumbnail --style ${style} --title "${title}" --subtitle "${subtitle}"${wFlag}${dFlag} --accent-color "${accent}"${portraitFlag}${msFlag}`;
  }, [mode, style, selectedAgent, accent, title, subtitle, wengineInput, discsInput, localPortraitUrl, localMindscapeUrl]);

  const handleLocalFile = (file: File | undefined, target: "portrait" | "mindscape") => {
    if (!file || !file.type.startsWith("image/")) return;
    const url = URL.createObjectURL(file);
    if (target === "portrait") {
      setLocalPortraitUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return url;
      });
    } else {
      setLocalMindscapeUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return url;
      });
    }
  };

  const handleDrop = (e: DragEvent<HTMLLabelElement>) => {
    e.preventDefault();
    setIsDragging(false);
    handleLocalFile(e.dataTransfer.files?.[0], "portrait");
  };

  const exportCanvasPng = async () => {
    setExportStatus("Renderizando PNG...");
    const w = mode === "passive" ? 1920 : 1280;
    const h = mode === "passive" ? 1080 : 720;
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext("2d");
    if (!ctx) {
      setExportStatus("Canvas no disponible en este navegador.");
      return;
    }

    // 1. Base Void Black + diagonal accent slice
    ctx.fillStyle = "#0A0A0A";
    ctx.fillRect(0, 0, w, h);

    if (style === "dreamy") {
      const glow = ctx.createRadialGradient(w * 0.72, h * 0.45, h * 0.08, w * 0.72, h * 0.45, h * 0.65);
      glow.addColorStop(0, `${accent}66`);
      glow.addColorStop(1, "rgba(10,10,10,0)");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, w, h);
    } else {
      ctx.fillStyle = accent;
      ctx.beginPath();
      ctx.moveTo(w * 0.56, 0);
      ctx.lineTo(w, 0);
      ctx.lineTo(w, h);
      ctx.lineTo(w * 0.42, h);
      ctx.closePath();
      ctx.globalAlpha = 0.22;
      ctx.fill();
      ctx.globalAlpha = 1;
    }

    // 2. Optional Mindscape M6 backdrop layer
    if (localMindscapeUrl) {
      const msImg = await loadImage(localMindscapeUrl);
      if (msImg) {
        ctx.save();
        ctx.globalAlpha = 0.24;
        ctx.filter = "grayscale(100%) contrast(1.2)";
        const scale = Math.max(w / msImg.width, h / msImg.height);
        const dw = msImg.width * scale;
        const dh = msImg.height * scale;
        ctx.drawImage(msImg, (w - dw) / 2, (h - dh) / 2, dw, dh);
        ctx.restore();
      }
    }

    // 3. Procedural Ben-Day halftone dots respecting halftoneOpacity
    if (halftoneOpacity > 0) {
      ctx.fillStyle = `rgba(240, 237, 228, ${Math.min(0.65, halftoneOpacity)})`;
      const step = Math.round(w / 105);
      const radius = Math.max(1.2, step * 0.16);
      for (let x = 0; x < w; x += step) {
        for (let y = 0; y < h; y += step) {
          ctx.beginPath();
          ctx.arc(x, y, radius, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    // 4. Giant background wordmark
    ctx.save();
    ctx.fillStyle = "rgba(240, 237, 228, 0.08)";
    ctx.font = `900 ${Math.round(h * 0.34)}px Impact, "Arial Narrow", sans-serif`;
    ctx.fillText(selectedAgent.name.split(" ")[0].toUpperCase(), 32, h - 28);
    ctx.restore();

    // 5. Hazard rail
    ctx.fillStyle = "#FFE000";
    ctx.fillRect(0, 0, w, 12);
    ctx.fillStyle = "#0A0A0A";
    for (let x = -20; x < w; x += 36) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x + 18, 0);
      ctx.lineTo(x + 6, 12);
      ctx.lineTo(x - 12, 12);
      ctx.closePath();
      ctx.fill();
    }

    // 6. Portrait layer (local or CORS-safe Enka icon)
    let portraitDrawn = false;
    if (activePortrait) {
      const img = await loadImage(activePortrait, localPortraitUrl ? undefined : "anonymous");
      if (img) {
        const targetH = h * 0.94;
        const ratio = img.width / Math.max(1, img.height);
        const drawW = targetH * ratio;
        const drawX = w - drawW - 24;
        const drawY = h - targetH;

        ctx.save();
        if (mindscapeMode === "m0") {
          ctx.filter = "grayscale(100%) contrast(1.22)";
        }
        if (style === "glitch") {
          ctx.save();
          ctx.globalAlpha = 0.45;
          ctx.filter = "sepia(100%) hue-rotate(160deg) saturate(400%)";
          ctx.drawImage(img, drawX - 14, drawY, drawW, targetH);
          ctx.filter = "sepia(100%) hue-rotate(320deg) saturate(400%)";
          ctx.drawImage(img, drawX + 14, drawY, drawW, targetH);
          ctx.restore();
        } else if (style === "dreamy") {
          ctx.shadowColor = accent;
          ctx.shadowBlur = 36;
        } else {
          ctx.shadowColor = "#0A0A0A";
          ctx.shadowOffsetX = -10;
          ctx.shadowOffsetY = 10;
          ctx.shadowBlur = 0;
        }
        ctx.drawImage(img, drawX, drawY, drawW, targetH);
        ctx.restore();
        portraitDrawn = true;
      }
    }

    if (!portraitDrawn) {
      // Clean geometric monogram fallback when CORS blocks external CDN icons
      const initials = selectedAgent.name
        .split(/\s+/)
        .slice(0, 2)
        .map((p) => p[0] ?? "")
        .join("")
        .toUpperCase();
      ctx.save();
      ctx.font = `900 ${Math.round(h * 0.42)}px Impact, sans-serif`;
      ctx.fillStyle = "#0A0A0A";
      ctx.fillText(initials, w * 0.67 + 10, h * 0.68 + 10);
      ctx.fillStyle = accent;
      ctx.fillText(initials, w * 0.67, h * 0.68);
      ctx.restore();
    }

    // 7. Glitch horizontal bars
    if (style === "glitch") {
      ctx.fillStyle = "rgba(0, 200, 255, 0.28)";
      ctx.fillRect(0, h * 0.22, w * 0.52, 5);
      ctx.fillStyle = "rgba(255, 46, 67, 0.28)";
      ctx.fillRect(w * 0.36, h * 0.72, w * 0.64, 6);
    }

    // 8. Kicker sticker tag
    const padX = Math.round(w * 0.045);
    ctx.fillStyle = accent;
    ctx.fillRect(padX, Math.round(h * 0.09), 300, 38);
    ctx.strokeStyle = "#0A0A0A";
    ctx.lineWidth = 4;
    ctx.strokeRect(padX, Math.round(h * 0.09), 300, 38);
    ctx.fillStyle = "#0A0A0A";
    ctx.font = `800 18px monospace`;
    ctx.fillText(
      mode === "passive" ? "H.D.D. · PASIVA NÚCLEO" : "ZZZ · GUÍA DE AGENTE",
      padX + 16,
      Math.round(h * 0.09) + 26
    );

    // 9. Display headline with exact kerningEm and hard offset shadow
    const headline = mode === "passive" ? selectedAgent.name.toUpperCase() : title;
    const fontSize = mode === "passive" ? 104 : 82;
    ctx.font = `italic 900 ${fontSize}px Impact, "Arial Narrow", sans-serif`;
    const spacingPx = fontSize * kerningEm;

    // Hard offset shadow (no blur)
    ctx.fillStyle = "#0A0A0A";
    drawSpacedText(ctx, headline, padX + 7, Math.round(h * 0.29) + 7, spacingPx);

    const textGrad = ctx.createLinearGradient(padX, 0, padX + w * 0.45, 0);
    textGrad.addColorStop(0, accent);
    textGrad.addColorStop(0.52, "#F0EDE4");
    textGrad.addColorStop(1, accent);
    ctx.fillStyle = textGrad;
    drawSpacedText(ctx, headline, padX, Math.round(h * 0.29), spacingPx);

    // 10. Subtitle / meta bar
    const subText =
      mode === "passive"
        ? `${selectedAgent.element} · ${selectedAgent.specialty} · ${selectedAgent.faction}`
        : subtitle;
    ctx.fillStyle = "#F0EDE4";
    ctx.font = `700 ${mode === "passive" ? 30 : 28}px sans-serif`;
    ctx.fillText(subText, padX, Math.round(h * 0.36));

    // 11. Mode-specific content panel
    if (mode === "passive") {
      const boxY = Math.round(h * 0.43);
      const boxW = Math.round(w * 0.51);
      const boxH = Math.round(h * 0.39);
      ctx.fillStyle = "#0A0A0A";
      ctx.fillRect(padX + 10, boxY + 10, boxW, boxH);
      ctx.fillStyle = "#F0EDE4";
      ctx.fillRect(padX, boxY, boxW, boxH);
      ctx.strokeStyle = "#0A0A0A";
      ctx.lineWidth = 5;
      ctx.strokeRect(padX, boxY, boxW, boxH);

      ctx.fillStyle = "#0A0A0A";
      ctx.font = "600 30px sans-serif";
      const words = (selectedAgent.passiveEs || "Pasiva no disponible.").split(" ");
      let line = "";
      let y = boxY + 62;
      for (const word of words) {
        const test = line ? `${line} ${word}` : word;
        if (ctx.measureText(test).width > boxW - 64) {
          ctx.fillText(line, padX + 32, y);
          line = word;
          y += 44;
          if (y > boxY + boxH - 28) break;
        } else {
          line = test;
        }
      }
      if (line && y <= boxY + boxH - 20) ctx.fillText(line, padX + 32, y);
    } else {
      const pills = [
        wengineInput.trim() ? `W-ENGINE: ${wengineInput.trim()}` : "",
        discsInput.trim() ? `DISCOS: ${discsInput.trim()}` : "",
      ].filter(Boolean);
      let py = h - 130;
      for (const label of pills) {
        ctx.font = "800 20px monospace";
        const tw = Math.min(w * 0.52, ctx.measureText(label).width + 38);
        ctx.fillStyle = accent;
        ctx.fillRect(padX + 5, py + 5, tw, 44);
        ctx.fillStyle = "#F0EDE4";
        ctx.fillRect(padX, py, tw, 44);
        ctx.strokeStyle = "#0A0A0A";
        ctx.lineWidth = 3;
        ctx.strokeRect(padX, py, tw, 44);
        ctx.fillStyle = "#0A0A0A";
        ctx.fillText(label, padX + 18, py + 29);
        py += 56;
      }
    }

    // 12. Real procedural film grain honoring grainOpacity
    if (grainOpacity > 0) {
      const imgData = ctx.getImageData(0, 0, w, h);
      const data = imgData.data;
      const amp = Math.round(grainOpacity * 255 * 1.4);
      let seed = 1337;
      for (let i = 0; i < data.length; i += 4) {
        seed = (seed * 1664525 + 1013904223) >>> 0;
        const delta = ((seed >>> 24) - 128) * (amp / 128);
        data[i] = Math.min(255, Math.max(0, data[i] + delta));
        data[i + 1] = Math.min(255, Math.max(0, data[i + 1] + delta));
        data[i + 2] = Math.min(255, Math.max(0, data[i + 2] + delta));
      }
      ctx.putImageData(imgData, 0, 0);
    }

    const link = document.createElement("a");
    link.download = `${selectedAgent.id}-${mode}-${style}.png`;
    link.href = canvas.toDataURL("image/png");
    link.click();
    setExportStatus(
      portraitDrawn ? "PNG descargado con retrato y efectos." : "PNG descargado (emblema tipográfico por CORS)."
    );
  };

  const canvasVars = { "--agent-accent": accent } as CSSProperties;

  return (
    <section className="grid-studio">
      <div className="panel-paper">
        <h2 className="section-heading">Estudio gráfico</h2>
        <p style={{ margin: "2px 0 14px", fontSize: "0.86rem", color: "var(--zzz-muted-light)" }}>
          Vista previa en vivo y exportación PNG 1:1 en navegador sin subir archivos a servidores externos.
        </p>

        <div style={{ display: "grid", gap: 11 }}>
          <label style={{ fontSize: "0.84rem", fontWeight: 700 }}>
            Agente
            <select
              className="select"
              style={{ marginTop: 4 }}
              value={selectedAgent.id}
              onChange={(e) => {
                const found = agents.find((a) => a.id === e.target.value);
                if (found) onSelectAgent(found);
              }}
            >
              {agents.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.name} ({a.element})
                </option>
              ))}
            </select>
          </label>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            <button
              type="button"
              className={`tab-btn ${mode === "thumbnail" ? "active" : ""}`}
              onClick={() => setMode("thumbnail")}
            >
              Miniatura 16:9
            </button>
            <button
              type="button"
              className={`tab-btn ${mode === "passive" ? "active" : ""}`}
              onClick={() => setMode("passive")}
            >
              Pasiva 1920x1080
            </button>
            <button
              type="button"
              className={`tab-btn ${mindscapeMode === "m0" ? "active" : ""}`}
              onClick={() => setMindscapeMode((p) => (p === "m0" ? "m3" : "m0"))}
            >
              <Contrast size={14} aria-hidden="true" />
              {mindscapeMode === "m0" ? "M0 B&N" : "M3 Color"}
            </button>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {(["editorial", "dreamy", "glitch"] as const).map((st) => (
              <button
                key={st}
                type="button"
                className={`btn ${style === st ? "btn-primary" : ""}`}
                onClick={() => setStyle(st)}
              >
                {st}
              </button>
            ))}
          </div>

          {mode === "thumbnail" && (
            <>
              <input
                className="input"
                aria-label="Titular principal"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Titular principal"
              />
              <input
                className="input"
                aria-label="Subtítulo"
                value={subtitle}
                onChange={(e) => setSubtitle(e.target.value)}
                placeholder="Subtítulo"
              />
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                <input
                  className="input"
                  aria-label="W-Engine destacado"
                  value={wengineInput}
                  onChange={(e) => setWengineInput(e.target.value)}
                  placeholder="W-Engine (opcional)"
                />
                <input
                  className="input"
                  aria-label="Drive Discs destacados"
                  value={discsInput}
                  onChange={(e) => setDiscsInput(e.target.value)}
                  placeholder="Drive Discs (opcional)"
                />
              </div>
            </>
          )}

          <label
            className={`dropzone ${isDragging ? "dragging" : ""}`}
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
          >
            <input
              ref={portraitInputRef}
              type="file"
              accept="image/png,image/webp,image/jpeg"
              style={{ display: "none" }}
              onChange={(e: ChangeEvent<HTMLInputElement>) =>
                handleLocalFile(e.target.files?.[0], "portrait")
              }
            />
            <span style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", gap: 6 }}>
              <ImagePlus size={15} aria-hidden="true" />
              {localPortraitUrl ? "Retrato local cargado (clic o arrastra para cambiar)" : "Arrastra o elige retrato PNG/WebP local"}
            </span>
          </label>

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <input
              ref={mindscapeInputRef}
              type="file"
              accept="image/png,image/webp,image/jpeg"
              style={{ display: "none" }}
              onChange={(e: ChangeEvent<HTMLInputElement>) =>
                handleLocalFile(e.target.files?.[0], "mindscape")
              }
            />
            <button
              type="button"
              className="btn"
              onClick={() => mindscapeInputRef.current?.click()}
            >
              <ImagePlus size={14} aria-hidden="true" />
              {localMindscapeUrl ? "Cambiar Mindscape M6" : "Capa Mindscape M6"}
            </button>
            {(localPortraitUrl || localMindscapeUrl) && (
              <button
                type="button"
                className="btn"
                onClick={() => {
                  setLocalPortraitUrl(null);
                  setLocalMindscapeUrl(null);
                }}
              >
                <Trash2 size={14} aria-hidden="true" /> Limpiar imágenes
              </button>
            )}
          </div>

          <label style={{ fontSize: "0.82rem", fontWeight: 700 }}>
            Semitonos Ben-Day ({Math.round(halftoneOpacity * 100)}%)
            <input
              type="range"
              min="0"
              max="0.5"
              step="0.02"
              value={halftoneOpacity}
              onChange={(e) => setHalftoneOpacity(Number(e.target.value))}
              style={{ width: "100%" }}
            />
          </label>

          <label style={{ fontSize: "0.82rem", fontWeight: 700 }}>
            Granulado fílmico ({Math.round(grainOpacity * 100)}%)
            <input
              type="range"
              min="0"
              max="0.14"
              step="0.01"
              value={grainOpacity}
              onChange={(e) => setGrainOpacity(Number(e.target.value))}
              style={{ width: "100%" }}
            />
          </label>

          <label style={{ fontSize: "0.82rem", fontWeight: 700 }}>
            Kerning ({kerningEm.toFixed(2)}em)
            <input
              type="range"
              min="-0.08"
              max="0.04"
              step="0.01"
              value={kerningEm}
              onChange={(e) => setKerningEm(Number(e.target.value))}
              style={{ width: "100%" }}
            />
          </label>

          <button type="button" className="btn btn-primary" onClick={() => void exportCanvasPng()}>
            <Download size={15} aria-hidden="true" /> Descargar PNG desde navegador
          </button>

          {exportStatus && (
            <span className="pill pill-info">{exportStatus}</span>
          )}
        </div>
      </div>

      <div className={`panel-dark ${mindscapeMode === "m0" ? "mindscape-m0" : ""}`} style={{ display: "grid", gap: 14 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
          <h3 className="section-heading" style={{ color: "var(--zzz-yellow)", margin: 0 }}>
            Vista previa en vivo
          </h3>
          <span className="sticker-tag sticker-paper">
            <span>{mode === "passive" ? "1920x1080" : "1280x720"} · {style}</span>
          </span>
        </div>

        <div
          className="studio-canvas"
          style={{
            ...canvasVars,
            background:
              style === "dreamy"
                ? `radial-gradient(circle at 72% 45%, ${accent}55 0%, #0a0a0a 70%)`
                : `linear-gradient(120deg, #0a0a0a 0%, #0a0a0a 56%, ${accent}33 56.2%, #151519 100%)`,
          }}
        >
          {localMindscapeUrl && (
            <img
              src={localMindscapeUrl}
              alt=""
              aria-hidden="true"
              style={{
                position: "absolute",
                inset: 0,
                width: "100%",
                height: "100%",
                objectFit: "cover",
                filter: "grayscale(100%) contrast(1.2)",
                opacity: 0.24,
                zIndex: 0,
              }}
            />
          )}

          <div
            style={{
              position: "absolute",
              top: 0,
              left: 0,
              right: 0,
              height: 8,
              background: `repeating-linear-gradient(-45deg, ${accent}, ${accent} 12px, #0a0a0a 12px, #0a0a0a 24px)`,
              zIndex: 6,
            }}
          />

          <div className="studio-halftone" style={{ opacity: halftoneOpacity }} />

          <div
            aria-hidden="true"
            style={{
              position: "absolute",
              left: 14,
              bottom: -16,
              fontFamily: "var(--zzz-font-display)",
              fontSize: "clamp(3rem, 8vw, 6.2rem)",
              lineHeight: 0.85,
              color: "rgba(240, 237, 228, 0.08)",
              pointerEvents: "none",
              userSelect: "none",
              zIndex: 2,
            }}
          >
            {selectedAgent.name.split(" ")[0].toUpperCase()}
          </div>

          {style === "glitch" && (
            <>
              <div style={{ position: "absolute", top: "24%", left: 0, width: "54%", height: 3, background: "rgba(0,200,255,0.5)", zIndex: 5 }} />
              <div style={{ position: "absolute", bottom: "22%", right: 0, width: "62%", height: 4, background: "rgba(255,46,67,0.5)", zIndex: 5 }} />
            </>
          )}

          {activePortrait && (
            <img
              className="studio-portrait"
              src={activePortrait}
              alt={selectedAgent.name}
              style={{
                filter:
                  mindscapeMode === "m0"
                    ? `grayscale(100%) contrast(1.22) drop-shadow(-4px 0 0 ${accent})`
                    : style === "glitch"
                    ? "drop-shadow(-6px 0 0 rgba(0,200,255,0.75)) drop-shadow(6px 0 0 rgba(255,46,67,0.75))"
                    : style === "dreamy"
                    ? `drop-shadow(0 0 22px ${accent})`
                    : "drop-shadow(-5px 5px 0 #0a0a0a)",
              }}
            />
          )}

          <div
            style={{
              position: "relative",
              zIndex: 4,
              padding: "24px 22px 18px",
              height: "100%",
              width: "64%",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div>
              <span
                className="sticker-tag"
                style={{ background: accent, color: "#0a0a0a", marginBottom: 8 }}
              >
                <span>{mode === "passive" ? "H.D.D. · Pasiva núcleo" : `${selectedAgent.element} · ${selectedAgent.specialty}`}</span>
              </span>

              <div
                style={{
                  fontFamily: "var(--zzz-font-display)",
                  fontStyle: "italic",
                  fontSize: "clamp(2.5rem, 5vw, 4rem)",
                  lineHeight: 0.9,
                  letterSpacing: `${kerningEm}em`,
                  background: `linear-gradient(90deg, ${accent}, #F0EDE4, ${accent})`,
                  WebkitBackgroundClip: "text",
                  WebkitTextFillColor: "transparent",
                  filter: "drop-shadow(4px 4px 0 #0a0a0a)",
                }}
              >
                {mode === "passive" ? selectedAgent.name.toUpperCase() : title}
              </div>

              <div
                style={{
                  display: "inline-block",
                  marginTop: 10,
                  padding: "4px 10px",
                  background: "#f0ede4",
                  color: "#0a0a0a",
                  border: "2.5px solid #0a0a0a",
                  boxShadow: `3px 3px 0 ${accent}`,
                  fontSize: "0.78rem",
                  fontWeight: 800,
                  letterSpacing: "0.05em",
                  textTransform: "uppercase",
                }}
              >
                {mode === "passive" ? `${selectedAgent.element} · ${selectedAgent.faction}` : subtitle}
              </div>

              {mode === "passive" && (
                <div
                  style={{
                    marginTop: 10,
                    padding: "9px 11px",
                    background: "#f0ede4",
                    color: "#0a0a0a",
                    border: "2px solid #0a0a0a",
                    boxShadow: "4px 4px 0 #0a0a0a",
                    fontSize: "0.72rem",
                    lineHeight: 1.38,
                    display: "-webkit-box",
                    WebkitLineClamp: 4,
                    WebkitBoxOrient: "vertical",
                    overflow: "hidden",
                  }}
                >
                  {selectedAgent.passiveEs || "Pasiva disponible al sincronizar datos."}
                </div>
              )}
            </div>

            {mode === "thumbnail" && (wengineInput.trim() || discsInput.trim()) && (
              <div className="chip-row">
                {wengineInput.trim() && (
                  <span className="pill" style={{ background: "#f0ede4", boxShadow: `3px 3px 0 ${accent}` }}>
                    W-Engine: {wengineInput.trim()}
                  </span>
                )}
                {discsInput.trim() && (
                  <span className="pill" style={{ background: "#f0ede4", boxShadow: "3px 3px 0 #0a0a0a" }}>
                    Discos: {discsInput.trim()}
                  </span>
                )}
              </div>
            )}
          </div>

          <div className="studio-grain" style={{ opacity: grainOpacity }} />
        </div>

        <div>
          <span style={{ fontSize: "0.76rem", fontFamily: "var(--zzz-font-mono)", color: "var(--zzz-muted-dark)" }}>
            Comando equivalente zzz-card CLI
          </span>
          <code className="cli-box" style={{ marginTop: 6 }}>
            {cliCommand}
          </code>
        </div>
      </div>
    </section>
  );
}
