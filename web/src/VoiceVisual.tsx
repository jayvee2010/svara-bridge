import type { Recorder } from "./audio";
import { IconClock, IconMic, IconStop, IconVolume } from "./Icons";

interface VoiceVisualProps {
  active: boolean;
  recorder: Recorder | null;
  phase: "idle" | "starting" | "recording" | "processing" | "playing" | "sending";
  waitMs: number;
  onToggleRecord?: () => void;
  disabled?: boolean;
}

export function VoiceVisual({
  active: _active,
  recorder: _recorder,
  phase,
  waitMs,
  onToggleRecord,
  disabled,
}: VoiceVisualProps) {
  const stateLabels: Record<VoiceVisualProps["phase"], string> = {
    idle: "TAP TO SPEAK",
    starting: "OPENING MIC",
    recording: "LISTENING",
    processing: "RECOGNISING",
    playing: "PLAYING AUDIO",
    sending: "TRANSMITTING",
  };

  const buttonAriaLabel =
    phase === "recording"
      ? "Voice stage: Listening, activate to complete capture"
      : "Voice stage: Activate to capture speech turn";

  return (
    <div className="svara-visual-container">
      <button
        type="button"
        data-scan
        data-phase={phase}
        disabled={disabled}
        aria-pressed={phase === "recording"}
        aria-label={buttonAriaLabel}
        className={`svara-visual-stage ${phase === "recording" ? "is-recording" : ""}`}
        onClick={!disabled ? onToggleRecord : undefined}
      >
        {phase === "recording" ? (
          <IconStop size={28} />
        ) : phase === "playing" ? (
          <IconVolume size={28} />
        ) : (
          <IconMic size={28} />
        )}
        <span className="svara-visual-state">{stateLabels[phase]}</span>
        <span className="svara-visual-sub">
          {phase === "recording" ? "Tap to finish" : "Pause-tolerant capture"}
        </span>
      </button>

      <div className="svara-cadence-bar">
        <div className="svara-cadence-pill">
          <IconClock size={14} />
          <span className="font-mono">
            {phase === "recording"
              ? `Listening through your pause · ${(waitMs / 1000).toFixed(1)}s cadence guard active`
              : `Calibrated cadence: ${(waitMs / 1000).toFixed(1)}s pause tolerance`}
          </span>
        </div>
        <p className="svara-cadence-reassurance">
          Take your time. Mid-sentence pauses will not cut you off.
        </p>
      </div>
    </div>
  );
}
