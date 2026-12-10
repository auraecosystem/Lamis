# LAMIS NOTEBOOK
**Research · discoveries · architecture · capabilities · memory · testing · setup · media · playground**

Project: LAMIS — Large Multimodal System  
Maintainer: Aura Ecosystem  
Repository: https://github.com/auraecosystem/Lamis  
Official project website: https://auraecosystem.github.io/Lamis/  
Public Notebook: https://auraecosystem.github.io/Lamis/notebook/  
Playground: https://auraecosystem.github.io/Lamis/notebook/playground/  
Consolidated: 2026-12-10

> This is the public engineering record. “Implemented in source” does not mean physically validated. Research concepts, prototypes, planned features, and verified results are explicitly distinguished.

## 1. Project overview

LAMIS explores embodied multimodal interaction: connecting voice, visual context, reasoning, memory, and carefully controlled robot actions. The conceptual loop is:

`Observe → Interpret → Decide → Act → Continue`

The repository is a mixed Python, TypeScript, and Next.js project. Its Python Realtime runtime, separate RealSense/Unitree arm prototype, TypeScript agent/event components, and web application are distinct subsystems—not one fully integrated production runtime.

Quick links:
- [Repository](https://github.com/auraecosystem/Lamis)
- [Architecture and roadmap audit](./ARCHITECTURE_AND_ROADMAP_AUDIT.md)
- [SQLite memory source](../lamis/memory.py)
- [Vision action gate](../lamis/robot_actions.py)
- [Memory tests](../tests/test_memory.py)
- [Action-gate tests](../tests/test_robot_actions.py)
- [Python runtime entry point](../main.py)
- [Public Notebook website](https://auraecosystem.github.io/Lamis/notebook/)
- [Interactive playground](https://auraecosystem.github.io/Lamis/notebook/playground/)

## 2. Research foundation and system design

The project research brief describes:
- bidirectional streaming audio input/output;
- periodic visual context from an RGB camera;
- optional depth sensing through an Intel RealSense D435i;
- reasoning/decision processing;
- a separate Unitree G1 arm-control path;
- feedback through speech and gestures.

Target hardware/software described in the brief:

| Area | Research/target configuration | Qualification |
|---|---|---|
| Robot | Unitree G1 | Target platform; not physically validated by CI |
| Vision | Intel RealSense D435i | Integration paths exist; calibration/field tests remain required |
| Audio | USB microphone/speaker through ALSA | Runtime code exists; device routing needs deployment testing |
| Compute | Intel i7-12700H or Jetson Orin; RTX 3070/Orin GPU | Target configurations, not benchmark results |
| Runtime | Python 3.11, asyncio, OpenAI Realtime WebSocket API | Implemented in conversational runtime |
| Arm control | Unitree G1 Arm SDK | Separate hardware-dependent prototype |

The repository README references a Nature Scientific Reports article and other external resources. These are project references, not proof that the cited paper validates every LAMIS claim. Add research references with title, authors, publication date, DOI/URL, the question it informs, and an evidence note. This Notebook makes no independent scientific performance or safety-certification claim.

## 3. Architecture discoveries

The source audit identified four principal subsystems:

1. **Python Realtime conversational runtime:** ALSA audio capture/playback, OpenAI Realtime WebSocket streaming, server-side VAD, and periodic RealSense color-frame context.
2. **Vision/arm-control prototype:** separate RealSense color/depth capture, visual model request, action mapping, and Unitree SDK integration path.
3. **TypeScript agent/event layer:** local event and memory abstractions plus a separate WebSocket provider.
4. **Next.js web application:** presentation/authentication layer separate from the robot runtime.

Key discoveries:
- The TypeScript `AgentLoop.evaluate()` was a stub/mock path, not a verified reasoning-model execution loop.
- Registered tools were not actually dispatched by that loop.
- The local Web4 event binding is not evidence of a distributed relay or multi-robot fleet.
- The separate WebSocket provider was not verified as integrated into the agent loop.
- The root Python CLI currently wires only `conversational` mode.
- The web application is separate from the robot runtime.

See [Architecture and Roadmap Audit](./ARCHITECTURE_AND_ROADMAP_AUDIT.md) for source-level detail.

## 4. Capability ledger

Status meanings: **Implemented in source** = code exists; **Prototype** = partial path; **Not implemented** = no complete implementation verified; **Not hardware-validated** = no supervised target-robot test recorded.

| Capability | Evidence | Status |
|---|---|---|
| Realtime voice conversation | Python runtime streams audio to Realtime API and plays returned audio | Implemented in source; live/device validation required |
| Periodic visual context | RealSense color frames periodically sent as image context | Implemented in source; sensor calibration required |
| Server-side VAD | Runtime voice-turn configuration | Implemented in source |
| Persistent conversation memory | File-backed SQLite transcript store wired into runtime | Implemented in source; local-only |
| Session isolation | `LAMIS_SESSION_ID` namespaces transcript records | Implemented in source |
| Bounded memory context | Recent turns restored chronologically within a bounded window | Implemented in source |
| Semantic/vector recall | Not connected to SQLite runtime | Not implemented in runtime |
| GraphRAG / relational memory | `Engine/lamis_graph_memory.py` uses NetworkX + NumPy for hybrid retrieval | Separate in-memory research prototype |
| Vision-driven arm action | Separate RealSense/Unitree controller path | Prototype; hardware validation required |
| Structured action decision | Strict JSON parser, allowlist, confidence threshold | Implemented in source; model confidence is not a safety guarantee |
| Operator approval | Per-action typed confirmation required by default | Implemented in source |
| Actuation default | `LAMIS_ENABLE_ARM_ACTUATION` defaults false | Safety default implemented |
| Depth-aware 3D world model | Center-pixel depth measurement in prototype; no validated world model | Partial prototype |
| Collision map / obstacle avoidance | No validated collision planner found | Not implemented |
| Adaptive cost control | Static frame interval/JPEG quality; no complete dynamic controller | Partial foundations |
| Multi-robot coordination | No verified fleet identity/coordination/safe-stop protocol | Not implemented |
| TypeScript model reasoning/tool dispatch | Agent evaluation stub/mock; tools not dispatched | Not end-to-end |
| Browser playground | Deterministic teaching simulation only | Educational simulation |

## 5. Memory: setup, operation, boundaries

### 5.1 Runtime-connected memory: SQLite transcript store

The conversational runtime uses `lamis.memory.SQLiteMemoryStore`. It stores completed user/assistant text messages in a local SQLite database and restores bounded recent context at startup.

Default database path: `~/.local/share/lamis/memory.sqlite3`

| Environment variable | Purpose | Default |
|---|---|---|
| `LAMIS_MEMORY_PATH` | Local SQLite database path | `~/.local/share/lamis/memory.sqlite3` |
| `LAMIS_SESSION_ID` | Memory namespace for user/robot/deployment | `default` |

Example:
```dotenv
LAMIS_MEMORY_PATH=/var/lib/lamis/memory.sqlite3
LAMIS_SESSION_ID=robot-lab-a
```

Use distinct session IDs for users, robots, or deployments that must not share context.

Stored: completed user and assistant text transcripts, session IDs, message metadata/timestamps.

Not stored by this module: raw audio, camera frames/video, API credentials, actuator commands.

The implementation uses SQLite transactions, role/content validation, bounded retrieval, session deletion, and restrictive file permissions where supported. The database is local and **not encrypted by this implementation**. Protect the host filesystem and define retention, backup, and deletion policies before shared/sensitive deployments.

### 5.2 How to use memory

1. Copy `.env.example` to `.env.local`.
2. Set `OPENAI_API_KEY`, and optionally `LAMIS_MEMORY_PATH` and `LAMIS_SESSION_ID`.
3. Start conversational mode.
4. Completed text turns are appended automatically; recent turns are loaded at next startup.
5. To delete one session, call `clear(session_id)` on the store. This permanently deletes that session's transcript rows.

```python
from lamis.memory import SQLiteMemoryStore

store = SQLiteMemoryStore("~/.local/share/lamis/memory.sqlite3")
store.append("robot-lab-a", "user", "The red toolbox is by the charging dock.")
recent_turns = store.get_context("robot-lab-a", limit=12)
store.clear("robot-lab-a")  # permanently deletes this session
```

### 5.3 Separate GraphRAG experiment

`Engine/lamis_graph_memory.py` is a separate experiment combining dense-vector cosine similarity, a NetworkX entity/relation graph, bounded graph-hop proximity, and weighted hybrid retrieval. `Engine/test_memory_loop.py` demonstrates a small in-memory example with hand-supplied embeddings and triples.

This code is **not connected to the Realtime runtime memory**. It is in-memory, depends on externally supplied embeddings/entity triples, and is not a durable, privacy-reviewed, production retrieval system. LAMIS should not be described as having fully integrated GraphRAG or semantic long-term memory.

## 6. Safety and action policy

Physical arm actuation is disabled by default. The vision controller uses a structured decision containing exactly `action`, `confidence`, and `reason`.

Relevant defaults:
- `LAMIS_ENABLE_ARM_ACTUATION=false`
- `LAMIS_MIN_ACTION_CONFIDENCE=0.95`
- `LAMIS_REQUIRE_ACTION_APPROVAL=true`

When deliberately enabled in a controlled deployment, an action must pass the allowlist, confidence threshold, deployment opt-in, and per-action operator approval. Model-reported confidence is not calibrated proof of safety. Software checks do not replace robot-side limits, a tested emergency stop, collision checking, workspace isolation, trained supervision, or vendor safety procedures.

**No physical robot motion was performed as part of hosted CI or the implementation work documented here.**

## 7. Setup and first run

Requirements: Python 3.11; Linux ALSA and configured audio devices for live audio; compatible RealSense camera/SDK for vision; network access and valid OpenAI API key for Realtime; Unitree SDK and target robot environment only for the separate arm prototype.

```bash
git clone https://github.com/auraecosystem/Lamis.git
cd Lamis
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env.local
# Edit .env.local and set OPENAI_API_KEY.
python main.py --mode conversational
```

Only `conversational` is currently wired to the root CLI. Do not assume gesture or autonomous social modes are selectable from this entry point.

## 8. Testing and validation

### Automated checks

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
npm install
npx tsc --noEmit
npm run build
```

SQLite tests cover persistence across reopen, bounded chronological retrieval, session isolation, role/message-size validation, per-session deletion, and file permissions.

Robot-action tests cover strict JSON parsing, action allowlisting, confidence validation/thresholds, rejection of prose/Markdown/malformed decisions, no-action behavior, and approval policy.

Hosted CI does **not** validate microphone/speaker routing, acoustic echo, RealSense calibration/depth accuracy, Unitree SDK behavior on hardware, physical stopping distance/force, workspace safety, collision avoidance, live Realtime latency, measured token cost, or multi-robot networking/recovery.

Record future hardware tests with date, hardware/firmware, software commit, operator, environment, procedure, expected/actual result, logs, and safety sign-off. Do not publish credentials, private audio/video, personal data, or unsafe robot-control instructions.

## 9. Research and discovery log

### 2026-12-09 — Architecture and roadmap audit
A source-level audit separated the Python Realtime runtime, RealSense/Unitree arm prototype, TypeScript agent/event layer, and Next.js application. It identified non-integrated TypeScript reasoning/tool dispatch, incomplete adaptive cost control, unvalidated depth-aware spatial reasoning, and absent fleet coordination.

### 2026-12-09 — Persistent transcript memory
The conversational runtime was connected to file-backed SQLite transcript memory. It is bounded, session-scoped, text-only, and excludes raw audio, camera frames, credentials, and actuator commands.

### 2026-12-09 — Vision-to-action safety gate
The vision action path gained strict structured decision parsing, an allowlist, default 0.95 model-reported confidence threshold, deployment opt-in, and per-action operator approval. This is a software gate, not physical safety certification.

### 2026-12-10 — Public Notebook consolidation
The public knowledge base consolidates project research, source audit, memory setup, capability status, test evidence, safety boundaries, setup instructions, existing project images, and a browser-only educational simulation.

## 10. Images and video

Four image assets already referenced in the repository README:
- [Project image 1](https://github.com/user-attachments/assets/79af21bc-128a-440a-955c-c0c57b756d63)
- [Project image 2](https://github.com/user-attachments/assets/8ef6ae73-ccc0-4083-9410-e41b566ef184)
- [Project image 3](https://github.com/user-attachments/assets/495feb68-a566-4959-8c87-3f041df96628)
- [Project image 4](https://github.com/user-attachments/assets/d0d19daa-c3c1-40e7-9fc1-d51a410c989c)

A scan of the tracked repository tree found no dedicated LAMIS MP4, WebM, or MOV video at consolidation time. No video is fabricated or embedded as an official demo. When verified footage is available, add title, date, hardware, tested commit, and whether it is simulated or physical.

## 11. Playground

The [public LAMIS Playground](https://auraecosystem.github.io/Lamis/notebook/playground/) is a browser-only simulation of Observe → Interpret → Decide → Act → Continue. It demonstrates sample scenarios, deterministic illustrative decisions, and the action approval boundary.

It does not call an OpenAI API, access a camera/microphone, load robot SDKs, send Unitree commands, or benchmark model quality, latency, safety, or cost.

## 12. Contribution and update policy

Every new research item, discovery, design discussion, implementation, test, experiment, image, or video should be recorded with:
1. question/objective;
2. source path or external citation;
3. method and environment;
4. observation/result;
5. status: verified, prototype, hypothesis, blocked, or planned;
6. limitations and next experiment.

Never silently convert a proposal into a completed capability. Keep the capability ledger, memory notes, and safety boundaries synchronized with source changes. Include reproducible commands and commit references wherever possible.

---
*LAMIS NOTEBOOK — living engineering record. Consolidated 2026-12-10.*
