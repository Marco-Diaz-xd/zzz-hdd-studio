import { useMemo, useState } from "react";
import { compareWEngines, filterWEnginesByRole } from "../engine/wengine_compare";
import type { WEngineRecord } from "../types/zzz";

interface WEngineTableProps {
  wengines: WEngineRecord[];
}

export function WEngineTable({ wengines }: WEngineTableProps) {
  const [roleFilter, setRoleFilter] = useState<"ALL" | "dps" | "breakerOrAnomaly" | "supportOrDefense">("ALL");

  const compared = useMemo(() => compareWEngines(wengines), [wengines]);
  const rows = useMemo(
    () => (roleFilter === "ALL" ? compared : filterWEnginesByRole(compared, roleFilter)),
    [compared, roleFilter]
  );

  return (
    <section className="card">
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 12, marginBottom: 16 }}>
        <div>
          <h2 style={{ margin: 0 }}>Comparador de W-Engines</h2>
          <small style={{ color: "var(--muted)" }}>
            Diferencial porcentual de ATQ base y recomendaciones por rol
          </small>
        </div>
        <select
          className="select"
          value={roleFilter}
          onChange={(e) => setRoleFilter(e.target.value as typeof roleFilter)}
        >
          <option value="ALL">Todos los roles</option>
          <option value="dps">Atacante / DPS</option>
          <option value="breakerOrAnomaly">Aturdimiento / Anomalía</option>
          <option value="supportOrDefense">Auxiliar / Defensa</option>
        </select>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>W-Engine</th>
              <th>Rango</th>
              <th>Especialidad</th>
              <th>ATQ Base</th>
              <th>Delta %</th>
              <th>Substat</th>
              <th>Efecto (ES)</th>
              <th>Recomendado</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                <td><strong>{row.name}</strong></td>
                <td><span className="badge">{row.rarity}</span></td>
                <td>{row.specialty}</td>
                <td>{row.atkBase}</td>
                <td>
                  <span className={`badge ${row.deltaPct >= 0 ? "badge-ok" : "badge-warn"}`}>
                    {row.deltaPct >= 0 ? `+${row.deltaPct}%` : `${row.deltaPct}%`}
                  </span>
                </td>
                <td>{row.secondaryStat}</td>
                <td style={{ maxWidth: 340, color: "#cbd5e1" }}>{row.effectEs}</td>
                <td>{(row.recommendedFor ?? []).join(", ") || "General"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
