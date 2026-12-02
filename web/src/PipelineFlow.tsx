import React from "react";

interface PipelineFlowProps {
  phase: "idle" | "starting" | "recording" | "processing" | "playing" | "sending";
  hasDraft: boolean;
  reviewed: boolean;
  connected: boolean;
  waitMs: number;
  lastEventStatus?: string;
}

export const PipelineFlow: React.FC<PipelineFlowProps> = ({
  phase,
  hasDraft,
  reviewed,
  connected,
  waitMs,
  lastEventStatus,
}) => {
  const stageIndex =
    phase === "sending" || reviewed
      ? 3
      : hasDraft
        ? 2
        : phase === "processing"
          ? 1
          : phase === "recording" || phase === "starting" || connected
            ? 0
            : -1;

  const stages = [
    {
      num: "1.1",
      title: "Capture & Cadence Guard",
      detail: `${(waitMs / 1000).toFixed(1)}s Silero VAD window · zero mid-pause cutoff`,
      status: phase === "recording" ? "Listening" : "Armed",
    },
    {
      num: "1.2",
      title: "Hindi ASR & Phonetic Lexicon",
      detail: "Devanagari recognition + reversible clinic-scoped entity map",
      status: phase === "processing" ? "Transcribing" : hasDraft ? "Resolved" : "Standby",
    },
    {
      num: "1.3",
      title: "Private Review & Consent Gate",
      detail: "Raw wording visible, 300ms echo guard, explicit read-back check",
      status: reviewed ? "Approved" : hasDraft ? "Reviewing" : "Confidential",
    },
    {
      num: "1.4",
      title: "Verified Clinic / Voice Delivery",
      detail: lastEventStatus || "Authoritative WebSocket relay & personal WAV parity",
      status: phase === "sending" ? "Sending" : connected ? "Synced" : "Solo ready",
    },
  ];

  return (
    <section className="svara-pipeline-section svara-lab-bracket" aria-label="SvaraBridge Clinical Safety Pipeline">
      <div className="svara-pipeline-header">
        <div>
          <div className="svara-kicker-row">
            <span className="svara-kicker-label">HOW IT WORKS</span>
          </div>
          <h2 className="svara-pipeline-heading">Patient-controlled speech pipeline</h2>
          <p className="svara-pipeline-sub">
            Every spoken turn passes through four verifiable safety stages before leaving your device.
          </p>
        </div>
        <span className="svara-badge svara-badge-mint font-mono svara-tabular-num">
          4 STAGES · VERIFIED
        </span>
      </div>

      <div className="svara-pipeline-table" role="list">
        <div className="svara-pipeline-table-head font-mono" aria-hidden="true">
          <span>STAGE</span>
          <span>CLINICAL SAFEGUARD</span>
          <span>STATUS</span>
        </div>

        {stages.map((st, idx) => {
          const isCurrent = idx === stageIndex;
          const isDone = idx < stageIndex;
          return (
            <div
              key={st.num}
              role="listitem"
              className={`svara-pipeline-row ${isCurrent ? "is-active" : ""}`}
            >
              <div className="svara-pipeline-stage-cell">
                <span
                  className={`svara-stage-pip ${isCurrent ? "is-live" : isDone ? "is-done" : ""}`}
                  aria-hidden="true"
                />
                <span className="font-mono svara-tabular-num svara-pipeline-num">{st.num}</span>
                <strong style={{ color: "var(--ink-strong)" }}>{st.title}</strong>
              </div>
              <p className="svara-pipeline-detail">{st.detail}</p>
              <div className="svara-pipeline-status-cell">
                <span className={`svara-badge ${isCurrent ? "svara-badge-mint" : ""}`}>
                  {st.status}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};
