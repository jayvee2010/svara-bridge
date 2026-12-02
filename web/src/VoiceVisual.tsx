import { useEffect, useRef } from "react";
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

const PHASE_RGB: Record<VoiceVisualProps["phase"], {
  outer: readonly [number, number, number];
  inner: readonly [number, number, number];
  accent: readonly [number, number, number];
}> = {
  idle: { outer: [0, 84, 83], inner: [22, 171, 169], accent: [198, 236, 235] },
  starting: { outer: [0, 84, 83], inner: [22, 171, 169], accent: [242, 92, 84] },
  recording: { outer: [242, 92, 84], inner: [22, 171, 169], accent: [0, 84, 83] },
  processing: { outer: [0, 84, 83], inner: [22, 171, 169], accent: [242, 92, 84] },
  playing: { outer: [5, 150, 105], inner: [22, 171, 169], accent: [198, 236, 235] },
  sending: { outer: [0, 84, 83], inner: [22, 171, 169], accent: [242, 92, 84] },
};

export function VoiceVisual({
  active,
  recorder,
  phase,
  waitMs,
  onToggleRecord,
  disabled,
}: VoiceVisualProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const mq = typeof window !== "undefined" ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
    const size = 236;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const drawFrame = (timeSec: number, energy: number) => {
      const cx = size / 2;
      const cy = size / 2;
      const palette = PHASE_RGB[phase];
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      ctx.clearRect(0, 0, size, size);

      // Outer optical lens wash
      const glassGrad = ctx.createRadialGradient(cx - 24, cy - 28, 12, cx, cy, 112);
      if (isDark) {
        glassGrad.addColorStop(0, `rgba(${palette.inner[0]}, ${palette.inner[1]}, ${palette.inner[2]}, 0.24)`);
        glassGrad.addColorStop(0.62, `rgba(${palette.outer[0]}, ${palette.outer[1]}, ${palette.outer[2]}, 0.16)`);
        glassGrad.addColorStop(1, "rgba(15, 35, 35, 0.04)");
      } else {
        glassGrad.addColorStop(0, "rgba(255, 255, 255, 0.92)");
        glassGrad.addColorStop(0.55, `rgba(${palette.accent[0]}, ${palette.accent[1]}, ${palette.accent[2]}, 0.42)`);
        glassGrad.addColorStop(1, `rgba(${palette.inner[0]}, ${palette.inner[1]}, ${palette.inner[2]}, 0.14)`);
      }
      ctx.beginPath();
      ctx.arc(cx, cy, 110, 0, Math.PI * 2);
      ctx.fillStyle = glassGrad;
      ctx.fill();

      // Concentric Polpharma optical lens rings
      const rings = [106, 94, 82];
      rings.forEach((baseR, idx) => {
        const pulse = active || phase === "processing" || phase === "playing"
          ? Math.sin(timeSec * (2.4 + idx * 0.7) + idx) * (2.2 + energy * 5.5)
          : 0;
        ctx.beginPath();
        ctx.arc(cx, cy, baseR + pulse, 0, Math.PI * 2);
        const col = idx === 0 ? palette.outer : palette.inner;
        ctx.strokeStyle = `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${idx === 0 ? 0.52 : 0.26})`;
        ctx.lineWidth = idx === 0 ? 1.6 : 1.1;
        ctx.stroke();
      });

      // Harmonic acoustic waveform ring around the central aperture
      const points = 64;
      const baseWaveR = 88;
      ctx.beginPath();
      for (let i = 0; i <= points; i++) {
        const angle = (i / points) * Math.PI * 2;
        const amp = phase === "recording"
          ? 3.5 + energy * 11
          : phase === "playing" || phase === "processing"
            ? 4.2
            : 1.4;
        const wave =
          Math.sin(angle * 4 + timeSec * 2.6) * amp * 0.65 +
          Math.cos(angle * 7 - timeSec * 1.9) * amp * 0.35;
        const r = baseWaveR + wave;
        const x = cx + Math.cos(angle) * r;
        const y = cy + Math.sin(angle) * r;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.strokeStyle = `rgba(${palette.outer[0]}, ${palette.outer[1]}, ${palette.outer[2]}, ${phase === "idle" ? 0.28 : 0.62})`;
      ctx.lineWidth = 1.5;
      ctx.stroke();

      // Twin optical specular rim highlight arcs
      ctx.beginPath();
      ctx.arc(cx, cy, 102, Math.PI * 1.12, Math.PI * 1.48);
      ctx.strokeStyle = isDark ? "rgba(220, 240, 239, 0.32)" : "rgba(255, 255, 255, 0.85)";
      ctx.lineWidth = 2.2;
      ctx.lineCap = "round";
      ctx.stroke();

      if (phase !== "idle") {
        // Coral optical indicator pip on outer ring
        const pipAngle = timeSec * 1.5 - Math.PI / 2;
        const px = cx + Math.cos(pipAngle) * 106;
        const py = cy + Math.sin(pipAngle) * 106;
        ctx.beginPath();
        ctx.arc(px, py, 3.6, 0, Math.PI * 2);
        ctx.fillStyle = "#F25C54";
        ctx.fill();
      }
    };

    const reduced = mq?.matches ?? false;
    if (reduced) {
      drawFrame(0, 0);
      return;
    }

    let rafId = 0;
    let smoothedEnergy = 0;
    const startMs = performance.now();

    const tick = (now: number) => {
      const targetEnergy = phase === "recording" ? (recorder?.getEnergy() ?? 0.25) : 0;
      smoothedEnergy = smoothedEnergy * 0.8 + targetEnergy * 0.2;
      drawFrame((now - startMs) / 1000, smoothedEnergy);
      // Only animate continuously while active/recording/processing/playing; static optical frame when idle?
      // Smooth slow ambient drift when idle (only when prefers-reduced-motion is NOT reduced).
      rafId = window.requestAnimationFrame(tick);
    };

    rafId = window.requestAnimationFrame(tick);
    const onMotionChange = () => {
      if (mq?.matches) {
        window.cancelAnimationFrame(rafId);
        drawFrame(0, 0);
      }
    };
    mq?.addEventListener?.("change", onMotionChange);

    return () => {
      window.cancelAnimationFrame(rafId);
      mq?.removeEventListener?.("change", onMotionChange);
    };
  }, [active, phase, recorder]);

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
        <canvas
          ref={canvasRef}
          className="svara-visual-canvas"
          aria-hidden="true"
        />
        <span className="svara-visual-core">
          {phase === "recording" ? (
            <IconStop size={24} />
          ) : phase === "playing" ? (
            <IconVolume size={24} />
          ) : (
            <IconMic size={24} />
          )}
          <span className="svara-visual-state">{stateLabels[phase]}</span>
          <span className="svara-visual-sub">
            {phase === "recording" ? "Tap to finish" : "Pause-tolerant capture"}
          </span>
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
