import { type CSSProperties, useMemo, useState } from "react";
import { AlertTriangle, CheckCircle2, Trash2, UserPlus } from "lucide-react";
import { evaluateTeam, suggestPartners } from "../engine/synergy";
import type { AgentRecord } from "../types/zzz";

interface TeamSimulatorProps {
  roster: AgentRecord[];
  team: AgentRecord[];
  onChangeTeam: (nextTeam: AgentRecord[]) => void;
}

export function TeamSimulator({ roster, team, onChangeTeam }: TeamSimulatorProps) {
  const [failedIcons, setFailedIcons] = useState<Record<string, boolean>>({});

  const evaluation = useMemo(() => {
    if (team.length === 0) return null;
    return evaluateTeam(team);
  }, [team]);

  const suggestions = useMemo(() => {
    if (team.length === 0) return roster.slice(0, 4);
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
      <div className="panel-dark">
        <h2 className="section-heading" style={{ color: "var(--zzz-yellow)" }}>
          Escuadrón activo (Máx. 3)
        </h2>
        <p style={{ margin: "4px 0 16px", color: "var(--zzz-muted-dark)", fontSize: "0.9rem" }}>
          Evalúa en vivo la Habilidad Adicional por facción, atributo y especialidad junto a la cobertura táctica.
        </p>

        <div style={{ display: "grid", gap: 14 }}>
          {[0, 1, 2].map((slot) => {
            const current = team[slot];
            const memberEval = evaluation?.members[slot];
            const accent = current?.accentColor || "#FFE000";
            const showIcon = Boolean(current?.iconUrl) && !failedIcons[current?.id ?? ""];
            const cardStyle = { "--agent-accent": accent } as CSSProperties;

            return (
              <div key={slot} className="slot-card" style={cardStyle}>
                <div className="slot-thumb">
                  {current && showIcon ? (
                    <img
                      className="slot-portrait"
                      src={current.iconUrl!}
                      alt={current.name}
                      onError={() =>
                        setFailedIcons((prev) => ({ ...prev, [current.id]: true }))
                      }
                    />
                  ) : (
                    <span
                      style={{
                        fontFamily: "var(--zzz-font-display)",
                        fontSize: "1.6rem",
                        color: "var(--zzz-yellow)",
                        marginBottom: 18,
                      }}
                    >
                      {current ? current.name.slice(0, 2).toUpperCase() : `0${slot + 1}`}
                    </span>
                  )}
                </div>

                <div style={{ minWidth: 0 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                    <span className="sticker-tag sticker-paper">
                      <span>Cinta 0{slot + 1}</span>
                    </span>
                    {current && (
                      <button
                        type="button"
                        className="btn"
                        style={{ padding: "5px 9px", fontSize: "0.76rem" }}
                        onClick={() => removeSlot(slot)}
                        aria-label={`Quitar espacio ${slot + 1}`}
                      >
                        <Trash2 size={13} aria-hidden="true" /> Quitar
                      </button>
                    )}
                  </div>

                  <select
                    className="select"
                    aria-label={`Seleccionar agente para espacio ${slot + 1}`}
                    style={{ marginTop: 8, padding: "8px 10px" }}
                    value={current?.id ?? ""}
                    onChange={(e) => setSlot(slot, e.target.value)}
                  >
                    <option value="">Seleccionar agente</option>
                    {roster.map((a) => (
                      <option key={a.id} value={a.id}>
                        {a.name} ({a.element} / {a.specialty} / {a.faction})
                      </option>
                    ))}
                  </select>

                  {memberEval && (
                    <div style={{ marginTop: 8 }}>
                      {memberEval.isAdditionalActive ? (
                        <span className="pill pill-ok">
                          <CheckCircle2 size={12} aria-hidden="true" />
                          Activa: {memberEval.matchedReasons.join(", ")}
                        </span>
                      ) : (
                        <span className="pill pill-warn">
                          <AlertTriangle size={12} aria-hidden="true" />
                          {memberEval.missingHint}
                        </span>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="panel-paper">
        <h2 className="section-heading">Diagnóstico de sinergia</h2>

        {evaluation ? (
          <>
            <div style={{ display: "flex", alignItems: "baseline", gap: 12, marginTop: 10 }}>
              <span className="score-display">
                {evaluation.activeCount}/{evaluation.totalCount}
              </span>
              <span className={`pill ${evaluation.activeCount === 3 ? "pill-ok" : "pill-warn"}`}>
                {evaluation.activeCount === 3 ? "Sinergia completa" : "Pasivas pendientes"}
              </span>
            </div>

            <div className="chip-row" style={{ margin: "14px 0 18px" }}>
              <span className={`pill ${evaluation.roleCoverage.dps ? "pill-ok" : "pill-warn"}`}>
                DPS: {evaluation.roleCoverage.dps ? "Cubierto" : "Falta"}
              </span>
              <span className={`pill ${evaluation.roleCoverage.breakerOrAnomaly ? "pill-ok" : "pill-warn"}`}>
                Aturdimiento / Anomalía: {evaluation.roleCoverage.breakerOrAnomaly ? "Cubierto" : "Falta"}
              </span>
              <span className={`pill ${evaluation.roleCoverage.supportOrDefense ? "pill-ok" : "pill-warn"}`}>
                Auxiliar / Defensa: {evaluation.roleCoverage.supportOrDefense ? "Cubierto" : "Falta"}
              </span>
            </div>
          </>
        ) : (
          <p style={{ color: "var(--zzz-muted-light)" }}>
            Añade al menos un agente al escuadrón para calcular compatibilidad.
          </p>
        )}

        <h3 style={{ margin: "18px 0 10px", fontFamily: "var(--zzz-font-display)", fontStyle: "italic", textTransform: "uppercase" }}>
          Compañeros recomendados
        </h3>

        <div style={{ display: "grid", gap: 10 }}>
          {suggestions.map((cand) => {
            const style = { "--agent-accent": cand.accentColor || "#0A0A0A" } as CSSProperties;
            return (
              <div key={cand.id} className="partner-row" style={style}>
                <div style={{ minWidth: 0 }}>
                  <strong style={{ fontSize: "0.96rem" }}>{cand.name}</strong>
                  <div style={{ fontSize: "0.78rem", color: "var(--zzz-muted-light)" }}>
                    {cand.element} · {cand.specialty} · {cand.faction}
                  </div>
                </div>
                <button
                  type="button"
                  className="btn btn-primary"
                  style={{ padding: "7px 11px", whiteSpace: "nowrap" }}
                  onClick={() => {
                    if (team.length < 3) {
                      onChangeTeam([...team, cand]);
                    } else {
                      onChangeTeam([team[0], team[1], cand]);
                    }
                  }}
                >
                  <UserPlus size={14} aria-hidden="true" /> Completar
                </button>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
