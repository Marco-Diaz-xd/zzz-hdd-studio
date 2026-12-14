import { useMemo, useState } from "react";
import type { AgentRecord } from "../types/zzz";

interface AgentGridProps {
  agents: AgentRecord[];
  onSendToStudio: (agent: AgentRecord) => void;
  onAddToTeam: (agent: AgentRecord) => void;
}

export function AgentGrid({ agents, onSendToStudio, onAddToTeam }: AgentGridProps) {
  const [search, setSearch] = useState("");
  const [elementFilter, setElementFilter] = useState("ALL");
  const [specialtyFilter, setSpecialtyFilter] = useState("ALL");

  const elements = useMemo(
    () => Array.from(new Set(agents.map((a) => a.element).filter(Boolean))),
    [agents]
  );
  const specialties = useMemo(
    () => Array.from(new Set(agents.map((a) => a.specialty).filter(Boolean))),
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
        (a.passiveEs ?? "").toLowerCase().includes(q)
      );
    });
  }, [agents, search, elementFilter, specialtyFilter]);

  return (
    <section>
      <div className="filters-row">
        <input
          className="input"
          placeholder="Buscar agente, facción o mecánica..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select
          className="select"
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
      </div>

      <div className="grid-3">
        {filtered.map((agent) => {
          const accent = agent.accentColor || "#AECE32";
          return (
            <article
              key={agent.id}
              className="card"
              style={{ borderTop: `3px solid ${accent}` }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <div>
                  <h3 style={{ margin: 0 }}>{agent.name}</h3>
                  <small style={{ color: "var(--muted)" }}>{agent.faction}</small>
                </div>
                <span className="badge" style={{ borderColor: accent, color: accent }}>
                  Rango {agent.rarity}
                </span>
              </div>

              <div style={{ display: "flex", gap: 6, flexWrap: "wrap", margin: "12px 0" }}>
                <span className="badge">{agent.element}</span>
                <span className="badge">{agent.specialty}</span>
              </div>

              <p style={{ fontSize: "0.88rem", color: "#cbd5e1", lineHeight: 1.45, minHeight: 56 }}>
                {agent.passiveEs || "Pasiva sincronizable desde ZenlessData TextMap ES."}
              </p>

              <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
                <button className="btn" onClick={() => onAddToTeam(agent)}>
                  + Al Equipo
                </button>
                <button className="btn" onClick={() => onSendToStudio(agent)}>
                  Estudio Gráfico
                </button>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
