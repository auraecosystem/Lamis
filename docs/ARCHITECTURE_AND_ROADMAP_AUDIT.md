# LAMIS Architecture and Roadmap Audit

**Repository:** `auraecosystem/Lamis`  
**Review basis:** repository source on `main` plus the LAMIS whitepaper material supplied with this task.  
**Status convention:** “Implemented” means source code exists; it does not imply validation on a physical robot.

## 1. Executive assessment

LAMIS is currently a mixed Python/TypeScript/Next.js repository with several distinct subsystems:

1. A Python Realtime voice-and-vision runtime.
2. A separate Python RealSense-to-Unitree arm-control prototype.
3. A TypeScript agent/event subsystem.
4. A Next.js web application and a substantial collection of notebooks, research assets, and auxiliary files.

The repository contains a meaningful starting point for embodied multimodal interaction, but the whitepaper's end-state is broader than the verified implementation. In particular, persistent memory was not previously connected to the Python conversation loop; the TypeScript agent uses mock reasoning; and depth-aware spatial planning, adaptive cost control, and fleet coordination are not complete.

This branch adds a local persistent transcript-memory foundation, wires it into the conversational runtime, makes arm actuation opt-in by default, repairs the main build blockers, and establishes CI checks. It does not claim production readiness for physical robotics.

## 2. System architecture

```text
USB microphone ──► ALSA capture ──► Python async runtime ──► Realtime API
                                            ▲                     │
RealSense RGB camera ─► periodic frames ────┘                     │
                                            ◄── streamed audio ───┘
                                                      │
                                                      ▼
                                                ALSA speaker

User/assistant transcript ──► SQLite local memory
                                    │
                                    └──► bounded context at next startup


Separate vision/arm prototype:
RealSense RGB + depth ──► OpenAI vision model ──► action label
                                                    │
                                  opt-in safety gate │
                                                    ▼
                                             Unitree G1 SDK
```

### 2.1 Python Realtime runtime

`realtime_multimodal.py` performs the conversational path:

- Captures mono PCM audio through ALSA at the configured 24 kHz rate.
- Streams audio to the OpenAI Realtime WebSocket API.
- Uses server-side VAD for speech turn detection.
- Captures RealSense color frames and injects them periodically as image context.
- Buffers streamed audio and plays it through the selected speaker.
- Mutes/drains microphone input during assistant playback to reduce feedback.

The image interval and JPEG quality are fixed configuration values. The code does not yet implement a dynamic scene-change scheduler or a complete adaptive token-cost controller.

### 2.2 Vision and arm-control prototype

`vision_arm_control.py` captures color and depth frames, derives a center-pixel depth measurement, optionally creates a colorized depth image, and sends visual context to an OpenAI vision model. It maps recognized action labels to Unitree G1 arm action IDs and attempts an automatic release after successful actions.

Important limitations:

- The controller does not currently establish a validated 3D world model, collision map, or obstacle-avoidance planner.
- The action mapping is based on exact text labels; a calibrated confidence score and robust structured action schema are not implemented.
- The Unitree SDK is expected from a local installation path and requires the target robot/network environment.
- Arm actuation is now disabled by default and requires explicit `LAMIS_ENABLE_ARM_ACTUATION=true`. This opt-in is an additional guard, not a substitute for hardware interlocks, an emergency stop, workspace validation, or independent safety review.

### 2.3 TypeScript agent and Web4 layer

The TypeScript subsystem contains:

- `AgentLoop`: receives local agent input events and maintains an agent step cycle.
- `MemoryBuffer`: a bounded in-memory message window.
- `Web4EventBinding`: a local in-process event dispatcher in `src/web4`.
- `WebSocketProvider`: a separate WebSocket transport implementation.
- A tool registry interface in `AgentLoop`.

The current `AgentLoop.evaluate()` is a stub (including a simple ping/pong path); it does not call a reasoning model. Registered tools are stored but not dispatched. The local event binding is not a verified distributed relay, and the separate WebSocket provider is not yet integrated into the agent loop. These pieces should not be described as a working multi-agent fleet.

### 2.4 Web application

