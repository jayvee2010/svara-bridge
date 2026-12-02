import { useEffect, useRef, useState } from "react";
import { ensureStandaloneRoom, invalidateStandaloneRoom, Recorder, transcribe } from "./audio";
import { PlaybackGate } from "./playbackGate";
import { prepareReferences, rememberVoice, renderVoice, voiceHeaders, voiceToken, warmVoiceProfile } from "./personal";
import { api, ApiError } from "./relay";
import { useSwitch } from "./useSwitch";
import { Navigation } from "./Navigation";
import { Footer } from "./Footer";
import { SpotlightCard } from "./SpotlightCard";
import { IconUpload, IconWave } from "./Icons";

import { scenes, wording, type Language as Lang } from "./everyday";
type AudioClip = { id: string; url: string; blob: Blob };

export function VoiceStudio() {
  const scene = scenes.find(item => item.id === new URLSearchParams(location.search).get("scene"));
  const [turns, setTurns] = useState<{ who: string; text: string }[]>([]);
  const [stage, setStage] = useState<"compose" | "speak" | "reply" | "done">("compose");
  const [reply, setReply] = useState("");
  const [token, setToken] = useState(voiceToken);
  const [files, setFiles] = useState<File[]>([]);
  const [consent, setConsent] = useState(false);
  const [text, setText] = useState("");
  const [language, setLanguage] = useState<Lang>(scene ? "en" : "hi");
  const [clip, setClip] = useState<AudioClip | null>(null);
  const [approved, setApproved] = useState(false);
  const [heard, setHeard] = useState(false);
  const [busy, setBusy] = useState("");
  const [notice, setNotice] = useState("");
  const [status, setStatus] = useState<{model: string; phone_destination: string | null; profile_id: string | null}>();
  const [scan, setScan] = useState(false);
  const [recording, setRecording] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const player = useRef<HTMLAudioElement>(null);
  const [gate] = useState(() => new PlaybackGate());
  const capture = useRef<Recorder | null>(null);
  const captureJob = useRef<AbortController | null>(null);
  useSwitch(scan, 2000);
  const locked = !!busy || recording;

  const phrases = scene ? (turns.length ? scene.responses : scene.openings).map(line => wording(line, language)) : language === "hi"
    ? ["कृपया थोड़ा रुकिए।", "मुझे पानी चाहिए।", "मैं कुछ कहना चाहता हूँ।"]
    : ["Please give me a moment.", "I need some water.", "I have something to say."];

  function refresh() {
    void api("/api/voice/status", { headers: token ? voiceHeaders(token) : {} })
      .then(r => r.json())
      .then(setStatus)
      .catch(e => setNotice(e.message));
  }

  useEffect(refresh, [token]);

  useEffect(() => {
    const key = voiceToken();
    if (key) {
      void fetch("/api/voice/profile", { headers: voiceHeaders(key) }).then(response => {
        if (response.status === 401 && voiceToken() === key) {
          rememberVoice("");
          setToken("");
          setNotice("Your previous profile is unavailable. Enroll again to continue.");
        } else if (response.ok) {
          void warmVoiceProfile(key);
        }
      }).catch(() => {});
    }

    function stopCapture() {
      captureJob.current?.abort();
      capture.current?.stop();
      capture.current = null;
      setRecording(false);
    }
    const hide = () => { if (document.hidden) stopCapture(); };
    document.addEventListener("visibilitychange", hide);
    window.addEventListener("pagehide", stopCapture);
    return () => {
      document.removeEventListener("visibilitychange", hide);
      window.removeEventListener("pagehide", stopCapture);
      stopCapture();
      gate.dispose();
    };
  }, []);

  useEffect(() => () => { if (clip) URL.revokeObjectURL(clip.url); }, [clip]);

  function invalidate() {
    setClip(null);
    setApproved(false);
    setHeard(false);
  }

  function edit(value: string) {
    setText(value);
    invalidate();
  }

  async function work(label: string, action: () => Promise<void>) {
    setBusy(label);
    setNotice("");
    try {
      await action();
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Please retry.");
    } finally {
      setBusy("");
    }
  }

  async function enroll() {
    if (!consent) return;
    const wav = await prepareReferences(files);
    const response = await api("/api/voice/profile", {
      method: "POST",
      body: wav,
      headers: { "Content-Type": "audio/wav", "X-Voice-Consent": "own-voice-v1" },
    });
    const value = (await response.json()).token as string;
    rememberVoice(value);
    setToken(value);
    setConsent(false);
    setFiles([]);
    setNotice("Your voice profile is ready. Try a short message and listen to it.");
  }

  async function finish() {
    const recorder = capture.current;
    const job = captureJob.current;
    if (!recorder || !job) return;
    const signal = job.signal;
    capture.current = null;
    setRecording(false);
    await work("Recognising speech…", async () => {
      const audio = await recorder.finish();
      const turn = crypto.randomUUID();
      async function recognise(forceFresh = false) {
        signal.throwIfAborted();
        const creds = await ensureStandaloneRoom(forceFresh);
        return transcribe(creds, turn, 1, audio, signal);
      }
      const result = await recognise(false).catch(error => {
        if (!(error instanceof ApiError) || (error.code !== "room_missing" && error.code !== "room_ended")) throw error;
        invalidateStandaloneRoom();
        return recognise(true);
      });
      job.signal.throwIfAborted();
      if (result.turn_id !== turn || result.revision !== 1 || !result.raw_text.trim()) {
        throw new Error("No usable reply. Type, select a phrase, or record again.");
      }
      edit(result.raw_text);
    });
  }

  async function record() {
    const job = new AbortController();
    player.current?.pause();
    gate.endPlayback();
    captureJob.current = job;
    const recorder = await Recorder.start(() => void finish(), 0, setNotice, job.signal, gate);
    if (job.signal.aborted) {
      recorder.stop();
      return;
    }
    capture.current = recorder;
    setRecording(true);
  }

  function addReply(value: string, example = false) {
    if (!scene || !value.trim()) return;
    setTurns(previous => [...previous, { who: example ? "Example reply" : scene.listener, text: value.trim() }]);
    setReply(""); edit(""); setStage("compose");
  }
  function file() {
    return new File([clip!.blob], "SvaraBridge-personal-AI-voice.wav", { type: "audio/wav" });
  }

  return (
    <>
      <Navigation activeRoute="/voice" />
      <main id="main-content" tabIndex={-1}>
        {/* Clinical Emerald Voice Studio Header */}
        <section className="svara-hero-emerald" style={{ textAlign: "center" }}>
          <div>
            <div className="svara-kicker-row" style={{ justifyContent: "center" }}>
              <span className="font-mono svara-kicker-label">
                YOUR VOICE · YOUR IDENTITY
              </span>
            </div>
            <h1 style={{ color: "var(--ink-on-hero)" }}>{scene?.name ?? "My voice"}</h1>
            <p role="status" style={{ color: "var(--ink-on-hero-muted)", margin: "0 auto", maxWidth: "34rem" }}>
              {busy || notice || scene?.goal || "Consented Chatterbox neural voice laboratory & private preview studio."}
            </p>
            {status && !scene && (
              <div style={{ marginTop: "0.95rem" }}>
                <span
                  className={`svara-badge font-mono ${status.model === "installed" ? "svara-badge-mint" : "svara-badge-sos"}`}
                >
                  {status.model === "installed" ? "CHATTERBOX NEURAL READY" : "MODEL UNAVAILABLE"}
                </span>
              </div>
            )}
          </div>
        </section>

        {scene && <><p>{token ? "Using your personal voice." : "Using the standard voice."} <a href="/voice">Manage my voice</a></p></>}
        {scene && turns.length > 0 && <section aria-label="Conversation"><h2>Conversation</h2>
          <ol className="history">{turns.map((turn, index) => <li key={index}><strong>{turn.who}</strong><p>{turn.text}</p></li>)}</ol>
        </section>}
        {stage === "done" && <section><h2>Conversation finished</h2><a className="button" href="/">Choose another conversation</a></section>}
        {scene && stage === "reply" && <section><h2>{scene.listener}’s turn</h2>
          <label>Reply on this device<textarea value={reply} maxLength={600} onChange={e => setReply(e.target.value)} /></label>
          <div className="actions"><button data-scan disabled={!reply.trim()} onClick={() => addReply(reply)}>Add reply</button>
          {turns.length === 1 && <button data-scan onClick={() => addReply(wording(scene.example, language), true)}>Use an example reply</button>}
          <button data-scan onClick={() => { edit(""); setStage("compose"); }}>Continue without a reply</button>
          <button data-scan onClick={() => setStage("done")}>Finish conversation</button></div>
        </section>}
        {(!scene || token) && status?.model === "unavailable" && (
          <p role="alert">
            The personal voice model is unavailable. <button type="button" onClick={refresh}>Check again</button>
          </p>
        )}

        {!token && !scene ? (
          <SpotlightCard as="section" style={{ textAlign: "left" }}>
            <div className="svara-kicker-row">
              <span className="font-mono svara-kicker-label">CONSENTED VOICE CONDITIONING</span>
            </div>
            <h2>Create a voice profile</h2>
            <p style={{ color: "var(--ink-secondary)", fontSize: "0.92rem", lineHeight: 1.6 }}>
              Choose one to three clear recordings of yourself from before your speech changed. The app samples up to 15 seconds total across the beginnings of your clips.
            </p>

            <div style={{ display: "grid", gap: "1.15rem", margin: "1.15rem 0" }}>
              <label className="svara-dropzone">
                <IconUpload size={22} />
                <span className="svara-dropzone-title">Reference recordings</span>
                <span className="svara-dropzone-sub">
                  Select 1 to 3 WAV, MP3, or M4A clips (up to 15 seconds sampled)
                </span>
                <input
                  type="file"
                  accept="audio/*"
                  multiple
                  disabled={locked}
                  onChange={e => setFiles(Array.from(e.target.files ?? []))}
                  className="sr-only"
                />
              </label>

              {files.length > 0 && (
                <div className="svara-bento-well">
                  <span className="font-mono" style={{ fontSize: "0.75rem", color: "var(--ink-strong)" }}>
                    {files.length} {files.length === 1 ? "recording" : "recordings"} selected: {files.map(f => f.name).join(", ")}
                  </span>
                </div>
              )}

              <label style={{ display: "flex", alignItems: "flex-start", gap: "0.75rem", cursor: "pointer" }}>
                <input
                  type="checkbox"
                  checked={consent}
                  disabled={locked}
                  onChange={e => setConsent(e.target.checked)}
                  style={{ width: "20px", height: "20px", marginTop: "2px" }}
                />
                <span style={{ fontSize: "0.88rem", color: "var(--text-primary)", lineHeight: 1.5 }}>
                  This is my voice. I consent to this server processing the recordings and storing a voice profile so I can generate speech.
                </span>
              </label>
            </div>

            <p style={{ fontSize: "0.82rem", color: "var(--text-muted)", marginBottom: "1.15rem" }}>
              The server discards the uploaded recording after processing. This browser holds the access key. You can delete the profile here anytime.
            </p>

            <button
              data-scan
              className="primary"
              disabled={locked || !consent || files.length < 1 || files.length > 3 || status?.model !== "installed"}
              onClick={() => void work("Learning your voice…", enroll)}
            >
              Create my voice
            </button>
          </SpotlightCard>
        ) : (
          <>
            {!scene && (
              <div className="svara-mint-band" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "0.75rem" }}>
                <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
                  <span className="svara-brand-mark" aria-hidden="true">
                    <IconWave size={20} />
                  </span>
                  <div>
                    <strong style={{ display: "block", color: "var(--ink-strong)" }}>Personal Voice Identity Enrolled</strong>
                    <span className="font-mono" style={{ fontSize: "0.75rem", color: "var(--ink-secondary)" }}>
                      VERIFIED VOICE · 24KHZ MONO
                    </span>
                  </div>
                </div>
                <span className="svara-badge svara-badge-mint font-mono">ACTIVE</span>
              </div>
            )}

            {/* Compose Deck */}
            {stage === "compose" && <SpotlightCard as="section" bracket bento>
              <h2>Compose a message</h2>

              <div style={{ display: "grid", gap: "1rem" }}>
                <div className="svara-bento-well" style={{ display: "grid", gap: "1rem", padding: "1rem" }}>
                  <label>
                    Spoken language
                    <select disabled={locked} value={language} onChange={e => { setLanguage(e.target.value as Lang); invalidate(); }}>
                      <option value="hi">Hindi</option>
                      <option value="en">English</option>
                    </select>
                  </label>

                  <label>
                    What would you like to say?
                    <textarea
                      value={text}
                      maxLength={600}
                      disabled={locked}
                      onChange={e => edit(e.target.value)}
                      placeholder={language === "hi" ? "यहाँ लिखें या बोलें…" : "Type or speak here…"}
                    />
                  </label>
                </div>

                <div className="svara-bento-well" style={{ padding: "0.9rem 1rem" }}>
                  <span style={{ fontSize: "0.85rem", fontWeight: 600, color: "var(--text-secondary)", display: "block", marginBottom: "0.5rem" }}>
                    Quick phrases
                  </span>
                  <div className="actions" style={{ margin: 0 }}>
                    {phrases.map(phrase => (
                      <button data-scan key={phrase} disabled={locked} onClick={() => edit(phrase)}>
                        {phrase}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="actions" style={{ marginTop: "0.25rem" }}>
                  {recording ? (
                    <button className="primary" data-scan onClick={() => void finish()}>
                      Finish speaking
                    </button>
                  ) : (
                    <button data-scan disabled={locked} onClick={() => void work("Opening microphone…", record)}>
                      Dictate in Hindi or Hinglish
                    </button>
                  )}
                  <button
                    data-scan
                    className="primary"
                    disabled={locked || !text.trim() || (!!token && status?.model !== "installed")}
                    onClick={() => void work("Generating your speech…", async () => {
                      invalidate();
                      if (!token) {
                        async function standardAudio(forceFresh = false) {
                          const creds = await ensureStandaloneRoom(forceFresh);
                          return api(`/api/speech?room_id=${creds.room_id}`, {method: "POST",
                            headers: voiceHeaders(creds.token), body: JSON.stringify({text: text.trim(), language})});
                        }
                        const response = await standardAudio(false).catch(error => {
                          if (!(error instanceof ApiError) || (error.code !== "room_missing" && error.code !== "room_ended")) throw error;
                          invalidateStandaloneRoom();
                          return standardAudio(true);
                        });
                        const blob = await response.blob();
                        setClip({ id: crypto.randomUUID(), blob, url: URL.createObjectURL(blob) });
                        return;
                      }
                      const id = await renderVoice(token, text.trim(), language);
                      const blob = await (await api(`/api/voice/renders/${id}`, { headers: voiceHeaders(token) })).blob();
                      setClip({ id, blob, url: URL.createObjectURL(blob) });
                    })}
                  >
                    Generate private preview
                  </button>
                </div>
              </div>
            </SpotlightCard>}

            {/* Audio Synthesis & Review Deck */}
            {clip && (
              <SpotlightCard as="section" className="review" bracket shineBorder bento>
                <h2>{approved ? "Approved audio" : "Review generated speech"}</h2>
                <p className="sentence">{text}</p>

                <div style={{ margin: "0.75rem 0" }}>
                  <audio
                    key={clip.id}
                    ref={player}
                    controls
                    controlsList="nodownload"
                    src={clip.url}
                    onPlay={() => gate.beginPlayback()}
                    onPause={() => gate.endPlayback()}
                    onError={() => {
                      gate.endPlayback();
                      setNotice("Playback failed. Generate a new preview to retry.");
                      setStage("compose");
                    }}
                    onEnded={() => {
                      gate.endPlayback();
                      setHeard(true);
                      if (scene && stage === "speak") {
                        setTurns(previous => [...previous, { who: "You", text: text.trim() }]);
                        invalidate();
                        setText("");
                        setStage("reply");
                      }
                    }}
                  />
                </div>
                <div className="actions">
                  <button data-scan disabled={locked || stage === "speak"} onClick={() => {
                    if (approved && scene) setStage("speak");
                    void player.current?.play().catch(error => {
                      setStage("compose");
                      setNotice(error.message);
                    });
                  }}>{approved ? "Speak aloud" : "Play private preview"}</button>
                  {stage === "speak" && <button data-scan onClick={() => {
                    if (player.current) {
                      player.current.pause();
                      player.current.currentTime = 0;
                    }
                    setStage("compose");
                  }}>Stop speaking</button>}
                  {!approved && (
                    <button
                      data-scan
                      className="primary"
                      disabled={locked || !heard}
                      onClick={() => void work("Approving…", async () => {
                        if (token) await api(`/api/voice/renders/${clip.id}/approve`, { method: "POST", headers: voiceHeaders(token) });
                        setApproved(true);
                      })}
                    >
                      Approve this audio
                    </button>
                  )}
                </div>

                <p style={{ fontSize: "0.84rem", color: "var(--text-muted)", marginTop: "0.5rem" }}>
                  Listen for the intended words and a voice you recognise.
                </p>

                {approved && !!token && (
                  <div className="actions" style={{ marginTop: "1rem", borderTop: "1px solid var(--border-subtle)", paddingTop: "1rem" }}>
                    <a className="button" href={clip.url} download="SvaraBridge-personal-AI-voice.wav">
                      Download voice message
                    </a>
                    {navigator.canShare?.({ files: [file()] }) && (
                      <button data-scan disabled={locked} onClick={() => void work("Sharing…", async () => {
                        await navigator.share({ files: [file()], title: "My AI-generated voice message" });
                      })}>
                        Share voice message
                      </button>
                    )}
                    {status?.phone_destination ? (
                      <button data-scan disabled={locked} onClick={() => void work("Requesting call…", async () => {
                        const response = await api(`/api/voice/renders/${clip.id}/call`, { method: "POST", headers: voiceHeaders(token) });
                        setNotice("Call status: " + (await response.json()).status);
                      })}>
                        Call {status.phone_destination} and play message
                      </button>
                    ) : (
                      <p style={{ fontSize: "0.82rem", color: "var(--text-muted)" }}>
                        Phone delivery needs a configured calling account and destination.
                      </p>
                    )}
                  </div>
                )}
              </SpotlightCard>
            )}

            {/* Profile Security & Management */}
            {!scene && <section className="svara-lab-bracket">
              <h2>Voice profile</h2>
              {status?.profile_id && (
                <details className="svara-bento-well" style={{ marginBottom: "1rem" }}>
                  <summary style={{ cursor: "pointer", fontWeight: 600, color: "var(--text-secondary)" }}>Phone setup identifier</summary>
                  <code className="font-mono" style={{ display: "block", marginTop: "0.5rem", wordBreak: "break-all", color: "var(--text-strong)" }}>
                    {status.profile_id}
                  </code>
                </details>
              )}

              {deleting ? (
                <div style={{ background: "var(--status-error-bg)", border: "1px solid var(--status-error-border)", borderRadius: "16px", padding: "1.25rem" }}>
                  <p style={{ color: "var(--status-error)", fontWeight: 600, margin: "0 0 1rem" }}>
                    Delete the stored voice features and invalidate hosted clips? Files already shared may be retained by recipients.
                  </p>
                  <div className="actions">
                    <button
                      className="btn-danger"
                      disabled={locked}
                      onClick={() => void work("Deleting…", async () => {
                        await api("/api/voice/profile", { method: "DELETE", headers: voiceHeaders(token) });
                        rememberVoice("");
                        setToken("");
                        invalidate();
                        setText("");
                        setDeleting(false);
                        setNotice("Voice profile deleted.");
                      })}
                    >
                      Delete my voice profile
                    </button>
                    <button disabled={locked} onClick={() => setDeleting(false)}>
                      Keep profile
                    </button>
                  </div>
                </div>
              ) : (
                <button disabled={locked} onClick={() => setDeleting(true)}>
                  Remove profile
                </button>
              )}
            </section>}
          </>
        )}

        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.75rem", flexWrap: "wrap", marginTop: "0.5rem" }}>
          <button data-scan aria-pressed={scan} onClick={() => setScan(!scan)}>
            {scan ? "Pause scanning" : "Start switch scanning"}
          </button>
          <a className="button" href="/patient">
            Clinic call
          </a>
        </div>
      </main>
      <Footer />
    </>
  );
}
