 <div align="center">

# SVARABRIDGE

### Your voice. Your words. Your way.

**Communication should adapt to people — not the other way around.**

A personal communication companion for people with speech difficulties, built to help them express themselves, be understood, and stay in control of every conversation.

[![React](https://img.shields.io/badge/React-19.1-149ECA?logo=react&logoColor=white)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.8-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)

[The Experience](#-meet-svarabridge) · [Technology](#-under-the-hood) · [Setup](#-run-svarabridge) · [Testing](#-testing-and-verification)

</div>

---

> Someone can know exactly what they want to say — and still struggle to make the world understand them.
>
> A doctor's appointment. Asking for help. Saying no. Correcting a name. Being part of an ordinary conversation.
>
> **The barrier isn't a lack of thoughts, ideas, or identity. It is the gap between what someone means and what the world understands.**

SvaraBridge is our attempt to help close that gap.

## The problem

Most communication tools assume that everyone can communicate in a predictable way: speak clearly, speak continuously, repeat when asked, or switch to typing.

But speech difficulties don't follow a single pattern.

A person may pause, repeat sounds or words, speak at an atypical pace, or find certain situations especially difficult. A speech interface can mishear a critical word — sometimes a name, a time, or even a negation.

And communication is not a one-way task.

People need to receive information, ask follow-up questions, make decisions, and participate in the entire exchange.

**We wanted to build something that supports the whole interaction — while keeping the person in control.**

## Meet SvaraBridge

SvaraBridge brings personal expression, speech tools, accessible communication and a communication-partner experience into one connected prototype.

### One person. One conversation. A bridge between them.

| Experience | What it enables |
|---|---|
| **Communicate** | Speak, dictate, type, or use quick phrases to express a message. |
| **Review before sharing** | Read back a private draft, correct it, and explicitly approve what gets sent. |
| **Use a personal voice** | Enrol a voice profile with consent, generate a private speech preview, listen, and approve it. |
| **Continue the conversation** | Exchange appointment offers, replies, counteroffers and confirmations with a clinic desk. |
| **Find their own pace** | Calibrate a personal pause wait instead of being forced into a fixed response window. |
| **Communicate quickly** | Use phrase shortcuts, phrase decks, vocabulary and emergency-ready messages. |
| **Choose how to interact** | Use keyboard or switch scanning for supported controls. |

### Explore the experience

| Route | Purpose |
|---|---|
| `/patient` | Main communication experience and clinic exchange |
| `/desk` | Communication-partner / clinic desk |
| `/voice` | Personal voice enrolment, generation and management |
| `/phrases` | Saved communication phrases |
| `/decks` | Phrase decks for quicker access |
| `/profile` | Personal vocabulary, aliases and access preferences |
| `/sos` | Quick emergency communication phrases |
| `/lab` | Speech endpointing comparison and feature-readiness tools |

## The experience, end to end

The most important thing about SvaraBridge is not any single model or screen. It is how the parts connect.

**01 — Express**

The person starts with their own words: by speaking, typing, dictating, or selecting a saved phrase.

**02 — Understand**

The app captures audio and sends supported speech for recognition. Browser-side voice activity detection helps identify speech and pauses.

**03 — Review**

The recognised text stays private while the person checks it. The person can edit the wording, clarify supported appointment details, or choose to send their original wording.

**04 — Approve**

The user explicitly approves the current version. If the draft changes, its previous approval is invalidated.

**05 — Connect**

The approved message is relayed to the communication partner. The partner can make an offer or respond, and the user can review and answer.

**06 — Speak personally**

Where a personal voice profile is available, the user can generate a private audio preview, listen to it, and approve it before use.

**The user remains the decision-maker at every important step.**

## Under the hood

SvaraBridge is a connected application built from browser audio processing, a Python API, local speech services and a two-client communication relay.

```mermaid
flowchart TB
    U["Person using SvaraBridge"]
    UI["React + TypeScript interface"]
    VAD["Browser voice activity detection<br/>Silero VAD · ONNX Runtime Web"]
    API["FastAPI application"]
    ASR["Local speech recognition<br/>whisper.cpp"]
    REVIEW["Private review + approval<br/>Hindi/Hinglish clinic interpretation"]
    RELAY["Temporary two-party room relay"]
    DESK["Communication partner<br/>Clinic Desk"]
    VOICE["Personal voice service<br/>Chatterbox multilingual ONNX"]
    TTS["Hindi speech output<br/>eSpeak NG"]

    U --> UI
    UI --> VAD
    VAD --> API
    API --> ASR
    ASR --> API
    API --> REVIEW
    REVIEW --> UI
    UI -->|Approved message| API
    API --> RELAY
    RELAY <--> DESK
    UI -->|Consented voice enrolment / private render| API
    API --> VOICE
    VOICE --> UI
    API --> TTS
    TTS --> UI
```

### Technology stack

| Layer | Technology | Role |
|---|---|---|
| Web application | React 19, TypeScript, Vite | User and clinic interfaces |
| API | Python 3.12, FastAPI, Uvicorn | Application routes, validation and workflows |
| Browser audio | Silero VAD, ONNX Runtime Web | Voice activity detection and speech-frame analysis |
| Speech recognition | whisper.cpp v1.7.6 | Local Hindi speech recognition |
| Personal voice | Chatterbox Multilingual ONNX | Speaker-conditioned speech generation |
| Hindi speech output | eSpeak NG | Local Hindi speech output |
| Communication | WebSockets and temporary rooms | Relay between patient and clinic desk |
| Deployment | Docker Compose | Runs the app, ASR and voice-model provisioning services |

### Engineering highlights

<details>
<summary><strong>Speech capture and pause-aware interaction</strong></summary>

- Browser audio capture produces the audio used by the speech workflow.
- Silero VAD analyses speech activity in frames.
- Manual finish is available when automatic speech detection does not fit the speaker.
- The user can calibrate pause timing with three short phrases.
- Calibration measures internal pauses and suggests a wait based on the median usable pause, within a bounded range.
- The Test Lab compares endpointing cutoffs against the same speech-frame trace.

</details>

<details>
<summary><strong>Hindi / Hinglish clinic interpretation</strong></summary>

The clinic exchange includes a constrained review workflow for appointment decisions.

- Interprets supported acceptances, refusals and proposed appointment slots.
- Checks spoken refusal times or weekdays against the current offer.
- Allows clarification when a required detail is missing.
- Leaves unclear or unsupported wording editable and requires explicit approval.
- Blocks a decision tied to an offer that has since been replaced.
- Keeps the original transcript private unless the patient approves it for delivery.

</details>

<details>
<summary><strong>Personal voice generation</strong></summary>

- Voice enrolment requires explicit consent.
- The browser uses up to 15 seconds combined from the beginning of selected clips, with at least three seconds required.
- Uploaded reference audio is discarded after speaker features are encoded.
- Chatterbox uses the derived speaker features to generate personalized speech.
- Generated audio begins as a private preview.
- The user listens to the whole clip and approves it before use.
- Voice profiles are stored in the `voice-profiles` Docker volume until deletion.
- Hosted clips expire after 30 minutes or when the app restarts.

</details>

<details>
<summary><strong>Communication relay and approval boundaries</strong></summary>

- A patient can create a temporary, single-use clinic invite.
- The invite expires after 10 minutes.
- Patient and desk join separate sides of a temporary room.
- Rooms expire after 30 minutes of inactivity and are held in memory.
- Approved messages and structured offer / receipt events are relayed.
- A patient acceptance remains pending until the clinic confirms the same offer.
- Restarting the app clears active rooms.

</details>

## Designed around agency

Accessibility is not an add-on to the communication flow. It shapes how the flow works.

- **No silent sending:** a private draft is not delivered until the user approves it.
- **Correction is allowed:** the user can edit wording before it is shared.
- **A personal pace:** pause timing can be calibrated or adjusted.
- **Multiple input paths:** speech, text, saved phrases, keyboard and supported switch scanning.
- **A personal voice is optional:** the user can choose standard speech instead.
- **Consent matters:** personal voice enrolment is an explicit action by the speaker.
- **The user can remove their voice profile:** the app provides a profile deletion action.

> Technology should adapt to the way a person communicates — not force the person to adapt to technology.

## Run SvaraBridge

### Requirements

- Docker and Docker Compose
- Internet access for initial image and model downloads
- Enough disk space for the speech models (Chatterbox assets are approximately 1.5 GiB; the default Whisper base model is approximately 142 MiB)

### Start the application

```bash
git clone https://github.com/jayvee2010/svara-bridge.git
cd svara-bridge
docker compose up --build
```

### Open the application

| Experience | Local URL |
|---|---|
| Main communication flow | http://localhost:8080/patient |
| Personal voice studio | http://localhost:8080/voice |
| Clinic desk | http://localhost:8080/desk |
| Test Lab | http://localhost:8080/lab |
| Service health | http://localhost:8080/api/health |

The first startup provisions the pinned speech assets.

```bash
docker compose logs -f asr
docker compose logs -f voice-model
```

The app can start while ASR is unavailable, but speech recognition will not be ready until the model has been downloaded and verified.

### Try a complete clinic exchange

1. Open `/patient` and choose **Call my clinic**.
2. Open the single-use clinic invite in another browser profile or on a second device.
3. At `/desk`, create an appointment offer.
4. On the patient side, review the offer and respond by speech, playback, or a structured decision.
5. Read back the private draft and approve it.
6. Return to the desk and play the delivered message.
7. Try a counteroffer, then confirm the matching appointment from the clinic side.

Use fictional appointment details for demonstrations.

### Create a personal voice

1. Open `/voice`.
2. Select one to three clear clips belonging to the speaker who is giving consent.
3. Confirm the consent statement and create the profile.
4. Type a message or dictate and correct the text.
5. Choose Hindi or English for generated speech.
6. Generate a private preview, listen to the complete clip, and approve it before use.

For a software-only demonstration, the app also provides a synthetic sample recording at `/api/sample.wav`.

## Testing and verification

### Build and test

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v

npm --prefix web ci
npm --prefix web run build
node --experimental-strip-types --test web/tests/*.test.mjs

docker compose config --quiet
```

### Browser tests

With the Compose application running:

```bash
python -m pip install -r requirements-browser.txt
python -m playwright install chromium

python tests/browser_exchange.py
python tests/browser_review.py
python tests/browser_capture.py
python tests/browser_calibration.py
python tests/browser_voice.py
```

The browser tests use synthetic fixtures and separate browser contexts. They are not a substitute for testing with consenting speakers, physical Android devices, or real-world intelligibility evaluations.

## Engineering honesty

We want SvaraBridge to be useful, but we also want to be precise about what this prototype does and does not establish.

| Area | Current boundary |
|---|---|
| Speech recognition | Local CPU recognition can be busy or unavailable during model startup. Recognition can mishear names, negations and individual words. |
| Speech adaptation | The system includes pause-aware capture and review tools; it does not guarantee accurate recognition for every speech condition or speaker. |
| Personal voice | Generated speech can resemble the enrolled speaker. It is not a promise of perfect restoration or identity reconstruction. |
| Voice profile security | Derived voice features are stored in a Docker volume. The prototype does not provide application-level encryption or account recovery. |
| Communication rooms | Rooms are temporary and in-memory. They are cleared on app restart and expire after inactivity. |
| Phone integration | Optional Twilio support places an outbound call and plays an approved clip. It is not a live two-way phone conversation or incoming-call system. |
| Evaluation | Fixtures and browser tests cover defined workflows. Broader evaluation with consenting Hindi/Hinglish speakers and physical devices remains necessary. |

**SvaraBridge is a hackathon prototype, not a medical device or emergency-response service.** Do not use real patient information or sensitive voice recordings in a public demo. Use a trusted private installation for voice enrolment.

## The people behind SvaraBridge

<div align="center">

### WE MAKE GREAT

**Jayvee · Arjit · Ganesh**

Built with the belief that communication should never be a privilege reserved for people who speak in a particular way.

</div>

---

<div align="center">

### A conversation is more than words.

It is choice. Independence. Identity. Connection.

# SVARABRIDGE

*Your voice. Your words. Your way.*

[Explore the repository](https://github.com/jayvee2010/svara-bridge)

</div>
