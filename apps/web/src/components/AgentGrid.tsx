import { type CSSProperties, useMemo, useState } from "react";
import { Contrast, Plus, Sparkles } from "lucide-react";
import type { AgentRecord } from "../types/zzz";

interface AgentGridProps {
  agents: AgentRecord[];
  onSendToStudio: (agent: AgentRecord) => void;
  onAddToTeam: (agent: AgentRecord) => void;
}

const ELEMENT_COLORS: Record<string, string> = {
  Eléctrico: "#2563EB",
  Electric: "#2563EB",
  Fuego: "#FF6B00",
  Fire: "#FF6B00",
  Hielo: "#00C8FF",
  Ice: "#00C8FF",
  Físico: "#EAB308",
  Physical: "#EAB308",
  Etéreo: "#DB2777",
  Ether: "#DB2777",
  Viento: "#10B981",
  Wind: "#10B981",
  Lumiflux: "#A855F7",
};

function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return "?";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
}

export function AgentGrid({ agents, onSendToStudio, onAddToTeam }: AgentGridProps) {
  const [search, setSearch] = useState("");
  const [elementFilter, setElementFilter] = useState("ALL");
  const [specialtyFilter, setSpecialtyFilter] = useState("ALL");
  const [mindscapeMode, setMindscapeMode] = useState<"m0" | "m3">("m3");
  const [failedIcons, setFailedIcons] = useState<Record<string, boolean>>({});

  const elements = useMemo(
    () => Array.from(new Set(agents.map((a) => a.element).filter(Boolean))).sort(),
    [agents]
  );
  const specialties = useMemo(
    () => Array.from(new Set(agents.map((a) => a.specialty).filter(Boolean))).sort(),
    [agents]
  );

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return agents.filter((a) => {
      if (elementFilter !== "ALL" && a.element !== elementFilter) return false;
      if (specialtyFilter !== "ALL" && a.specialty !== specialtyFilter) return false;
      if (!q) return true;
      return (
        a.name.toLowerCase().includes(q) ||
        a.faction.toLowerCase().includes(q) ||
        a.element.toLowerCase().includes(q) ||
        (a.passiveEs ?? "").toLowerCase().includes(q)
      );
    });
  }, [agents, search, elementFilter, specialtyFilter]);

  return (
    <section className={mindscapeMode === "m0" ? "mindscape-m0" : ""}>
      <div className="filters-bar">
        <input
          className="input"
          aria-label="Buscar agente"
          placeholder="Buscar agente, facción o mecánica..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select
          className="select"
          aria-label="Filtrar por atributo"
          value={elementFilter}
          onChange={(e) => setElementFilter(e.target.value)}
        >
          <option value="ALL">Todos los atributos</option>
          {elements.map((el) => (
            <option key={el} value={el}>
              {el}
            </option>
          ))}
        </select>
        <select
          className="select"
          aria-label="Filtrar por especialidad"
          value={specialtyFilter}
          onChange={(e) => setSpecialtyFilter(e.target.value)}
        >
          <option value="ALL">Todas las especialidades</option>
          {specialties.map((sp) => (
            <option key={sp} value={sp}>
              {sp}
            </option>
          ))}
        </select>
        <button
          type="button"
          className={`tab-btn tab-btn-dark ${mindscapeMode === "m0" ? "active" : ""}`}
          onClick={() => setMindscapeMode((prev) => (prev === "m0" ? "m3" : "m0"))}
          title="Alternar vista bicroma Mindscape M0 o color completo M3+"
        >
          <Contrast size={15} aria-hidden="true" />
          {mindscapeMode === "m0" ? "Mindscape M0" : "Color M3+"}
        </button>
      </div>

      <div className="filters-meta">
        <span>
          Mostrando {filtered.length} de {agents.length} agentes · Nombres/facciones ES + pasivas originales de Nanoka
        </span>
        <span>
          Modo: {mindscapeMode === "m0" ? "Bicromo B&N + color focal" : "Full Color con efecto sticker"}
        </span>
      </div>

      {filtered.length === 0 ? (
        <div className="panel-paper">
          <h2 className="section-heading">Sin coincidencias</h2>
          <p style={{ margin: "6px 0 0" }}>
            Ajusta el filtro de atributo, especialidad o término de búsqueda para mostrar agentes del archivo.
          </p>
        </div>
      ) : (
        <div className="agent-grid">
          {filtered.map((agent, idx) => {
            const accent = agent.accentColor || ELEMENT_COLORS[agent.element] || "#FFE000";
            const elColor = ELEMENT_COLORS[agent.element] || "#0A0A0A";
            const showIcon = Boolean(agent.iconUrl) && !failedIcons[agent.id];
            const cardStyle = { "--agent-accent": accent } as CSSProperties;

            return (
              <article key={agent.id} className="agent-card" style={cardStyle}>
                <div className="agent-hero">
                  <div className="agent-hero-accent" aria-hidden="true" />
                  <div className="agent-hero-halftone" aria-hidden="true" />
                  <div className="agent-hero-bg-word" aria-hidden="true">
                    {agent.name.split(" ")[0]}
                  </div>

                  <span
                    className={`agent-rank-chip ${agent.rarity === "S" ? "agent-rank-s" : ""}`}
                    aria-label={`Rango ${agent.rarity}`}
                  >
                    {agent.rarity}
                  </span>

                  <div className="agent-portrait-wrap">
                    {showIcon ? (
                      <img
                        className="agent-portrait"
                        src={agent.iconUrl!}
                        alt={agent.name}
                        loading={idx < 12 ? "eager" : "lazy"}
                        decoding="async"
                        onError={() =>
                          setFailedIcons((prev) => ({ ...prev, [agent.id]: true }))
                        }
                      />
                    ) : (
                      <div className="portrait-fallback" aria-hidden="true">
                        {getInitials(agent.name)}
                      </div>
                    )}
                  </div>
                </div>

                <div className="agent-body">
                  <div>
                    <h2 className="agent-name">{agent.name}</h2>
                    <p className="agent-faction">{agent.faction}</p>
                  </div>

                  <div className="chip-row">
                    <span
                      className="pill"
                      style={{
                        background: elColor,
                        color: agent.element === "Físico" || agent.element === "Hielo" ? "#0a0a0a" : "#ffffff",
                      }}
                    >
                      {agent.element}
                    </span>
                    <span className="pill">{agent.specialty}</span>
                    <span className="pill pill-dark">#{agent.id}</span>
                  </div>

                  <p className="agent-passive">
                    {agent.passiveEs || "Pasiva disponible al sincronizar detalles desde Nanoka o TextMap ES."}
                  </p>

                  <div className="agent-actions">
                    <button type="button" className="btn" onClick={() => onAddToTeam(agent)}>
                      <Plus size={14} aria-hidden="true" /> Al equipo
                    </button>
                    <button
                      type="button"
                      className="btn btn-primary"
                      onClick={() => onSendToStudio(agent)}
                    >
                      <Sparkles size={14} aria-hidden="true" /> Estudio
                    </button>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
