import { useState, type CSSProperties } from "react";
import type { GatePhase } from "./playbackGate";
import type { RelayTelemetry } from "./relay";
import { seconds } from "./timing";

export interface TelemetrySnapshot {
  endpointMs?: number;
  asrMs?: number | null;
  asrQueueMs?: number | null;
  ttsMs?: number | null;
  ttsEngine?: string;
  refusalStatus: string;
  wsConnected?: boolean;
  relay?: RelayTelemetry;
  gatePhase?: GatePhase;
}

const pillChipStyle: CSSProperties = {
  display: "inline-flex",
  alignItems: "center",
  padding: "0.22rem 0.62rem",
  borderRadius: "9999px",
  background: "var(--surface-subtle)",
  border: "1px solid var(--border-default)",
  color: "var(--ink-primary)",
  fontSize: "0.75rem",
  fontWeight: 600,
  lineHeight: 1.3,
  fontVariantNumeric: "tabular-nums lining-nums",
  maxWidth: "100%",
  overflowWrap: "anywhere",
};

export function TelemetryBar({ metrics }: { metrics: TelemetrySnapshot }) {
  const [expanded, setExpanded] = useState(false);
  const endpointLabel = metrics.endpointMs !== undefined ? seconds(metrics.endpointMs) : "—";
  const asrLabel = metrics.asrMs != null ? `${metrics.asrMs} ms` : "Standby";
  const ttsLabel = metrics.ttsMs != null ? `${metrics.ttsMs} ms` : "Standby";
  const isOffline = metrics.wsConnected === false;
  const isRefusal = metrics.refusalStatus.toLowerCase().includes("refusal");

  const bentoCards = [
    { label: "ENDPOINT WINDOW", value: endpointLabel },
    {
      label: "ASR LATENCY",
      value: `${asrLabel}${metrics.asrQueueMs ? ` (q:${metrics.asrQueueMs}ms)` : ""}`,
    },
    {
      label: "TTS LATENCY",
      value: `${ttsLabel}${metrics.ttsEngine ? ` · ${metrics.ttsEngine}` : ""}`,
    },
    { label: "REFUSAL / OFFER", value: metrics.refusalStatus },
    {
      label: "RELAY & VAD GATE",
      value: `${
        metrics.relay
          ? `seq ${metrics.relay.seq ?? 0} · turn ${metrics.relay.turnSeq ?? 0} · drops ${metrics.relay.drops}`
          : "Offline"
      }${metrics.gatePhase ? ` · ${metrics.gatePhase}` : ""}`,
    },
  ];

  return (
    <aside aria-label="Live telemetry" className="svara-telemetry-bar">
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          gap: "0.5rem 0.75rem",
          flexWrap: "wrap",
        }}
      >
        <button
          type="button"
          aria-expanded={expanded}
          onClick={() => setExpanded(prev => !prev)}
          style={{
            background: "transparent",
            border: "none",
            padding: "0.25rem 0",
            minHeight: "40px",
            color: "var(--ink-secondary)",
            fontSize: "0.75rem",
            display: "flex",
            alignItems: "center",
            justifyContent: "flex-start",
            flexWrap: "wrap",
            gap: "0.35rem 0.45rem",
            cursor: "pointer",
            textAlign: "left",
            flex: "1 1 180px",
            minWidth: 0,
            maxWidth: "100%",
          }}
        >
          <span
            aria-hidden="true"
            style={{
              width: "8px",
              height: "8px",
              borderRadius: "50%",
              flexShrink: 0,
              background: isOffline ? "var(--status-warning-fg)" : "var(--status-success-fg)",
              display: "inline-block",
            }}
          />
          <span
            className="font-mono"
            style={{
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              color: "var(--ink-strong)",
              fontSize: "0.75rem",
              fontWeight: 700,
              whiteSpace: "nowrap",
            }}
          >
            Telemetry
          </span>
          <span
            className="font-mono"
            style={{
              display: "inline-flex",
              alignItems: "center",
              flexWrap: "wrap",
              gap: "0.3rem",
              minWidth: 0,
              maxWidth: "100%",
            }}
          >
            <span style={pillChipStyle}>WIN {endpointLabel}</span>
            <span style={pillChipStyle}>ASR {asrLabel}</span>
            <span style={pillChipStyle}>TTS {ttsLabel}</span>
            <span
              style={{
                ...pillChipStyle,
                color: isRefusal ? "var(--status-warning-fg)" : "var(--ink-strong)",
                borderColor: isRefusal ? "var(--status-warning-border)" : "var(--border-default)",
                background: isRefusal ? "var(--status-warning-bg)" : pillChipStyle.background,
                fontWeight: 700,
              }}
            >
              {metrics.refusalStatus}
            </span>
          </span>
        </button>
        <button
          type="button"
          onClick={() => setExpanded(prev => !prev)}
          className="font-mono svara-metrics-toggle"
          style={{
            flexShrink: 0,
            minHeight: "36px",
            marginLeft: "auto",
            background: "var(--surface-tint)",
            border: "1px solid var(--border-strong)",
            color: "var(--ink-strong)",
            fontSize: "0.75rem",
            fontWeight: 700,
            padding: "0.28rem 0.85rem",
            borderRadius: "var(--radius-md)",
            cursor: "pointer",
            whiteSpace: "nowrap",
          }}
        >
          {expanded ? "Hide" : "Metrics"}
        </button>
      </div>

      {expanded && (
        <div
          className="font-mono"
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 140px), 1fr))",
            gap: "0.65rem",
            marginTop: "0.75rem",
            paddingTop: "0.75rem",
            borderTop: "1px solid var(--border-default)",
          }}
        >
          {bentoCards.map(card => (
            <div key={card.label} className="svara-bento-well" style={{ padding: "0.7rem 0.85rem" }}>
              <div style={{ color: "var(--ink-muted)", fontSize: "0.75rem", fontWeight: 700 }}>
                {card.label}
              </div>
              <div style={{ color: "var(--ink-strong)", fontSize: "0.85rem", fontWeight: 700, marginTop: "0.2rem", overflowWrap: "anywhere" }}>
                {card.value}
              </div>
            </div>
          ))}
        </div>
      )}
    </aside>
  );
}
