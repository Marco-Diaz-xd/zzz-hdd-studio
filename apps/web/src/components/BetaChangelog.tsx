import { useEffect, useState } from "react";
import { AlertOctagon, AlertTriangle, Info, X } from "lucide-react";
import type { BetaDiffRecord } from "../types/zzz";

interface BetaChangelogProps {
  diffs: BetaDiffRecord[];
}

const getToastKey = (item: BetaDiffRecord) =>
  `${item.id}::${item.field}::${item.versionTo}::${item.newValue}`;

function resolveSeverity(severity: BetaDiffRecord["severity"]): "info" | "warning" | "breaking" {
  if (severity === "breaking" || severity === "warning") return severity;
  return "info";
}

function SeverityIcon({ severity }: { severity: "info" | "warning" | "breaking" }) {
  if (severity === "breaking") return <AlertOctagon size={15} aria-hidden="true" />;
  if (severity === "warning") return <AlertTriangle size={15} aria-hidden="true" />;
  return <Info size={15} aria-hidden="true" />;
}

export function BetaChangelog({ diffs }: BetaChangelogProps) {
  const [autoDismiss, setAutoDismiss] = useState(true);
  const [visibleToasts, setVisibleToasts] = useState<BetaDiffRecord[]>(diffs);

  useEffect(() => {
    setVisibleToasts(diffs);
  }, [diffs]);

  useEffect(() => {
    if (!autoDismiss) return;
    const timer = window.setTimeout(() => {
      // Oculta unicamente las informativas tras 5 s; warning y breaking permanecen fijas.
      setVisibleToasts((prev) => prev.filter((item) => resolveSeverity(item.severity) !== "info"));
    }, 5000);
    return () => window.clearTimeout(timer);
  }, [autoDismiss, diffs]);

  return (
    <section className="grid-2">
      <div className="panel-paper">
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 10,
            marginBottom: 14,
          }}
        >
          <h2 className="section-heading" style={{ margin: 0 }}>
            Alertas beta en vivo
          </h2>
          <label
            style={{
              fontSize: "0.82rem",
              fontWeight: 700,
              color: "var(--zzz-ink)",
              display: "flex",
              gap: 6,
              alignItems: "center",
              cursor: "pointer",
            }}
          >
            <input
              type="checkbox"
              checked={autoDismiss}
              onChange={(e) => setAutoDismiss(e.target.checked)}
            />
            Auto-ocultar informativas (5 s)
          </label>
        </div>

        {visibleToasts.length === 0 ? (
          <div className="pill">Sin alertas activas en pantalla</div>
        ) : (
          <div style={{ display: "grid", gap: 10 }}>
            {visibleToasts.map((item) => {
              const key = getToastKey(item);
              const sev = resolveSeverity(item.severity);
              const toastClass =
                sev === "breaking"
                  ? "toast-banner toast-breaking"
                  : sev === "warning"
                  ? "toast-banner toast-warning"
                  : "toast-banner";
              const badgeClass =
                sev === "breaking" ? "pill-danger" : sev === "warning" ? "pill-warn" : "pill-info";

              return (
                <div key={key} className={toastClass}>
                  <div style={{ minWidth: 0 }}>
                    <div className="chip-row" style={{ marginBottom: 4 }}>
                      <span className={`pill ${badgeClass}`}>
                        <SeverityIcon severity={sev} /> {sev}
                      </span>
                      <strong style={{ fontSize: "0.9rem" }}>{item.entityName}</strong>
                    </div>
                    <div style={{ fontSize: "0.82rem", color: "#262522", wordBreak: "break-word" }}>
                      {item.field}: {item.oldValue} → <strong>{item.newValue}</strong>
                    </div>
                  </div>
                  <button
                    type="button"
                    className="btn"
                    style={{ padding: "6px 9px", flexShrink: 0 }}
                    onClick={() =>
                      setVisibleToasts((prev) => prev.filter((t) => getToastKey(t) !== key))
                    }
                    aria-label="Cerrar alerta"
                  >
                    <X size={14} aria-hidden="true" />
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="panel-dark">
        <h2 className="section-heading" style={{ color: "var(--zzz-yellow)", marginBottom: 14 }}>
          Historial de cambios (Nanoka Diff)
        </h2>

        {diffs.length === 0 ? (
          <div
            style={{
              padding: 16,
              background: "var(--zzz-asphalt-2)",
              border: "2px solid var(--zzz-paper)",
              fontSize: "0.9rem",
            }}
          >
            Sin diferencias entre la última sincronización y el snapshot previo. Cero falsos positivos.
          </div>
        ) : (
          <div style={{ display: "grid", gap: 10 }}>
            {diffs.map((d, idx) => {
              const sev = resolveSeverity(d.severity);
              const ticketClass =
                sev === "breaking"
                  ? "diff-ticket diff-breaking"
                  : sev === "warning"
                  ? "diff-ticket diff-warning"
                  : "diff-ticket";
              const pillClass =
                sev === "breaking" ? "pill-danger" : sev === "warning" ? "pill-warn" : "pill-info";

              return (
                <div key={`${d.id}-hist-${idx}`} className={ticketClass}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                    <strong>{d.entityName}</strong>
                    <span className={`pill ${pillClass}`}>
                      {d.versionFrom} → {d.versionTo}
                    </span>
                  </div>
                  <div style={{ marginTop: 6, fontSize: "0.84rem", color: "var(--zzz-paper)", wordBreak: "break-word" }}>
                    {d.field}: <s style={{ color: "var(--zzz-muted-dark)" }}>{d.oldValue}</s> →{" "}
                    <strong>{d.newValue}</strong>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </section>
  );
}
