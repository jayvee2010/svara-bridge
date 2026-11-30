<div align="center">

<a href="#-svarabridge"><img src="assets/readme/hero_banner.svg" alt="SvaraBridge — Adaptive Hindi and Neural Voice Relay" width="100%" /></a>

<br/>

[![Version](https://img.shields.io/badge/Release-v2.0--Product-00A884?style=for-the-badge&logo=rocket&logoColor=white)](https://github.com/jayvee2010/svara-bridge)
[![React](https://img.shields.io/badge/React-19.1-0E768C?style=for-the-badge&logo=react&logoColor=white)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.8-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![whisper.cpp](https://img.shields.io/badge/whisper.cpp-v1.7.6-6366F1?style=for-the-badge&logo=openai&logoColor=white)](https://github.com/ggerganov/whisper.cpp)
[![Chatterbox](https://img.shields.io/badge/Chatterbox-ONNX--CPU-F59E0B?style=for-the-badge&logo=soundcharts&logoColor=white)](https://github.com/jayvee2010/svara-bridge)
[![Tests Passing](https://img.shields.io/badge/Tests-100%25%20Passing-10B981?style=for-the-badge&logo=checkmarx&logoColor=white)](https://github.com/jayvee2010/svara-bridge)

<br/>

### YOUR VOICE. YOUR WORDS. YOUR WAY.

**A communication companion for people with speech differences — designed to make everyday conversations independent, expressive, and dignified.**

<br/>

[✳ THE HUMAN PROBLEM](#-the-human-problem) &nbsp;·&nbsp;
[◎ THE EXPERIENCE](#-the-complete-experience) &nbsp;·&nbsp;
[↔ TWO-WAY EXCHANGE](#-two-way-conversation-walkthrough) &nbsp;·&nbsp;
[🗺 PRODUCT MAP](#-application-map) &nbsp;·&nbsp;
[⌘ ARCHITECTURE](#-architecture--engineering-deep-dives) &nbsp;·&nbsp;
[♡ ACCESSIBILITY](#-accessibility-and-autonomy) &nbsp;·&nbsp;
[↗ RUN LOCALLY](#-run-locally) &nbsp;·&nbsp;
[🧪 TESTS](#-testing--verification) &nbsp;·&nbsp;
[⚖️ HONESTY](#-privacy-limitations--engineering-honesty) &nbsp;·&nbsp;
[👥 TEAM](#-team--closing)

</div>

---

<div align="center">

### SOMEWHERE, A CONVERSATION IS WAITING TO HAPPEN.

</div>

Imagine knowing exactly what you want to say.

You have the thought. You know the words. You feel the urgency.

You open your mouth — but the words come out slowly. An involuntary pause hangs in the air for two seconds. Before you can reach the third word, an automated voice assistant chimes out: *"Sorry, I didn't catch that."*

A receptionist looks away to answer another phone. A doctor gently assumes you are confused and begins speaking to your caregiver instead. An auto driver at the bazaar grows impatient while you struggle to articulate your destination. Something as ordinary as asking for a glass of water at 2:00 AM becomes an exhausting physical battle.

The barrier is not that people with dysarthria, cerebral palsy, stroke recovery, or severe stutters have nothing to say.

**The barrier is technology that assumes speech must be fast, continuous, and clear.**

SvaraBridge was built to challenge that assumption.

```
Conventional Systems:  [ Speak Fast ] ──( 0.8s Pause )──> [ CUTOFF & FAILURE ]
SvaraBridge:           [ Speak at Your Pace ] ──( 3.0s Calibrated Guard )──> [ Private Staging ] ──> [ Authorize ] ──> [ Neural Voice Delivery ]
```

---

## ✳ The Human Problem

Conventional voice assistants and speech recognizers were trained on fluent, rapid, continuous acoustic data. For millions of adults recovering from strokes, living with neurodegenerative conditions, or managing atypical articulation, this creates an invisible wall:

| Everyday Friction Point | How Conventional Tech Fails | How SvaraBridge Responds |
|:---|:---|:---|
| **Intra-Sentence Pauses** | Hardcoded 700–900 ms silence timeouts cut the speaker off mid-thought. | **Silero VAD + Personal Cadence Calibration** measures internal pause gaps and provides a 2.5–4.0s protective silence guard. |
| **Atypical Articulation** | Rigid vocabularies misrecognize clinician names, family members, and Hindi phrases. | **Personal Phonetic Lexicon** folds Devanagari and Latin phonetic skeletons with bounded edit-distance matching. |
| **Premature / Stale Commits** | Voice interfaces immediately blast raw transcripts aloud, broadcasting mistakes. | **Private Staging & Hindi Audio Readback** ensures no sound is delivered to the peer until explicitly approved. |
| **Loss of Vocal Identity** | Generic robotic voices strip away personal expression, age, and accent. | **Consented Chatterbox Neural Voice Studio** synthesizes speech conditioned on the speaker's own authentic voice. |
| **Caregiver Dependency** | The user is forced to have a family member make calls and answer questions for them. | **Independent Two-Way Relay & Daily Decks** gives the patient complete sovereign control over interactions. |

---

## ◎ The Complete Experience

SvaraBridge is not a disconnected assortment of prototype screens. It is an **integrated communication ecosystem** designed to accompany an individual throughout an entire day.

<div align="center">
  <img src="assets/readme/communication_journey.svg" alt="SvaraBridge Communication Journey" width="100%" />
</div>

<br/>

<details open>
<summary><strong>01 · INSTANT RAPID DOCK — Immediate Micro-Reactions</strong></summary>

In fast-moving human conversations, waiting five seconds for an AI pipeline to transcribe a simple confirmation is unacceptable. SvaraBridge embeds a persistent, zero-latency conversational dock at the top of the interface:

- **1-Tap Spoken Responses:** Instant, high-contrast pills for `✓ हाँ` (Yes), `✕ नहीं` (No), `⏳ रुकिए` (Wait), `🙏 धन्यवाद` (Thank you), and `🔁 दोहराइए` (Please repeat).
- **Sub-Second Audio:** Synthesizes local audio immediately via the browser Web Speech API without network latency.
- **Switch Accessible:** Every tile is keyboard-focusable and wired to the single-switch scan loop.

</details>

<details open>
<summary><strong>02 · PAUSE-AWARE CAPTURE & CALIBRATION — Never Rushed</strong></summary>

People do not speak like metronomes. SvaraBridge protects the speaker's natural rhythm:

- **Browser-Side Silero VAD (v5 ONNX):** Evaluates speech activity in 512-sample frames at 16 kHz directly on the client.
- **3-Phrase Cadence Calibration (`/profile`):** Measures internal silence gaps bounded by sustained vocalizations across three sample phrases. It calculates $1.8 \times \text{median gap}$, safely clamped to a 2.5–4.0s window.
- **Manual Finish Override:** If environmental noise prevents automatic endpointing, the user or caregiver can tap **Finish recording** at any time.
- **Laboratory Endpoint Trace (`/lab`):** Inspect and compare the exact same speech recording across 800 ms, 3,000 ms, and personal calibrated waits.

</details>

<details open>
<summary><strong>03 · PRIVATE STAGING & DISFLUENCY REPAIR — Human in the Loop</strong></summary>

A misrecognized medication or appointment time can have serious consequences. SvaraBridge enforces a strict architectural boundary: **zero automatic sends**.

- **Private Hindi Audio Readback:** Listen to the generated Hindi speech privately through local eSpeak-NG before authorizing delivery.
- **Non-Typing Token Picker:** If a clinician's name or word is misheard, tap the candidate word to open a contextual non-typing token picker with 1-tap Undo.
- **Scoped Personal Lexicon:** Maps atypical phonetic pronunciations (e.g., *"dak-tar sar-ma"* $\rightarrow$ *"Dr. Sharma"*) without typing.
- **Spoken Gate Hands-Free Approval:** Patients who cannot use their hands can speak `"हाँ भेज दो"` or `"भेज दीजिए"`. SvaraBridge's **PlaybackGate** hard-mutes microphone input during TTS readback and applies a 300 ms acoustic echo tail guard to prevent self-triggering.

</details>

<details open>
<summary><strong>04 · SITUATION DECKS & 2-TAP PAIN COMPOSER — Everyday Independence</strong></summary>

Real life happens outside of clinics. The **Daily Decks (`/decks`)** provide instant, categorized communication for daily friction points:

<div align="center">
  <img src="assets/readme/pain_symptom_scale.svg" alt="2-Tap Symptom and Pain Composer" width="100%" />
</div>

- **Home & Essentials:** Water, hunger, temperature, medication, washroom assistance.
- **Transit & Bazaar:** Auto/cab directions, roadside shopping, UPI payments, requesting exact change.
- **Caregiver & Family:** Repositioning, fatigue, asking for quiet, request to hold a phone.
- **2-Tap Medical Pain Composer:** Select body site (Chest, Head, Stomach, Throat, Back, Joints) + Severity (1–5) to instantly produce fluent Hindi medical phrases with 1-tap speech and clipboard copy.

</details>

<details open>
<summary><strong>05 · NIGHTSTAND SOS MODE — Bedside Safety & Room Chime</strong></summary>

Emergencies often happen at night when caregivers are in another room and typing is impossible:

- **Ultra-High Contrast Night Mode (`/sos`):** Glare-free obsidian canvas with a prominent digital clock designed for bedside stands.
- **WebAudio Acoustic Room Chime:** Generates an alternating 880 Hz / 660 Hz penetrating acoustic chime via the browser `AudioContext` that alerts caregivers across the house.
- **Instant Urgent Distress Tiles:** 1-tap spoken Hindi alerts for severe pain, breathing difficulty, falls, and urgent bathroom assistance.

</details>

<details open>
<summary><strong>06 · NEURAL VOICE STUDIO — Preserving Vocal Identity</strong></summary>

Loss of speech should not mean losing your vocal identity:

- **Consented Enrolment (`/voice`):** Upload 1–3 short reference recordings (3–15 seconds, 24 kHz mono PCM) with explicit informed consent.
- **Chatterbox Multilingual ONNX:** Extracts 4 speaker conditioning feature arrays on CPU. The raw reference audio is deleted immediately after encoding.
- **Private Preview & Export:** Test Hindi and English synthesis, approve clips, download standalone 24 kHz WAVs, or attach the reviewed clip directly to a clinic turn.
- **Profile Revocation:** One-click profile deletion permanently wipes conditioning arrays from the server and revokes all active render keys.

</details>

---

## ↔ Two-Way Conversation Walkthrough

SvaraBridge is not a one-way dictation tool. It facilitates a **synchronized, two-party conversation** between a patient and an external communication partner (e.g., clinic receptionist, pharmacist, doctor).

```
   [ PATIENT SIDE (/patient) ]                           [ CLINIC DESK (/desk) ]
                │                                                    │
    1. Creates Room & Single-Use Invite ────────────────────────────>│  (Joins via /desk#room=...&invite=...)
                │                                                    │
                │<────────────────── 2. Desk Proposes Slot ──────────│  "Friday at 5:00 PM"
                │                    (Friday 17:00 IST)              │
    3. Patient Speaks Atypical Input            │                    │
       "Paanch baje nahi. Monday ko..."         │                    │
                │                               │                    │
    4. Private Staging & Review                 │                    │
       • Reversible Doctor Alias                │                    │
       • Clarifies "Monday 4:00 PM"             │                    │
       • Listens to Private Readback            │                    │
                │                               │                    │
    5. Patient Explicitly Approves ─────────────┼───────────────────>│  6. Desk Receives Counteroffer
       (Committed via WS Relay)                 │                       • Plays Exact Patient WAV
                │                               │                       • Status: DELIVERED ──> PLAYED
                │<────────────────── 7. Desk Confirms Offer ─────────│
                │                                                    │
    8. Mutual Two-Party Confirmed!              │                    │
```

### Visual Walkthrough of Key Screens

<table width="100%">
<tr>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1440_patient.png"><img src="assets/readme/screenshots/desktop1440_patient.png" alt="Patient Portal" width="100%" /></a>
<br/>
<sub><b>Figure 1:</b> Patient Portal — Calibrated acoustic sphere, quick dock & switch controls.</sub>
</td>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1280_private_review.png"><img src="assets/readme/screenshots/desktop1280_private_review.png" alt="Private Review" width="100%" /></a>
<br/>
<sub><b>Figure 2:</b> Private Staging & Review — Readback, disfluency repair, and approval gate.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1440_decks.png"><img src="assets/readme/screenshots/desktop1440_decks.png" alt="Daily Decks" width="100%" /></a>
<br/>
<sub><b>Figure 3:</b> Daily Situation Decks — Transit, bazaar, home, and 2-tap pain composer.</sub>
</td>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1440_sos.png"><img src="assets/readme/screenshots/desktop1440_sos.png" alt="Nightstand SOS" width="100%" /></a>
<br/>
<sub><b>Figure 4:</b> Nightstand SOS — High-contrast bedside mode & WebAudio acoustic chime.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1440_voice.png"><img src="assets/readme/screenshots/desktop1440_voice.png" alt="Voice Studio" width="100%" /></a>
<br/>
<sub><b>Figure 5:</b> Personal Voice Studio — Consented Chatterbox neural voice synthesis.</sub>
</td>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1440_desk.png"><img src="assets/readme/screenshots/desktop1440_desk.png" alt="Clinic Desk" width="100%" /></a>
<br/>
<sub><b>Figure 6:</b> Clinic Desk — Receptionist interface with offer negotiation & receipt tracking.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1440_profile.png"><img src="assets/readme/screenshots/desktop1440_profile.png" alt="Profile" width="100%" /></a>
<br/>
<sub><b>Figure 7:</b> Adaptive Profile — Cadence telemetry, pause adjustment & phonetic lexicon.</sub>
</td>
<td width="50%" align="center">
<a href="assets/readme/screenshots/desktop1440_lab.png"><img src="assets/readme/screenshots/desktop1440_lab.png" alt="Test Lab" width="100%" /></a>
<br/>
<sub><b>Figure 8:</b> Speech Endpointing Lab — Trace comparison between 800 ms and 3,000 ms.</sub>
</td>
</tr>
</table>

---

## 🗺 Application Map

| Destination | Route | Verified Primary Function | Primary User |
|:---|:---|:---|:---|
| **Live Talk** | `/patient` | Main communication environment, microphone capture, instant conversational dock, private Hindi staging, and clinic appointment calls. | Primary Speaker |
| **Situation Decks** | `/decks` | Categorized everyday Hindi phrase decks for Home, Transit, Bazaar, and Caregivers, plus the 2-tap Pain & Symptom visualizer. | Primary Speaker |
| **Saved Phrases** | `/phrases` | Personal library of custom communication phrases with search, categories, favorites, and 1-tap Web Speech playback. | Primary Speaker |
| **My Voice** | `/voice` | Consented voice enrolment, Chatterbox neural feature conditioning, private preview, English/Hindi WAV generation, and profile revocation. | Primary Speaker |
| **Nightstand SOS** | `/sos` | Glare-free dark bedside view with digital clock, urgent distress tiles, and a loud 880 Hz / 660 Hz WebAudio caregiver room buzzer. | Primary Speaker |
| **Profile & Lexicon**| `/profile` | Speech cadence adjustment, 3-phrase pause calibration, personal phonetic alias lexicon (Dr. Deshmukh), and privacy controls. | Patient / Caregiver |
| **Clinic Desk** | `/desk` | Separate interface for receptionist, doctor, or communication partner to propose slots, play reviewed WAVs, and confirm appointments. | Partner / Reception |
| **Test Lab** | `/lab` | Speech endpointing benchmark comparing Silero frame cutoffs at 800 ms vs 3,000 ms against the identical synthetic audio fixture. | Engineer / Judge |
| **Health Check** | `/api/health`| Operational readiness API reporting app status, Whisper ASR model, TTS engine, queue depth, and LLM fallback state. | Monitoring / System |

---

## ⌘ Architecture & Engineering Deep Dives

SvaraBridge connects a high-performance modern web client to a lightweight, keyless CPU-first containerized backend.

<div align="center">
  <img src="assets/readme/architecture_overview.svg" alt="SvaraBridge System Architecture" width="100%" />
</div>

<br/>

### Core Technology Stack

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            SVARABRIDGE STACK                                │
├───────────────────┬─────────────────────────────────────────────────────────┤
│ Frontend          │ React 19.1 · TypeScript 5.8 · Vite 6.4                  │
│ Client Audio      │ AudioWorklet (16 kHz PCM) · Silero VAD v5 (ONNX Web)    │
│ Audio Guard       │ PlaybackGate (Acoustic Echo Muting + 300 ms Tail Guard) │
│ Backend Engine    │ Python 3.12 · FastAPI 0.141 · Uvicorn                   │
│ Speech Recognition│ whisper.cpp v1.7.6 CPU (Multilingual base/small)       │
│ Neural Voice      │ Chatterbox Multilingual ONNX (1.5 GiB CPU weights)     │
│ Speech Synthesis  │ eSpeak NG Hindi TTS (Ultra-low latency fallback)       │
│ Realtime Relay    │ WebSockets · Monotonic Sequence Replay (turn_seq)       │
│ PSTN Adapter      │ Optional Outbound Twilio Voice Playback                 │
│ Containerization  │ Docker Compose (3 Services: app, asr, voice-model)      │
└───────────────────┴─────────────────────────────────────────────────────────┘
```

<br/>

<details>
<summary><strong>⌘ DEEP DIVE 1 · Pause-Aware Speech Capture & VAD Gate</strong></summary>

Standard browsers provide `MediaRecorder`, which yields variable WebM/Opus packets that make precision endpointing impossible. SvaraBridge implements a dedicated pipeline:

1. **AudioWorklet (`web/src/capture.worklet.js`):** Downmixes and streams raw single-channel Float32 audio directly from the microphone at 16,000 Hz.
2. **Silero VAD v5 ONNX Web (`web/src/vad.ts`):** Processes 512-sample frames ($32\text{ ms}$) through WebAssembly. It detects speech onset within $150\text{ ms}$ and pre-rolls roughly $300\text{ ms}$ of audio before vocalization began.
3. **Adaptive Cadence Guard:** While standard VAD ends turns after $700\text{--}900\text{ ms}$ of silence, SvaraBridge holds the recording open for the user's calibrated wait (default $3,000\text{ ms}$).
4. **WAV Encoding (`web/src/audio.ts`):** Converts the segmented PCM buffer into a signed 16-bit mono WAV payload, capped at 30 seconds to prevent runaway memory allocation.

</details>

<details>
<summary><strong>⌘ DEEP DIVE 2 · Bounded Whisper ASR Queue & Backpressure</strong></summary>

Running neural speech models locally on CPU requires strict concurrency management. SvaraBridge's `api/speech.py` implements:

- **Single CPU Semaphore:** Exactly one Whisper transcription job runs at a time to prevent CPU thrashing and thermal throttling.
- **Async Priority Queue (`SVARA_ASR_QUEUE_MAX = 3`):** Incoming requests are queued with FIFO semantics. If the queue exceeds capacity, the API returns `HTTP 429` (`asr_busy`) with clear client retry headers rather than dropping the connection.
- **Client Cancellation Handling:** If a patient cancels their draft or leaves the page, the waiting queue slot is released immediately without leaking processing capacity.
- **Telemetry Ingestion:** Every transcription response carries `queue_ms` and `processing_ms` headers to allow real-time monitoring on the frontend `TelemetryBar`.

</details>

<details>
<summary><strong>⌘ DEEP DIVE 3 · PlaybackGate & Acoustic Echo Suppression</strong></summary>

In hands-free mode, using speech recognition while the device speaker is playing audio creates acoustic feedback: the microphone hears the app's own TTS and hallucinates a turn.

- **Hard Mutex State Machine (`web/src/playbackGate.ts`):** The moment `playback.speak()` begins, `PlaybackGate` transitions to `MUTED` and instructs the `AudioWorklet` to discard incoming frames.
- **300 ms Tail Guard:** Acoustic reflections bounce off walls after a speaker stops. `PlaybackGate` enforces an extra 300 ms suppression window after audio finishes before disarming the microphone.
- **Spoken Gate Verification:** Commands like `"हाँ भेज दो"` are validated against the gate timestamp. Any audio containing frames captured during the muted or tail window is rejected.

</details>

<details>
<summary><strong>⌘ DEEP DIVE 4 · Monotonic WebSocket Relay & Reconnect Replay</strong></summary>

Mobile networks drop connections frequently. SvaraBridge ensures conversational state is never lost:

- **Monotonic Event Sequencing (`api/protocol.py`):** Every committed message, offer, refusal, and receipt is assigned a strictly increasing integer sequence ID (`turn_seq`).
- **Resumption Handshake (`WS /api/relay`):** On reconnect, the client passes `last_turn_id` and `after=<seq>`. The server automatically replays any missed events in order before accepting new input.
- **Idempotency Guarantees:** Replaying events already seen by the client is deduplicated by event UUID in `web/src/relay.ts`, ensuring zero duplicated speech turns or phantom offers.

</details>

<details>
<summary><strong>⌘ DEEP DIVE 5 · Consented Chatterbox Neural Voice Architecture</strong></summary>

The personal voice pipeline balances speaker fidelity with strict privacy:

- **4-Array Conditioning Data:** The server analyzes the uploaded 24 kHz reference WAV and extracts 4 dimensional feature matrices representing vocal tract geometry and pitch contours.
- **Ephemerality of Raw Audio:** The uploaded reference waveform is discarded from disk immediately after conditioning features are stored.
- **Access Key Authorization:** Synthesis and deletion require the random 64-character bearer token generated by the enrolling browser and stored in `localStorage`. The server never exposes the voice profile publicly.
- **LRU Pre-Warmed Memory Cache (`api/personal.py`):** Active profiles are cached in RAM to reduce subsequent inference latency by ~35%.

</details>

---

## ♡ Accessibility and Autonomy

Accessibility is not a compliance audit checkbox. It is the fundamental architecture of SvaraBridge.

<table width="100%">
<tr>
<td width="33%" align="center">
<h3>⏱ ZERO TIME PRESSURE</h3>
<p>No countdown timers, no rush. Calibrated pause guards protect speech from being cut off. Manual finish ensures the user controls turn completion.</p>
</td>
<td width="33%" align="center">
<h3>🛡 AUTONOMY &amp; CONTROL</h3>
<p>Caregivers can assist with setup, but only the patient can approve and deliver an outgoing message. Private staging prevents misspoken words from leaking.</p>
</td>
<td width="33%" align="center">
<h3>⌨ SINGLE-SWITCH SCAN</h3>
<p>Full keyboard and single-switch support. Built-in scan loop with Spacebar selection, adjustable scanning speed, and clear high-contrast focus rings.</p>
</td>
</tr>
</table>

- **Non-Typing Vocabulary Selection:** For users with motor impairments who cannot use an on-screen keyboard, names and slots can be selected with single taps.
- **WCAG AAA Contrast & Typography:** Clear, legible type hierarchy using *Plus Jakarta Sans* and *Space Mono* on a low-strain obsidian background (`#060C12`).
- **Target Touch Dimensions:** Minimum $48 \times 48\text{ px}$ interactive touch targets across mobile viewports, tested down to $320\text{ px}$ width without horizontal scroll.

---

## ↗ Run Locally

SvaraBridge runs out of the box using **Docker Compose**. No cloud accounts, paid API keys, or GPU hardware are required.

### Prerequisites

- **Docker Desktop** (macOS, Linux, or Windows with WSL2)
- **4 GB RAM** allocated to Docker
- **2.5 GB Disk Space** (for container images and speech model weights)

### 1. Clone & Start

```bash
# Clone the repository
git clone https://github.com/jayvee2010/svara-bridge.git
cd svara-bridge

# Start the full stack (App, whisper.cpp ASR, and Voice provisioner)
docker compose up --build
```

### 2. Access the Application

Once startup completes, open your browser:

| Interface | URL | What to Test |
|:---|:---|:---|
| **Patient Experience** | **[`http://localhost:8080/patient`](http://localhost:8080/patient)** | Live talk, quick dock, speech recording & review |
| **Situation Decks** | **[`http://localhost:8080/decks`](http://localhost:8080/decks)** | Daily phrases, transit, bazaar, and pain visualizer |
| **Nightstand SOS** | **[`http://localhost:8080/sos`](http://localhost:8080/sos)** | Bedside digital clock, distress tiles & room buzzer |
| **Personal Voice** | **[`http://localhost:8080/voice`](http://localhost:8080/voice)** | Consented voice enrolment and neural speech preview |
| **Clinic Reception** | **[`http://localhost:8080/desk`](http://localhost:8080/desk)** | Communication partner interface for appointments |
| **Speech Lab** | **[`http://localhost:8080/lab`](http://localhost:8080/lab)** | Silero VAD pause cutoff benchmark comparisons |
| **Health API** | **[`http://localhost:8080/api/health`](http://localhost:8080/api/health)** | Live operational readiness JSON |

> **Note on Initial Startup:**
> On first launch, the `voice-model` container downloads and verifies the SHA-256 pinned Chatterbox neural assets (~1.5 GiB), and `asr` provisions the multilingual Whisper model (~142 MiB). Subsequent boots start in under 3 seconds.

---

## 🧪 Testing & Verification

SvaraBridge is accompanied by an extensive, multi-layered test suite covering unit logic, protocol contracts, and end-to-end browser interactions via Playwright Chromium.

### 1. Backend Contracts & Unit Tests

```bash
# Activate your Python virtual environment and run the test suite
python -m unittest discover -s tests -v
```

*Verifies:* Role isolation, single-use invite reuse, offer replacement, mutual confirmation, retry/replay idempotency, audio WAV validation, bounded ASR queues, and profile encryption/revocation contracts.

### 2. Frontend Unit Tests & Build

```bash
# Execute frontend unit tests
node --experimental-strip-types --test web/tests/*.test.mjs

# Verify production Vite asset bundling and TypeScript types
npm --prefix web run build
```

*Verifies:* Endpoint timing, pause calibration mathematics, local storage resilience, Devanagari/Latin phonetic skeleton alignment, PlaybackGate echo suppression, and monotonic room reduction.

### 3. Automated End-to-End Browser Tests

```bash
# Install browser test requirements
pip install -r requirements-browser.txt
playwright install chromium

# 1. Automatic Audio Capture & Mic Release
python tests/browser_capture.py

# 2. 3-Phrase Cadence Calibration Bench
python tests/browser_calibration.py

# 3. Private Staging, Disfluency Repair & AM/PM Disambiguation
python tests/browser_review.py

# 4. Two-Client Exchange (Patient <-> Desk Negotiation)
python tests/browser_exchange.py

# 5. Neural Voice Enrolment, Byte-Identical Delivery & Deletion
python tests/browser_voice.py

# 6. Comprehensive 9-Route / 4-Viewport UI & Overflow Audit
python tests/browser_polpharma_audit.py
```

---

## ⚖️ Privacy, Limitations & Engineering Honesty

We believe in radical engineering honesty. SvaraBridge is an advanced technology prototype designed for research, hackathon evaluation, and pilot studies:

- **Not a Certified Medical Device:** SvaraBridge is not FDA or CE certified as a clinical medical device or emergency call dispatch system.
- **Ephemeral Room State:** Temporary patient-clinic communication rooms are held in memory. Inactive rooms expire after 30 minutes, and all rooms are cleared when the server restarts.
- **Local CPU ASR Accuracy:** While Whisper multilingual base achieves high accuracy on standard vocabulary, severe dysarthria and atypical pronunciations can still produce transcription errors. This is why the **Private Review & Approval Gate** is non-negotiable.
- **Voice Synthesis Scope:** The Chatterbox neural engine provides speaker-conditioned voice synthesis; it does not claim to restore pre-impairment vocal timbre with 100% biological precision.
- **Outbound PSTN Scope:** The optional Twilio telephony integration plays approved audio to an outbound phone number. It is a one-way playback adapter, not an interactive two-way carrier IVR.
- **Voice Profile Security:** Speaker conditioning arrays are stored in the private Docker volume `voice-profiles`. Access requires the client's bearer token. Production healthcare deployments will require hardware-backed HSM encryption and formal HIPAA/GDPR consent management.

---

## 👥 Team & Closing

### Built by **WE MAKE GREAT**

<table width="100%">
<tr>
<td width="33%" align="center">
<strong>Jayvee</strong><br/>
<sub>Full-Stack Engineering &amp; Core Systems</sub>
</td>
<td width="33%" align="center">
<strong>Arjit</strong><br/>
<sub>Architecture, Speech Pipelines &amp; ML</sub>
</td>
<td width="33%" align="center">
<strong>Ganesh</strong><br/>
<sub>UI/UX Architecture, Design Systems &amp; A11y</sub>
</td>
</tr>
</table>

<br/>

<div align="center">

### A conversation is more than words.

It is autonomy. It is dignity. It is identity. It is human connection.

**The world does not need everyone to speak the same way.**

# It needs to learn how to listen.

<br/>

**◉ SVARABRIDGE** · *YOUR VOICE. YOUR WORDS. YOUR WAY.*

</div>
