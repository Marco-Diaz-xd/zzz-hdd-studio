import { useMemo } from "react";
import { evaluateTeam, suggestPartners } from "../engine/synergy";
import type { AgentRecord } from "../types/zzz";

interface TeamSimulatorProps {
  roster: AgentRecord[];
  team: AgentRecord[];
  onChangeTeam: (nextTeam: AgentRecord[]) => void;
}

export function TeamSimulator({ roster, team, onChangeTeam }: TeamSimulatorProps) {
  const evaluation = useMemo(() => {
    if (team.length === 0) return null;
    return evaluateTeam(team);
  }, [team]);

  const suggestions = useMemo(() => {
    if (team.length === 0) return roster.slice(0, 3);
    return suggestPartners(team, roster, 4);
  }, [team, roster]);

  const setSlot = (slotIndex: number, agentId: string) => {
    const found = roster.find((a) => a.id === agentId);
    if (!found) return;
    const next = [...team];
    next[slotIndex] = found;
    onChangeTeam(next.filter(Boolean).slice(0, 3));
  };

  const removeSlot = (slotIndex: number) => {
    onChangeTeam(team.filter((_, idx) => idx !== slotIndex));
  };

  return (
    <section className="grid-2">
      <div className="card">
        <h2 style={{ marginTop: 0 }}>Simulador de Escuadrón (Máx. 3 Agentes)</h2>
        <p style={{ color: "var(--muted)", fontSize: "0.9rem" }}>
          Evalúa en vivo la activación real de Habilidad Adicional (Facción, Atributo y Especialidad) y cobertura táctica.
        </p>

        <div style={{ display: "grid", gap: 12, marginTop: 16 }}>
          {[0, 1, 2].map((slot) => {
            const current = team[slot];
            const memberEval = evaluation?.members[slot];
            return (
              <div
                key={slot}
                className="card"
                style={{ background: "var(--surface-2)", padding: 14 }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                  <strong>Espacio {slot + 1}</strong>
                  {current && (
                    <button className="btn" onClick={() => removeSlot(slot)}>
                      Quitar
                    </button>
                  )}
                </div>

                <select
                  className="select"
                  style={{ width: "100%", marginTop: 10 }}
                  value={current?.id ?? ""}
                  onChange={(e) => setSlot(slot, e.target.value)}
                >
                  <option value="">-- Seleccionar agente --</option>
                  {roster.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.name} ({a.element} · {a.specialty} · {a.faction})
                    </option>
                  ))}
                </select>

                {memberEval && (
                  <div style={{ marginTop: 10 }}>
                    {memberEval.isAdditionalActive ? (
                      <span className="badge badge-ok">
                        Habilidad Adicional Activa: {memberEval.matchedReasons.join(", ")}
                      </span>
                    ) : (
                      <span className="badge badge-warn">{memberEval.missingHint}</span>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      <div className="card">
        <h2 style={{ marginTop: 0 }}>Diagnóstico de Sinergia</h2>
        {evaluation ? (
          <>
            <div style={{ fontSize: "2rem", fontWeight: 900, color: evaluation.activeCount === 3 ? "#4ade80" : "#facc15" }}>
              {evaluation.activeCount} / {evaluation.totalCount} Pasivas Activas
            </div>

            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", margin: "14px 0" }}>
              <span className={`badge ${evaluation.roleCoverage.dps ? "badge-ok" : "badge-warn"}`}>
                DPS: {evaluation.roleCoverage.dps ? "Cubierto" : "Falta"}
              </span>
              <span className={`badge ${evaluation.roleCoverage.breakerOrAnomaly ? "badge-ok" : "badge-warn"}`}>
                Aturdimiento / Anomalía: {evaluation.roleCoverage.breakerOrAnomaly ? "Cubierto" : "Falta"}
              </span>
              <span className={`badge ${evaluation.roleCoverage.supportOrDefense ? "badge-ok" : "badge-warn"}`}>
                Auxiliar / Defensa: {evaluation.roleCoverage.supportOrDefense ? "Cubierto" : "Falta"}
              </span>
            </div>
          </>
        ) : (
          <p style={{ color: "var(--muted)" }}>Selecciona al menos un agente para evaluar.</p>
        )}

        <h3 style={{ marginTop: 22 }}>Compañeros Recomendados</h3>
        <div style={{ display: "grid", gap: 10 }}>
          {suggestions.map((cand) => (
            <div
              key={cand.id}
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                padding: "10px 14px",
                background: "var(--surface-2)",
                border: "1px solid var(--border-strong)",
                borderLeft: "4px solid var(--accent)",
              }}
            >
              <div>
                <strong>{cand.name}</strong>
                <div style={{ fontSize: "0.8rem", color: "var(--muted)" }}>
                  {cand.element} · {cand.specialty} · {cand.faction}
                </div>
              </div>
              <button
                className="btn"
                onClick={() => {
                  if (team.length < 3) {
                    onChangeTeam([...team, cand]);
                  } else {
                    onChangeTeam([team[0], team[1], cand]);
                  }
                }}
              >
                Completar
              </button>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
