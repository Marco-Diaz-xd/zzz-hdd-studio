import { useEffect, useMemo, useState } from "react";
import type { AgentRecord } from "../types/zzz";

interface StudioPreviewProps {
  agents: AgentRecord[];
  selectedAgent: AgentRecord;
  onSelectAgent: (agent: AgentRecord) => void;
}

export function StudioPreview({ agents, selectedAgent, onSelectAgent }: StudioPreviewProps) {
  const [mode, setMode] = useState<"passive" | "thumbnail">("thumbnail");
  const [style, setStyle] = useState<"editorial" | "dreamy" | "glitch">("editorial");
  const [title, setTitle] = useState(selectedAgent.name.toUpperCase());
  const [subtitle, setSubtitle] = useState("GUÍA DEFINITIVA · BUILD F2P");
  const [halftoneOpacity, setHalftoneOpacity] = useState(0.18);
  const [grainOpacity, setGrainOpacity] = useState(0.05);
  const [kerningEm, setKerningEm] = useState(-0.05);

  useEffect(() => {
    setTitle(selectedAgent.name.toUpperCase());
  }, [selectedAgent.id, selectedAgent.name]);

  const accent = selectedAgent.accentColor || "#D8FA00";

  const cliCommand = useMemo(() => {
    if (mode === "passive") {
      return `zzz-card ${selectedAgent.id} --mode passive --style ${style} --agent-name "${selectedAgent.name}" --element "${selectedAgent.element}" --specialty "${selectedAgent.specialty}" --faction "${selectedAgent.faction}" --accent-color "${accent}"`;
    }
    return `zzz-card ${selectedAgent.id} --mode thumbnail --style ${style} --title "${title}" --subtitle "${subtitle}" --wengine "${selectedAgent.recommendedWEngine || ""}" --discs "${selectedAgent.recommendedDiscs || ""}" --accent-color "${accent}"`;
  }, [mode, style, selectedAgent, accent, title, subtitle]);

  const exportCanvasPng = () => {
    const w = mode === "passive" ? 1920 : 1280;
    const h = mode === "passive" ? 1080 : 720;
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const grad = ctx.createLinearGradient(0, 0, w, h);
    grad.addColorStop(0, "#060608");
    grad.addColorStop(0.55, "#111116");
    grad.addColorStop(1, "#050507");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    // Top ZZZ hazard stripe
    ctx.fillStyle = accent;
    ctx.fillRect(0, 0, w * 0.46, 8);

    ctx.fillStyle = `${accent}26`;
    ctx.beginPath();
    ctx.arc(w * 0.72, h * 0.45, h * 0.48, 0, Math.PI * 2);
    ctx.fill();

    // Halftone procedural dots
    ctx.fillStyle = `rgba(255,255,255,${Math.min(0.25, halftoneOpacity)})`;
    for (let x = 0; x < w; x += 18) {
      for (let y = 0; y < h; y += 18) {
        ctx.fillRect(x, y, 2, 2);
      }
    }

    // ZZZ H.D.D. kicker tag
    ctx.fillStyle = accent;
    ctx.fillRect(64, 58, 250, 30);
    ctx.fillStyle = "#070709";
    ctx.font = "900 15px monospace";
    ctx.fillText(mode === "passive" ? "H.D.D. // PASIVA NÚCLEO" : "ZZZ // GUÍA DE AGENTE", 78, 78);

    // 3-tone headline gradient
    const textGrad = ctx.createLinearGradient(60, 0, w * 0.6, 0);
    textGrad.addColorStop(0, accent);
    textGrad.addColorStop(0.5, "#ffffff");
    textGrad.addColorStop(1, accent);
    ctx.fillStyle = textGrad;
    ctx.font = `900 ${mode === "passive" ? 84 : 76}px sans-serif`;
    ctx.fillText(mode === "passive" ? selectedAgent.name.toUpperCase() : title, 64, 166);

    ctx.fillStyle = "#e4e4e7";
    ctx.font = "700 26px sans-serif";
    ctx.fillText(
      mode === "passive" ? `${selectedAgent.element} · ${selectedAgent.specialty} · ${selectedAgent.faction}` : subtitle,
      64,
      214
    );

    if (mode === "passive" && selectedAgent.passiveEs) {
      ctx.fillStyle = "#f1f5f9";
      ctx.font = "500 28px sans-serif";
      const words = selectedAgent.passiveEs.split(" ");
      let line = "";
      let y = 300;
      for (const word of words) {
        const test = line ? `${line} ${word}` : word;
        if (ctx.measureText(test).width > w * 0.52) {
          ctx.fillText(line, 64, y);
          line = word;
          y += 42;
        } else {
          line = test;
        }
      }
      if (line) ctx.fillText(line, 64, y);
    }

    const link = document.createElement("a");
    link.download = `${selectedAgent.id}-${mode}-${style}.png`;
    link.href = canvas.toDataURL("image/png");
    link.click();
  };

  return (
    <section className="grid-2">
      <div className="card">
        <h2 style={{ marginTop: 0 }}>Estudio Gráfico ZZZ (Indexcast #1 + #2)</h2>
        <div style={{ display: "grid", gap: 12 }}>
          <label>
            Agente
            <select
              className="select"
              style={{ width: "100%", marginTop: 4 }}
              value={selectedAgent.id}
              onChange={(e) => {
                const found = agents.find((a) => a.id === e.target.value);
                if (found) {
                  onSelectAgent(found);
                  setTitle(found.name.toUpperCase());
                }
              }}
            >
              {agents.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.name} ({a.element})
                </option>
              ))}
            </select>
          </label>

          <div style={{ display: "flex", gap: 10 }}>
            <button
              className={`tab-btn ${mode === "thumbnail" ? "active" : ""}`}
              onClick={() => setMode("thumbnail")}
            >
              Miniatura YouTube (16:9)
            </button>
            <button
              className={`tab-btn ${mode === "passive" ? "active" : ""}`}
              onClick={() => setMode("passive")}
            >
              Infografía de Pasiva
            </button>
          </div>

          <div style={{ display: "flex", gap: 8 }}>
            {(["editorial", "dreamy", "glitch"] as const).map((st) => (
              <button
                key={st}
                className={`tab-btn ${style === st ? "active" : ""}`}
                onClick={() => setStyle(st)}
              >
                Estilo: {st}
              </button>
            ))}
          </div>

          {mode === "thumbnail" && (
            <>
              <input
                className="input"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Titular principal (3 tonos)"
              />
              <input
                className="input"
                value={subtitle}
                onChange={(e) => setSubtitle(e.target.value)}
                placeholder="Subtítulo light"
              />
            </>
          )}

          <label style={{ fontSize: "0.85rem", color: "var(--muted)" }}>
            Semitonos ({Math.round(halftoneOpacity * 100)}%)
            <input
              type="range"
              min="0"
              max="0.4"
              step="0.02"
              value={halftoneOpacity}
              onChange={(e) => setHalftoneOpacity(Number(e.target.value))}
              style={{ width: "100%" }}
            />
          </label>

          <label style={{ fontSize: "0.85rem", color: "var(--muted)" }}>
            Ruido / Granulado ({Math.round(grainOpacity * 100)}%)
            <input
              type="range"
              min="0"
              max="0.12"
              step="0.01"
              value={grainOpacity}
              onChange={(e) => setGrainOpacity(Number(e.target.value))}
              style={{ width: "100%" }}
            />
          </label>

          <label style={{ fontSize: "0.85rem", color: "var(--muted)" }}>
            Kerning ({kerningEm.toFixed(2)}em)
            <input
              type="range"
              min="-0.08"
              max="0.02"
              step="0.01"
              value={kerningEm}
              onChange={(e) => setKerningEm(Number(e.target.value))}
              style={{ width: "100%" }}
            />
          </label>

          <button className="btn btn-primary" onClick={exportCanvasPng}>
            Descargar PNG desde Navegador
          </button>

          <code
            style={{
              display: "block",
              padding: 12,
              background: "#070709",
              border: "1px solid var(--border-strong)",
              borderLeft: `4px solid ${accent}`,
              fontFamily: "var(--mono)",
              fontSize: "0.78rem",
              wordBreak: "break-all",
              color: "#e4e4e7",
            }}
          >
            {cliCommand}
          </code>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Vista Previa H.D.D. en Vivo</h3>
        <div
          className="studio-canvas"
          style={{
            background: `radial-gradient(circle at 72% 45%, ${accent}33 0%, #0b0b0f 64%, #050507 100%)`,
          }}
        >
          <div
            className="studio-hazard-top"
            style={{
              background: `repeating-linear-gradient(-45deg, ${accent}, ${accent} 10px, #09090c 10px, #09090c 20px)`,
            }}
          />
          <div className="studio-halftone" style={{ opacity: halftoneOpacity }} />
          <div
            style={{
              position: "absolute",
              left: 16,
              bottom: -12,
              fontSize: "5.2rem",
              fontWeight: 900,
              color: "rgba(255,255,255,0.05)",
              letterSpacing: "-0.06em",
              userSelect: "none",
            }}
          >
            {selectedAgent.name.split(" ")[0].toUpperCase()}
          </div>

          <div
            style={{
              position: "relative",
              zIndex: 2,
              padding: 24,
              height: "100%",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div>
              <div style={{ display: "flex", gap: 6, marginBottom: 10 }}>
                <span className="badge" style={{ borderColor: accent, color: accent }}>
                  {selectedAgent.element}
                </span>
                <span className="badge">{selectedAgent.specialty}</span>
              </div>
              <div
                style={{
                  fontSize: "2.35rem",
                  fontWeight: 900,
                  lineHeight: 0.92,
                  letterSpacing: `${kerningEm}em`,
                  background: `linear-gradient(90deg, ${accent}, #ffffff, ${accent})`,
                  WebkitBackgroundClip: "text",
                  WebkitTextFillColor: "transparent",
                  filter:
                    style === "dreamy"
                      ? `drop-shadow(0 0 18px ${accent})`
                      : "drop-shadow(0 4px 10px rgba(0,0,0,0.9))",
                }}
              >
                {mode === "passive" ? selectedAgent.name.toUpperCase() : title}
              </div>
              <div style={{ marginTop: 6, fontSize: "0.85rem", fontWeight: 300, letterSpacing: "0.14em" }}>
                {mode === "passive" ? "PASIVA CENTRAL · ESPAÑOL OFICIAL" : subtitle}
              </div>
              {mode === "passive" && (
                <p style={{ marginTop: 14, fontSize: "0.9rem", maxWidth: "70%", color: "#e2e8f0" }}>
                  {selectedAgent.passiveEs}
                </p>
              )}
            </div>

            {mode === "thumbnail" && (
              <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
                {selectedAgent.recommendedWEngine && (
                  <div className="badge" style={{ borderColor: accent }}>
                    W-Engine: {selectedAgent.recommendedWEngine}
                  </div>
                )}
                {selectedAgent.recommendedDiscs && (
                  <div className="badge">Discos: {selectedAgent.recommendedDiscs}</div>
                )}
              </div>
            )}
          </div>

          {selectedAgent.iconUrl && (
            <img
              src={selectedAgent.iconUrl}
              alt={selectedAgent.name}
              style={{
                position: "absolute",
                right: 8,
                bottom: 0,
                height: "92%",
                objectFit: "contain",
                filter: `drop-shadow(-8px 10px 16px rgba(0,0,0,0.85)) drop-shadow(0 0 18px ${accent}88)`,
              }}
            />
          )}
          <div className="studio-grain" style={{ opacity: grainOpacity }} />
        </div>
      </div>
    </section>
  );
}
