 <div align="center">

# ◉ SVARA<span style="color:#70DCC0">BRIDGE</span>

### YOUR VOICE. YOUR WORDS. YOUR WAY.

**A different way to be heard.**

A personal communication companion for people with speech difficulties — designed to make everyday conversations more accessible, more personal, and more independent.

<br/>

[![React](https://img.shields.io/badge/React-19.1-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.8-3178C6?style=flat-square&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)

<br/>

[✳ THE STORY](#-before-there-was-svarabridge) &nbsp; · &nbsp;
[◉ THE EXPERIENCE](#-step-inside-svarabridge) &nbsp; · &nbsp;
[⌘ THE ENGINE](#-beneath-the-conversation) &nbsp; · &nbsp;
[↗ RUN IT](#-bring-svarabridge-to-life)

</div>

---

<div align="center">

### SOMEWHERE, A CONVERSATION IS WAITING TO HAPPEN.

</div>

Imagine knowing exactly what you want to say.

You have the thought. You know the words. You know what you need.

But getting those words across isn't always simple.

A pause becomes an interruption. A repeated word becomes a misunderstanding. A doctor's question becomes a frustrating exchange. Something as ordinary as asking for a glass of water can require extraordinary effort.

And the hardest part?

**You have so much to say. The world just doesn't always know how to listen.**

---

<div align="center">

# We thought that needed to change.

### Not the person. The technology around them.

</div>

## ✳ Before there was SvaraBridge

Most communication technology expects people to adapt to it.

Speak at the right pace. Pronounce words clearly. Repeat yourself when misunderstood. Find another way when the first one fails.

But what if the technology did the adapting?

What if it understood that a pause isn't necessarily the end of a sentence? That a person should be able to review a message before sharing it? That communication doesn't end when the first message is delivered?

**That question became SvaraBridge.**

---

<div align="center">

# THE IDEA

### A bridge between what someone means
### and what the world understands.

</div>

SvaraBridge isn't just a speech recogniser. It is a connected communication experience built around the person communicating.

It brings together speech capture, text, personalised timing, message review, personal voice generation, saved expressions and a two-way clinic communication experience.

The goal isn't to speak *for* someone.

**The goal is to give them more control over how they speak for themselves.**

---

## ◉ Step inside SvaraBridge

Think of this as a journey through one connected experience.

<details open>
<summary><strong>01 — EXPRESS YOURSELF</strong> &nbsp; · &nbsp; Start with your own words</summary>

You shouldn't have to communicate in just one way.

SvaraBridge brings multiple ways to express a message into one place:

- Speak through the microphone.
- Type what you want to say.
- Use saved phrases for frequent needs.
- Use phrase decks to organise commonly used expressions.
- Access quick emergency-ready messages.

The starting point is always the person's intention — not the limitations of an input method.

</details>

<details>
<summary><strong>02 — FIND YOUR OWN PACE</strong> &nbsp; · &nbsp; A pause shouldn't end your thought</summary>

A fixed speech timeout can be frustrating for someone who needs more time between words or sentences.

SvaraBridge includes a pause-aware capture workflow.

- Browser-side Silero Voice Activity Detection analyses speech activity.
- A calibration experience uses short spoken phrases to measure internal pauses.
- A personal pause preference can be adjusted and saved.
- Manual finish is available when automatic endpointing isn't suitable.
- The Test Lab allows endpointing cutoffs to be compared against the same speech-frame trace.

**The point isn't to make everyone speak faster. It's to stop the interface from rushing them.**

</details>

<details>
<summary><strong>03 — REVIEW BEFORE THE WORLD HEARS YOU</strong> &nbsp; · &nbsp; Your words. Your decision.</summary>

Speech recognition can make mistakes. Names, appointment times and even negations matter.

So SvaraBridge puts the person back in the decision loop.

1. Capture the message.
2. Review the recognised text.
3. Correct the wording if necessary.
4. Clarify supported appointment details.
5. Approve the final version.

A changed draft invalidates its previous approval.

**A private draft stays private until the user approves it for delivery.**

</details>

<details>
<summary><strong>04 — LET YOUR OWN VOICE BE HEARD</strong> &nbsp; · &nbsp; Personalised speech generation</summary>

For someone who wants a more personal way to communicate, SvaraBridge includes a voice studio.

The experience:

- Select audio clips belonging to the speaker.
- Give explicit consent to voice enrolment.
- Create a personal voice profile.
- Write or dictate a message.
- Generate a private speech preview.
- Listen to the complete clip.
- Approve it before use.

The implementation uses Chatterbox Multilingual ONNX for speaker-conditioned speech generation.

It isn't a claim of perfect voice restoration. It's an attempt to make generated communication more personal.

</details>

<details>
<summary><strong>05 — MAKE IT A CONVERSATION</strong> &nbsp; · &nbsp; Communication goes both ways</summary>

A message is only one part of a conversation.

SvaraBridge includes a patient experience and a separate Clinic Desk experience.

The patient can create a temporary invitation. A communication partner joins the other side. The clinic can propose an appointment, and the patient can respond, clarify, accept or counteroffer through the supported workflow.

The interaction includes:

- Temporary patient–clinic rooms.
- Appointment offers.
- Supported acceptances and refusals.
- Counteroffers and clarification.
- Message delivery and receipt events.
- Clinic confirmation of the matching offer.

The person isn't simply sending information into the world.

**They're participating in the exchange.**

</details>

<details>
<summary><strong>06 — KEEP THE THINGS THAT MAKE COMMUNICATION EASIER</strong> &nbsp; · &nbsp; Make it personal</summary>

SvaraBridge includes supporting tools to make repeated communication easier:

- Saved phrases.
- Phrase decks.
- Personal vocabulary.
- Vocabulary aliases.
- Personal profile settings.
- Pause preferences.
- Emergency-ready communication phrases.
- Keyboard and supported switch-scanning interaction.

The experience can be shaped around the way someone communicates.

</details>

---

## ↔ One conversation. Two sides. One bridge.

Here's the kind of interaction SvaraBridge is designed to support.

<table>
<tr>
<td width="50%" align="center">

**THE PERSON**

<sub>Patient side</sub>

</td>
<td width="50%" align="center">

**THE COMMUNICATION PARTNER**

<sub>Clinic Desk</sub>

</td>
</tr>
<tr>
<td>

**01 · The person wants an appointment.**

They express their message through speech, text or a saved phrase.

</td>
<td>

**02 · The clinic makes an offer.**

The communication partner sends an appointment proposal.

</td>
</tr>
<tr>
<td>

**03 · The message is reviewed.**

The person checks the wording, corrects it and approves the response.

</td>
<td>

**04 · The clinic receives the response.**

The approved message is relayed to the other side.

</td>
</tr>
<tr>
<td>

**05 · The conversation continues.**

The person can clarify, accept or make a counteroffer.

</td>
<td>

**06 · The clinic confirms.**

The clinic confirms the matching offer.

</td>
</tr>
</table>

<div align="center">

**Not just speech-to-text. Not just text-to-speech.**

### A complete communication loop.

</div>

---

## ◌ Explore the product

| Destination | What you'll find |
|:---|:---|
| **Communicate** · `/patient` | The central communication experience |
| **Clinic Desk** · `/desk` | The communication-partner interface |
| **My Voice** · `/voice` | Personal voice enrolment and generation |
| **Phrases** · `/phrases` | Frequently used expressions |
| **Decks** · `/decks` | Organised phrase collections |
| **Profile** · `/profile` | Personal vocabulary, aliases and preferences |
| **SOS** · `/sos` | Quick emergency communication phrases |
| **Test Lab** · `/lab` | Speech endpointing comparison tools |

---

# ⌘ Beneath the conversation

<div align="center">

### A human-centred experience.
### A real engineering system underneath.

</div>

SvaraBridge connects a browser-based application, audio processing, a Python backend, speech services and a temporary communication relay.

```mermaid
flowchart TB
    PERSON(["PERSON"])
    subgraph FRONTEND["SVARABRIDGE · REACT + TYPESCRIPT"]
      UI["Communication Interface"]
      AUDIO["Audio Capture"]
      VAD["Silero VAD<br/>ONNX Runtime Web"]
      REVIEW["Transcript Review<br/>Correction + Approval"]
      VOICESTUDIO["Personal Voice Studio"]
      DESK["Clinic Desk"]
    end

    subgraph BACKEND["FASTAPI · PYTHON"]
      API["Application API"]
      ASR["Speech Recognition<br/>whisper.cpp"]
      INTERPRET["Clinic Interpretation"]
      ROOM["Temporary Room Relay<br/>WebSockets"]
      PERSONAL["Personal Voice Service"]
      TTS["Hindi Speech Output<br/>eSpeak NG"]
    end

    PARTNER(["COMMUNICATION PARTNER"])

    PERSON --> UI
    UI --> AUDIO --> VAD --> API
    API --> ASR --> API
    API --> INTERPRET --> REVIEW
    REVIEW --> UI
    UI --> ROOM
    ROOM <--> DESK
    DESK <--> PARTNER
    VOICESTUDIO <--> PERSONAL
    PERSONAL --> VOICESTUDIO
    API --> TTS --> UI
```

### The technology behind it

<table>
<tr><th>THE LAYER</th><th>WHAT POWERS IT</th></tr>
<tr><td>Interface</td><td>React 19 · TypeScript · Vite</td></tr>
<tr><td>Backend</td><td>Python 3.12 · FastAPI · Uvicorn</td></tr>
<tr><td>Voice activity</td><td>Silero VAD · ONNX Runtime Web</td></tr>
<tr><td>Speech recognition</td><td>whisper.cpp</td></tr>
<tr><td>Personal voice</td><td>Chatterbox Multilingual ONNX</td></tr>
<tr><td>Hindi speech output</td><td>eSpeak NG</td></tr>
<tr><td>Communication</td><td>WebSockets · Temporary rooms</td></tr>
<tr><td>Deployment</td><td>Docker Compose</td></tr>
</table>

<details>
<summary><strong>⌘ ENGINEERING DETAIL — Speech capture and endpointing</strong></summary>

The browser captures audio and uses voice activity detection to analyse speech frames.

The calibration workflow measures internal pauses from short sample phrases and suggests a personalised wait within a bounded range.

The Test Lab can compare different endpointing cutoffs against the same measured speech trace.

Manual finish remains available.

</details>

<details>
<summary><strong>⌘ ENGINEERING DETAIL — Clinic interpretation and approvals</strong></summary>

The clinic workflow supports constrained appointment interactions, including acceptance, refusal, counteroffers and clarification.

The implementation checks supported details against the current offer. When information is unclear or unsupported, the user can review and edit the wording.

The approval boundary is important: changing the draft invalidates its previous approval.

</details>

<details>
<summary><strong>⌘ ENGINEERING DETAIL — Personal voice</strong></summary>

The personal voice service uses speaker features derived from consented reference audio.

The implementation supports Hindi and English speech generation, private previews, playback and explicit approval.

The shared multilingual model is separate from the individual speaker profile.

Voice profiles are stored in the `voice-profiles` Docker volume. Hosted clips expire after 30 minutes or when the app restarts.

</details>

<details>
<summary><strong>⌘ ENGINEERING DETAIL — Temporary communication rooms</strong></summary>

The patient can generate a single-use clinic invitation.

- Invitation expiry: 10 minutes.
- Room inactivity expiry: 30 minutes.
- Rooms are held in memory.
- Patient and clinic occupy separate sides.
- Restarting the application clears active rooms.

</details>

---

## ♡ Accessibility is not a feature we added at the end.

It is the principle behind the product.

<table>
<tr>
<td width="33%" align="center">

### YOUR PACE

Personal pause preferences and manual finish.

</td>
<td width="33%" align="center">

### YOUR WORDS

Review, correct and approve before delivery.

</td>
<td width="33%" align="center">

### YOUR CHOICE

Speech, text, phrases and supported switch access.

</td>
</tr>
</table>

We believe the person communicating should retain control over what they say, how they say it and when it is shared.

---

# ↗ Bring SvaraBridge to life

Want to experience the system rather than just read about it?

Let's get it running.

### Requirements

- Docker and Docker Compose.
- Internet access for initial image and model downloads.
- Disk space for speech models.

### 01 · Get the code

```bash
git clone https://github.com/jayvee2010/svara-bridge.git
cd svara-bridge
```

### 02 · Start the system

```bash
docker compose up --build
```

### 03 · Enter SvaraBridge

| EXPERIENCE | LOCAL ADDRESS |
|:---|:---|
| Main communication | `http://localhost:8080/patient` |
| Clinic Desk | `http://localhost:8080/desk` |
| Personal Voice Studio | `http://localhost:8080/voice` |
| Test Lab | `http://localhost:8080/lab` |
| Health check | `http://localhost:8080/api/health` |

The first startup provisions the pinned speech assets. You can follow the model service logs:

```bash
docker compose logs -f asr
docker compose logs -f voice-model
```

Speech recognition becomes available once the ASR model has been downloaded and verified.

### 04 · Try the complete experience

1. Open the patient interface.
2. Choose **Call my clinic**.
3. Open the generated single-use invitation in another browser profile or device.
4. Join through the Clinic Desk.
5. Create an appointment offer.
6. Review and respond on the patient side.
7. Approve the message.
8. Receive the response and continue the exchange.

Use fictional appointment details for demonstrations.

---

## 🧪 The build is testable, too

SvaraBridge includes unit, contract and browser-level checks for important workflows.

**Python tests**

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

**Frontend tests and build**

```bash
npm --prefix web ci
npm --prefix web run build
node --experimental-strip-types --test web/tests/*.test.mjs
```

**Docker configuration**

```bash
docker compose config --quiet
```

**Browser tests**

```bash
python -m pip install -r requirements-browser.txt
python -m playwright install chromium

python tests/browser_exchange.py
python tests/browser_review.py
python tests/browser_capture.py
python tests/browser_calibration.py
python tests/browser_voice.py
```

The browser tests use synthetic fixtures and separate browser contexts. They do not replace evaluation with consenting speakers, real-world intelligibility studies or physical-device testing.

---

## ⚖️ A note on what we've built — and what we haven't

We would rather be honest about a prototype than make promises it cannot keep.

| Capability | What to know |
|---|---|
| Speech recognition | Local recognition can mishear names, negations and individual words. |
| Speech adaptation | Pause-aware capture and review tools do not guarantee accurate recognition for every speaker or speech condition. |
| Personal voice | Generated speech can resemble the enrolled speaker; perfect voice restoration is not guaranteed. |
| Voice security | Derived voice features are stored in a Docker volume. Application-level encryption and account recovery are not provided by this prototype. |
| Communication rooms | Temporary, in-memory rooms are cleared on restart and expire after inactivity. |
| Phone integration | Optional Twilio support can place an outbound call and play an approved clip. It is not a live two-way phone system. |
| Evaluation | Defined workflows have tests; broader evaluation with consenting Hindi/Hinglish speakers remains necessary. |

**SvaraBridge is a hackathon prototype, not a medical device or emergency-response service.**

Do not use real patient information or sensitive voice recordings in a public demonstration. Personal voice enrolment should take place in a trusted private installation.

---

<div align="center">

# WE MAKE GREAT

### Jayvee · Arjit · Ganesh

We built SvaraBridge because we believe technology should make room for every voice.

<br/>

---

### A conversation is more than words.

It is choice.

It is independence.

It is identity.

It is connection.

<br/>

# SVARABRIDGE

### YOUR VOICE. YOUR WORDS. YOUR WAY.

**The world doesn't need everyone to speak the same way.**

**It needs to learn how to listen.**

</div>