The repository also contains a Next.js application with authentication/UI components and Supabase client dependencies. This is a separate presentation/application layer from the Python hardware runtime. Its production build and TypeScript checks now run in CI.

## 3. Persistent contextual memory

The new `lamis.memory.SQLiteMemoryStore` provides:

- File-backed SQLite storage.
- Session isolation.
- Transactional message writes.
- Role validation and a maximum message size.
- Bounded, chronological context retrieval.
- Session deletion through `clear()`.
- Restrictive database-file permissions where supported.

The Realtime runtime stores completed user and assistant text transcripts, loads the most recent turns on startup, and appends them to the session instructions as quoted transcript context.

Privacy boundaries:

- Raw audio and camera frames are not persisted by this memory module.
- API credentials and actuator commands are not persisted.
- The default session ID is `default`; deployments serving multiple users/robots should set distinct `LAMIS_SESSION_ID` values.
- The database is local and is not encrypted by this implementation. Protect the host filesystem and define an operational retention/backup policy.
- This is a persistent transcript buffer, not GraphRAG, vector search, semantic recall, or a knowledge graph.

## 4. Whitepaper roadmap status

| Roadmap area | Repository assessment |
|---|---|
| Stable voice + periodic vision loop | Implemented in the Python runtime; physical deployment not revalidated by CI |
| Adaptive cost control | Partial foundations only; image interval/JPEG quality are static |
| Depth-aware interaction | Partial prototype; depth capture and center-distance measurement exist, but no validated spatial reasoning |
| Persistent contextual memory | Local SQLite transcript memory implemented in this branch; GraphRAG not implemented |
| Multi-robot coordination | Not implemented |
| Gesture/arm actuation | Separate hardware-dependent prototype; now disabled by default pending operator opt-in and hardware validation |

The README's historical runtime-cost estimate is not a current measured benchmark. Costs should be recalculated against the actual model, audio duration, image sampling rate, and deployment configuration before using it for budgeting.

## 5. Build, dependencies, and CI

The Python runtime depends on ALSA audio, RealSense, OpenCV, NumPy, python-dotenv, and WebSockets. The separate vision/arm prototype also uses the OpenAI Python SDK and a locally installed Unitree SDK.

The existing Realtime WebSocket call uses the `extra_headers` argument; the dependency is constrained to the compatible WebSockets major version rather than allowing an incompatible latest version.

CI now performs:

- Python 3.11 compilation of the runtime modules.
- Unit tests for SQLite persistence, context bounds, session isolation, validation, deletion, file permissions, and actuator configuration defaults.
- A Next.js production build and TypeScript check.

The workflows intentionally do not deploy to a robot or production host. Physical-device tests must be performed in a controlled lab with the correct hardware, SDK, credentials, and emergency-stop procedures.

## 6. Security findings

The default branch tracked a `.env.local` file. This branch removes it and supplies a placeholder-only `.env.example`, but deleting a file in a later commit does not remove it from Git history. Any real credentials previously committed must be rotated/revoked. A history rewrite is a separate coordinated operation and should not be performed casually on a shared repository.

## 7. Recommended next engineering steps

1. Add a typed Realtime event/session adapter and integration tests with mocked audio, camera, and WebSocket interfaces.
2. Add an operator-confirmation and confidence-gated action protocol, plus hardware-side limits and an emergency-stop verification checklist.
3. Implement adaptive frame sampling and explicit token/cost accounting with measurable budgets.
4. Add calibrated depth-to-3D coordinate transforms, sensor validation, and collision-aware planning before claiming spatial autonomy.
5. Decide whether the TypeScript agent is a local prototype or the canonical distributed agent. Then connect the model runtime, tool execution, persistent memory, authenticated transport, replay protection, and event validation.
6. Design fleet identity, coordination, telemetry, fault isolation, and safe-stop semantics before multi-robot operation.
7. Add retention controls, encryption-at-rest strategy, and per-user/per-robot memory namespaces before using transcript memory in shared deployments.

## 8. Validation boundary

Passing CI validates Python syntax/unit behavior and the Next.js/TypeScript build in a hosted runner. It does not validate microphone routing, RealSense calibration, Unitree motion behavior, live Realtime API compatibility, latency, safety, or cost on a physical robot.
