import { useMemo, useState } from "react";
import { compareWEngines, filterWEnginesByRole, type WEngineRole } from "../engine/wengine_compare";
import type { WEngineRecord } from "../types/zzz";

interface WEngineTableProps {
  wengines: WEngineRecord[];
}

export function WEngineTable({ wengines }: WEngineTableProps) {
  const [roleFilter, setRoleFilter] = useState<"ALL" | WEngineRole>("ALL");
  const [search, setSearch] = useState("");

  const compared = useMemo(() => compareWEngines(wengines), [wengines]);
  const rows = useMemo(() => {
    const byRole = roleFilter === "ALL" ? compared : filterWEnginesByRole(compared, roleFilter);
    const q = search.trim().toLowerCase();
    if (!q) return byRole;
    return byRole.filter(
      (row) =>
        row.name.toLowerCase().includes(q) ||
        row.specialty.toLowerCase().includes(q) ||
        row.secondaryStat.toLowerCase().includes(q) ||
        row.effectEs.toLowerCase().includes(q)
    );
  }, [compared, roleFilter, search]);

  return (
    <section className="panel-dark">
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "space-between",
          alignItems: "flex-end",
          gap: 14,
          marginBottom: 16,
        }}
      >
        <div>
          <h2 className="section-heading" style={{ color: "var(--zzz-yellow)" }}>
            Comparador de W-Engines
          </h2>
          <p style={{ margin: "2px 0 0", color: "var(--zzz-muted-dark)", fontSize: "0.88rem" }}>
            Ordenado por ATQ base descendente con diferencial porcentual frente al rango A base ({rows.length} de {wengines.length}).
          </p>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, minWidth: 260 }}>
          <input
            className="input"
            aria-label="Buscar W-Engine"
            style={{ width: 220 }}
            placeholder="Buscar arma o stat..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            className="select"
            aria-label="Filtrar W-Engines por rol"
            style={{ width: 220 }}
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value as "ALL" | WEngineRole)}
          >
            <option value="ALL">Todos los roles</option>
            <option value="dps">Atacante / Ruptura / DPS</option>
            <option value="breakerOrAnomaly">Aturdimiento / Anomalía</option>
            <option value="supportOrDefense">Auxiliar / Defensa / Armero</option>
          </select>
        </div>
      </div>

      <div className="table-wrap">
        <table className="zzz-table">
          <thead>
            <tr>
              <th>W-Engine</th>
              <th>Rango</th>
              <th>Especialidad</th>
              <th>ATQ Base</th>
              <th>Delta %</th>
              <th>Substat</th>
              <th>Efecto</th>
              <th>Recomendado</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                <td style={{ color: "var(--zzz-ink)" }}>
                  <strong>{row.name}</strong>
                </td>
                <td>
                  <span className={`pill ${row.rarity === "S" ? "pill-s" : ""}`}>
                    {row.rarity}
                  </span>
                </td>
                <td style={{ color: "var(--zzz-ink)" }}>{row.specialty}</td>
                <td style={{ color: "var(--zzz-ink)", fontWeight: 700 }}>{row.atkBase}</td>
                <td>
                  <span className={`pill ${row.deltaPct >= 0 ? "pill-ok" : "pill-warn"}`}>
                    {row.deltaPct >= 0 ? `+${row.deltaPct}%` : `${row.deltaPct}%`}
                  </span>
                </td>
                <td style={{ color: "var(--zzz-ink)" }}>{row.secondaryStat}</td>
                <td style={{ maxWidth: 340, color: "#262522" }}>{row.effectEs || "Sin descripción"}</td>
                <td style={{ color: "var(--zzz-muted-light)" }}>
                  {(row.recommendedFor ?? []).join(", ") || "General"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
