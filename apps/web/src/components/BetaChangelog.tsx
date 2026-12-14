import { useEffect, useState } from "react";
import type { BetaDiffRecord } from "../types/zzz";

interface BetaChangelogProps {
  diffs: BetaDiffRecord[];
}

const getToastKey = (item: BetaDiffRecord) =>
  `${item.id}::${item.field}::${item.versionTo}::${item.newValue}`;

export function BetaChangelog({ diffs }: BetaChangelogProps) {
  const [autoDismiss, setAutoDismiss] = useState(true);
  const [visibleToasts, setVisibleToasts] = useState<BetaDiffRecord[]>(diffs);

  useEffect(() => {
    setVisibleToasts(diffs);
  }, [diffs]);

  useEffect(() => {
    if (!autoDismiss) return;
    const timer = window.setTimeout(() => {
      // Mantiene fijas las notificaciones de peligro (breaking); desvanece las informativas tras 5s.
      setVisibleToasts((prev) => prev.filter((item) => item.severity === "breaking"));
    }, 5000);
    return () => window.clearTimeout(timer);
  }, [autoDismiss, diffs]);

  return (
    <section className="grid-2">
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <h2 style={{ margin: 0 }}>Notificaciones Beta en Vivo</h2>
          <label style={{ fontSize: "0.85rem", color: "var(--muted)", display: "flex", gap: 6, alignItems: "center" }}>
            <input
              type="checkbox"
              checked={autoDismiss}
              onChange={(e) => setAutoDismiss(e.target.checked)}
            />
            Auto-ocultar informativas (5 s)
          </label>
        </div>

        {visibleToasts.length === 0 ? (
          <p style={{ color: "var(--muted)" }}>Sin alertas activas en pantalla.</p>
        ) : (
          visibleToasts.map((item) => {
            const key = getToastKey(item);
            return (
              <div
                key={key}
                className={`toast-banner ${item.severity === "breaking" ? "toast-breaking" : ""}`}
              >
                <div>
                  <strong>{item.entityName}</strong> · {item.field} ({item.oldValue} → {item.newValue})
                </div>
                <button
                  className="btn"
                  onClick={() =>
                    setVisibleToasts((prev) => prev.filter((t) => getToastKey(t) !== key))
                  }
                >
                  Cerrar
                </button>
              </div>
            );
          })
        )}
      </div>

      <div className="card">
        <h2 style={{ marginTop: 0 }}>Historial de Cambios Beta (Nanoka Diff)</h2>
        <div style={{ display: "grid", gap: 10 }}>
          {diffs.map((d, idx) => (
            <div
              key={`${d.id}-hist-${idx}`}
              style={{
                padding: 12,
                background: "var(--surface-2)",
                border: "1px solid var(--border-strong)",
                borderLeft: d.severity === "breaking" ? "4px solid var(--danger)" : "4px solid var(--accent)",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                <strong>{d.entityName}</strong>
                <span className={`badge ${d.severity === "breaking" ? "badge-warn" : "badge-ok"}`}>
                  {d.versionFrom} → {d.versionTo}
                </span>
              </div>
              <div style={{ marginTop: 6, fontSize: "0.88rem", color: "#cbd5e1" }}>
                {d.field}: <s>{d.oldValue}</s> → <strong>{d.newValue}</strong>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
