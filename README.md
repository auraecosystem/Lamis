# LAMIS — Large Multimodal System

> **Explore the LAMIS NOTEBOOK:** research, discoveries, architecture, capabilities, memory setup, testing, developer guides, images, and an interactive safe playground.

- 🌐 [Official project website](https://auraecosystem.github.io/Lamis/)
- 📓 [Open the LAMIS NOTEBOOK](https://auraecosystem.github.io/Lamis/notebook/)
- 🧪 [Try the interactive playground](https://auraecosystem.github.io/Lamis/notebook/playground/)
- 📚 [Read the full technical Notebook](docs/NOTEBOOK.md)

The Notebook labels implemented code, prototypes, unverified hardware paths, and planned work separately. The playground is a browser-only simulation and cannot operate a robot.

---

[id=lamis-whitepaper](https://www.nature.com/articles/s41598-026-47145-x)
![](https://www.nature.com/articles/s41598-026-47145-x)

[🤖 LAMIS — LARGE MULTIMODAL SYSTEM](https://gemini.google.com/Whitepaper-2026-Edition)]

[![Licence](https://img.shields.io/badge/license-MIT-green)](LICENSE) 
[![Python Version](https://img.shields.io/badge/python-3.11-blue)](https://www.python.org/) [![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](#)

[](https://creatoroftheyear.live/play/seriki_yakub#)]

---
# README

## whitepaper 

 **LAMIS** (Large Multimodal System), an open-source embodied AI framework developed by auraecosystem.

### Key Highlights
 * **Core Concept:** LAMIS provides real-time voice, vision, and autonomous decision-making for physical robots (such as the Unitree G1 quadruped).
 * **Key Features:** Features streaming audio input/output, periodic visual context ingestion, safety-first gesture actuation, and cost-optimized operation.
 * **Modes of Operation:** Supports Conversational Mode (voice + vision), Gesture Command Mode (voice-triggered gestures), and Autonomous Social Mode (visual gesture recognition without voice).
 * **Hardware/Software Stack:** Integrates with Intel RealSense D435i depth cameras, Unitree G1 Arm SDK, Python 3.11, and OpenAI's Realtime API.


## 📖 Executive Summary

LAMIS (Large Multimodal System) is an advanced AI framework that **empowers physical robots with real-time voice, vision, and autonomous decision-making**. Unlike traditional programmable robots, LAMIS integrates continuous multimodal perception, cognitive processing, and safe actuation to enable truly embodied intelligence.

**Key Value Proposition:**

- Real-time multimodal perception
- Autonomous social interactions
- Safety-first robotic actuation
- Cost-optimized operation for sustained deployment

- [f6330dcb-fab5-4d4d-8270-98c27cbfb1df](https://rdcu.be/KK6tscKUhMQa)

![](https://www.nature.com/articles/s41598-026-47145-x)

---

## 🌍 Vision & Mission

**Vision:** Transform robots from mechanical tools into **contextually aware, socially intelligent agents**.  

**Mission:** Deliver a scalable system for robotics startups, research labs, and AI integrators that combines **voice, vision, and action** in a seamless, safe, and interactive loop.

[paperweb/gpu](https://www.nature.com/articles/s41598-026-47145-x)

---

[](https://www.nature.com/articles/s41598-026-47145-x)

[🧠](https://www.jotform.com/share/ODQ3NE41R1ZScFJrSU5Nc29PVWg4VThIb1dFckdDZlZUaEJuS09aeFJOdkNoQ3c2ODVJUGRaeHVrTm9uV1RtUWhENW01RVVaWGMwTnA0NEVXQkg4bWFjb2FKcTQ4L0lPc0xDSEZQVVJVSm5QSkw4enQ4eEFZNFM1bW9BY1pvNFI=)

[ Core Technology](https://www.nature.com/articles/s41598-026-47145-x)

LAMIS is **not just a speech recognition or vision system**. It is a **continuous multimodal cognition engine**.

```bash
kaggle competitions submit -c arc-prize-2026-arc-agi-3 -f submission.parquet -k auraecosystem/<modelhai> -v <VERSION> -m "Message"

kaggle competitions submit -c arc-prize-2026-arc-agi-3 -f submission.parquet -k web4app/<web4app> -v <VERSION> -m "Message"
```

```index.html
<div style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem' }}>
  <div style={{ flex: 1 }}>
    <p>
      Traditionally, to measure AI, static benchmarks have been the yardstick.
      These work well for evaluating LLMs and AI reasoning systems. However, to evaluate frontier AI agent systems, we
      need new tools that measure:
    </p>
    <ul>
      <li>Exploration</li>
      <li>Percept → Plan → Action</li>
      <li>Memory</li>
      <li>Goal Acquisition</li>
      <li>Alignment</li>
    </ul>
    <p>
      By building agents that can play ARC-AGI-3, you're directly contributing
      to the frontier of AI research. <br /><br /> Learn more about{' '}
      <a href="https://arcprize.org/arc-agi/3">ARC-AGI-3</a>.
    </p>
    </div>
    <div style={{ flex: 1, textAlign: 'center' }}>
    <img src="https://mintcdn.com/arcprizefoundation/sx3SsV7kmM_q56IF/images/Ls20Human.gif?s=f6330dcb-fab5-4d4d-8270-98c27cbfb1df" alt="Human playing LS20" width="512" height="512" data-path="images/Ls20Human.gif" />
    <p>
      Can you build an agent to beat{' '}
      <a href="https://arcprize.org/tasks/ls20">this game</a>?https://mintcdn.com/arcprizefoundation/sx3SsV7kmM_q56IF/images/Ls20Human.gif?s=f6330dcb-fab5-4d4d-8270-98c27cbfb1df
    </p>
    </div>
    </div>
    [!](https://creatoroftheyear.live/play/seriki_yakub)
```
### Features

- 🎙️ Streaming voice input & output
- 🎥 Periodic visual context ingestion
- 🦾 AI-triggered physical actuation
- 👀 Autonomous visual-only reactions
- ⚡ Fully async, non-blocking architecture
- 💰 Real-time token cost awareness
- 🛡 Safety-first actuation protocols

**Operational Loop:**

```Mdown
Observe → Interpret → Decide → Act → Continue
```

---

#### 🏗 System Architecture

```svg
Audio In  ─┐
├──► LAMIS Multimodal Engine ───► Audio Out
Vision In ─┘               │
▼
Decision Layer
│
▼
Physical Actuation

```

##### Layer Breakdown

| Layer | Function |
|-------|---------|
| Perception | Audio + Video capture (USB Mic, RealSense D435i) |
| Cognition | LAMIS Realtime Multimodal AI |
| Decision | Function-calling + gesture classification |
| Actuation | Unitree G1 Arm SDK |
| Feedback | Voice + gesture + contextual dialogue |

---

###### 🖥 Hardware & Software Specifications

| Component | Specification |
|-----------|---------------|
| Robot Base | Unitree G1 Quadruped |
| CPU | Intel i7-12700H / Jetson Orin |
| GPU | RTX 3070 / Orin GPU |
| Vision Sensor | Intel RealSense D435i |
| Microphone | USB Omnidirectional |
| Connectivity | Wi-Fi 6 / Ethernet |
| Power | 12V Li-ion Battery |
| Actuation | 12 Servos + Arm SDK |
| Software Stack | Python 3.11, LAMIS Realtime, OpenAI Realtime API |

```bash
kaggle competitions submit -c arc-prize-2026-arc-agi-3 -f submission.parquet -k auraecosystem/<NOTEBOOK> -v <VERSION> -m "Message"
```


---

<img width="1577" height="860" alt="image" src="https://github.com/user-attachments/assets/79af21bc-128a-440a-955c-c0c57b756d63" />


# 👁️ Modes of Operation

1️⃣ **Conversational Mode** – Voice-driven interaction with periodic visual awareness.  
2️⃣ **Gesture Command Mode** – Voice triggers gestures with safe, automatic arm releases.  
3️⃣ **Autonomous Social Mode** – Visual gesture recognition without voice; confidence-based actuation ensures safety.

---
<img width="1358" height="782" alt="image" src="https://github.com/user-attachments/assets/8ef6ae73-ccc0-4083-9410-e41b566ef184" />


## 💰 Cost & Efficiency

**Estimated Runtime Cost (2025):** ~$120/hour  

**Breakdown:**

- Audio streaming → majority
- Vision streaming → minor

**Optimization Strategies:**

- Dynamic image intervals
- JPEG quality adjustment
- Silence-aware audio throttling
- Conditional vision activation

---
<img width="1200" height="829" alt="image" src="https://github.com/user-attachments/assets/495feb68-a566-4959-8c87-3f041df96628" />


### 🛡 Safety Principles

- High-confidence gesture execution only
- Automatic arm release mechanism
- No ambiguous actuation
- USB audio for echo isolation

**Motto:** Safety > Aesthetics

---
If •
<img width="1024" height="948" alt="image" src="https://github.com/user-attachments/assets/d0d19daa-c3c1-40e7-9fc1-d51a410c989c"/>

## 🧩 Strategic Applications

- AI receptionists & retail robots  
- Hospital aides & companion robots  
- Museum interactive guides  
- Research platforms for Human-Robot Interaction (HRI)  

---

#### 🔮 Product Roadmap

| Phase | Milestone |
|-------|-----------|
| 1 | Stable Multimodal Loop ✅ Complete |
| 2 | Adaptive Cost Control (dynamic streaming, silence optimization) |
| 3 | Depth-Aware Interaction (RealSense depth, spatial reasoning) |
| 4 | Persistent Contextual Memory |
| 5 | Multi-Robot Coordination & Fleet Behavior |

---

##### 🎯 Target Audience

- Robotics startups & AI integrators  
- Academic research labs  
- Human-Robot Interaction (HRI) researchers  
- Advanced robotics developers & enthusiasts  

---

###### 🚀 Positioning Statement

LAMIS is **not a chatbot**.  

LAMIS is **embodied intelligence** — a leap beyond software into real-world autonomous presence.  

Embodied intelligence transforms human-robot interaction and sets the foundation for future multimodal AI ecosystems.

---

## Persistent Contextual Memory (Phase 4 foundation)

The conversational runtime now stores **text transcripts only** in a local SQLite database. Recent turns are loaded at startup and supplied as bounded conversation context; new user and assistant transcripts are appended as the session runs.

Configure these optional environment variables:

- `LAMIS_MEMORY_PATH`: database path (default: `~/.local/share/lamis/memory.sqlite3`).
- `LAMIS_SESSION_ID`: memory namespace (default: `default`). Use a different value to isolate robots, users, or deployments.

The store uses SQLite transactions, per-session isolation, a bounded context window, and restrictive database-file permissions where supported. It does **not** store camera frames, audio payloads, API credentials, or actuator commands. This is a durable local-memory foundation, not a GraphRAG implementation.

Copy `.env.example` to `.env.local`, set `OPENAI_API_KEY`, then run:

```bash
python -m pip install -r requirements.txt
python main.py --mode conversational
```

Only conversational mode is currently wired to the root CLI. Gesture actuation and autonomous visual-only operation still require hardware-specific validation before they should be presented as production-ready modes.

# 📑 References

1. OpenAI Realtime API Documentation  
2. Unitree G1 SDK Reference  
3. Intel RealSense D435i Technical Guide  
4. Research on Human-Robot Interaction (HRI)
   
```bash
https://github.com/AnswerDotAI/fasthtml-example/tree/main/00_game_of_life
cd 00_game_of_life
```
---

## 🔗 Links

- [LAMIS Repository](#)  
- [Unitree G1 Official](https://www.unitree.com/)  
- [Intel RealSense](https://www.intelrealsense.com/)  
  [LASMI]([https://fastht.ml](https://www.nature.com/articles/s41598-026-47145-x#Figa))
[lamis website](https://www.nature.com/articles/s41598-026-47145-x#Figa#)
---

*© 2026 LAMIS — Large Multimodal System. All Rights Reserved.*

**✨ Meet LAMIS — Your Robot's New Soul ✨**

Imagine a robot that doesn’t just follow commands… but truly *sees* you, *hears* your tone, understands the moment, and responds with gentle intelligence.  

That’s **LAMIS** — the **Large Multimodal System** built to bring **embodied AI** to life. 🤖💖

LAMIS weaves together real-time voice, vision, and safe physical action into one seamless, thoughtful loop. Whether it’s greeting visitors with warmth, assisting in a home or hospital, or exploring playful interactions — LAMIS turns cold hardware into something almost *alive*.

🌟 **What makes it special?**
- Streaming voice conversations with emotional awareness 🎙️
- Continuous visual understanding of its surroundings 👀
- Smart, safety-first movements and gestures 🦾
- Built for real-world robots like the Unitree G1, with cost-aware intelligence

It’s not just another AI tool. It’s a bridge between digital minds and the physical world — crafted with care for robotics enthusiasts, researchers, and dreamers building the future of human-robot companionship.

If you’ve ever wished robots could be kinder, more aware, and genuinely interactive… LAMIS is that dream in motion. ❤️

🔗 Check it out: [github.com/auraecosystem/Lamis](https://github.com/auraecosystem/Lamis)

Who else is excited to see robots with a heart? Drop a ❤️ or tag a robotics friend! 🚀


### paper 
```mkdn
# Get paper metadata
curl "https://arxiv.gg/api/v1/papers/1706.03762"
curl”https://www.nature.com/articles/s41598-026-47145-x#Figa”
curl “https://rdcu.be/KK6tscKUhMQa”
# Search papers (keyword)
curl "https://arxiv.gg/api/v1/search?q=transformer&limit=10"

# Semantic search (requires embeddings)
curl "https://arxiv.gg/api/v1/search/semantic?q=attention+mechanism&limit=10"

# Fetch paper with embedding generation
curl -X POST "[https://arxiv.gg](https://rdcu.be/KK6tscKUhMQa/api/v1/papers/2301.00001/fetch?embedding=true")

# Generate embedding for a paper
curl -X POST "https://arxiv.gg/api/v1/papers/1706.03762/embeddings"

# Get citation graph
curl "https://arxiv.gg/api/v1/papers/1706.03762/graph"

# Export as BibTeX
curl "https://arxiv.gg/api/v1/papers/1706.03762/export/bibtex"
```

# Deep Dive into the LAMIS 

## Architecture & Features

LAMIS (*Large Multimodal System*) goes beyond standard software chatbots by serving as a **continuous multimodal cognition engine** for hardware.

### 1. Operational Loop

The system operates on a continuous, 
real-time cycle:

```dm
\text{Observe} \longrightarrow \text{Interpret} \longrightarrow \text{Decide} \longrightarrow \text{Act} \longrightarrow \text{Continue}
```
* **Observe & Interpret:** 

Captures real-time streaming audio via USB microphone and periodic visual frames via an Intel RealSense D435i depth camera.

 * **Decide:** Processes inputs using the OpenAI Realtime API for conversational intelligence alongside function-calling for gesture classification.

 * **Act:** Executes physical movements using the Unitree G1 Arm SDK.

# Operational Modes

1. * **Conversational Mode:** Voice-driven interaction paired with dynamic visual awareness.
 2. **Gesture Command Mode:** Voice inputs trigger specific physical gestures, featuring automatic arm release mechanisms for safety.
 3. **Autonomous Social Mode:** Fully visual gesture recognition that triggers responses without needing voice commands, using confidence thresholds before actuating.
### 3. Safety & Cost Optimization
 * **Safety Principles:** Built on a *"Safety > Aesthetics"* philosophy. It uses high-confidence gesture execution only, automatic arm releases, and echo-isolated USB audio to prevent accidental movement.
 * **Cost Efficiency:** Running real-time multimodal models continuously can cost around **$120/hour**. To optimize this,
   
## LAMIS uses:

   * Dynamic image sampling intervals and JPEG quality adjustments.
   * Silence-aware audio throttling.
   * Conditional vision activation.

### 4. Hardware & Software Requirements

| Component | Specification |
|---|---|
| **Robot Base** |Unitree G1 Quadruped |
| **Compute** | Intel i7-12700H / Jetson Orin with RTX 3070 / Orin GPU |
| **Sensors** | Intel RealSense D435i, USB Omnidirectional Mic |
| **Software** | Python 3.11, OpenAI Realtime API, Unitree G1 Arm SDK |

### 5. Roadmap

Current development includes moving from a stable multimodal loop toward depth-aware spatial reasoning, persistent contextual memory, and multi-robot fleet coordination.

# RESOURCES

Here is a simple example of a **.dm** (Dream Maker) script for BYOND. It defines a basic world, a player mob with a health variable, and a custom command (verb) to check status:

# Run this command:
```bash
gemini mcp add --transport http kaggle 
gemini Mcp add —-transport http aurapaper
cd https://rdcu.be/KK6tscKUhMQa
cd https://www.nature.com/articles/s41598-026-47145-x#Figa
```
# Or add this to your 


```~/.kaggle/settings.jsonld file:
{
    "mcpServers": {
        "kaggle": {
            "httpUrl": "https://www.kaggle.com/mcp"
        }
    }
}
// Define global world setting
world
    fps = 30
    view = 6
    turf = /turf/floor
// Define basic environment turfs
turf
    floor
        icon = 'icons.dmi'
        icon_state = "floor"
    wall
        icon = 'icons.dmi'
        icon_state = "wall"
        density = 1 // Prevents entities from walking through

// Define the player mob and attributes
mob
    icon = 'icons.dmi'
    icon_state = "player"
    
    var/hp = 100
    var/max_hp = 100

    // Custom verb command usable in-game
    verb/check_status()
        set category = "Commands"
        set desc = "Displays your current health status."
        
        src << "Your current HP is [hp]/[max_hp]."

    // Automatically called when a player logs in
    Login()
        ..()
        src << "Welcome to the world!"

```

### Key DM Syntax Concepts:

 * **Indentation:** BYOND relies strictly on tab indentation to define block scope and object hierarchies (world, turf, mob, var, verb).
 
 * **Tree Structure:** Objects inherit pathing like /turf/floor or /mob/player.

 * **Output Operator (<<):** Used to send text messages directly to your a player's client console (e.g., src << "Text").

# Run this command:
```bash
/mcp auth kaggle
```
# Or, for token authentication:

```.gemini/settings.json
{
    "mcpServers": {
        "kaggle": {
            "transport": "http",
            "httpUrl": "https://www.kaggle.com/mcp",
            "headers": {
                "Authorization": "Bearer <YOUR_TOKEN>"
            }
        }
    },
}
```

# Run this command:
```bash
/mcp auth kaggle
```
# Or, for token authentication:
```json
{
    "mcpServers": {
        "kaggle": {
            "transport": "http",
            "httpUrl": "https://www.kaggle.com/mcp",
            "headers": {
                "Authorization": "Bearer <YOUR_TOKEN>"
            }
        }
    },
}
```    
Assuming you want a consolidated technical summary and documentation guide for the updated **LAMIS** whitepaper and its associated developer tools:

---

### 1. Core Framework Architecture

**LAMIS** (Large Multimodal System) is an open-source embodied AI engine developed by **Aura Ecosystem**. It bridges cloud-based multimodal reasoning with physical robotic actuators.
```dmg
$$\text{Observe} \ \text{Interpret} \longrightarrow \text{Decide} \longrightarrow \text{Act} \longrightarrow \text{Continue}$$
```
* **Perception:** Low-latency audio capture via omnidirectional USB microphones paired with periodic RGB-D frame ingestion via an Intel RealSense D435i camera.
* **Cognition & Decision:** Bidirectional streaming audio and image context processing using OpenAI's Realtime API, using structured function calling to select physical action primitives.
* **Actuation:** Motor control executed through the Unitree G1 Arm SDK with automatic arm-release safety mechanisms.

### Operational Modes

* **Conversational Mode:** Bidirectional speech interaction with dynamic visual awareness.
* **Gesture Command Mode:** Spoken commands trigger physical gestures with safety-monitored arm releases.
* **Autonomous Social Mode:** Vision-only human presence and gesture detection triggering physical actions based on model confidence scores ($\ge 85\%$).

---

### 2. Hardware & Infrastructure Specifications

| Component | Specification |
| --- | --- |
| **Robotic Platform** | Unitree G1 Quadruped (12 Servos + Arm SDK) |
| **Compute Board** | Intel i7-12700H or NVIDIA Jetson Orin |
| **GPU Acceleration** | NVIDIA RTX 3070 Mobile / Orin GPU |
| **Sensors** | Intel RealSense D435i Depth Camera, USB Omnidirectional Mic |
| **Software Stack** | Python 3.11, OpenAI Realtime API, Unitree G1 SDK |

---

### 3. ARC-AGI-3 & Benchmark Integration

LAMIS integrates agent evaluation protocols tailored for frontier AI benchmarks like **ARC-AGI-3** (testing exploration, percept-plan-action loops, spatial reasoning, and memory).

**Kaggle Submission Command:**

```bash
kaggle competitions submit -c arc-prize-2026-arc-agi-3 \
  -f submission.parquet \
  -k auraecosystem/<NOTEBOOK> \
  -v <VERSION> \
  -m "Submission message"

```

---

### 4. Developer Tools & API Extensions

#### Kaggle Model Context Protocol (MCP) Setup

Configure the Kaggle MCP endpoint to enable agentic competition workflows:

```json
{
  "mcpServers": {
    "kaggle": {
      "transport": "http",
      "httpUrl": "https://www.kaggle.com/mcp",
      "headers": {
        "Authorization": "Bearer <YOUR_TOKEN>"
      }
    }
  }
}

```

#### arXiv REST API Endpoints

Access paper metadata, semantic search, citation graphs, and BibTeX exports programmatically:

```mkdn
# Fetch paper metadata
curl "https://arxiv.gg/api/v1/papers/1706.03762"
curl “https://www.nature.com/articles/s41598-026-47145-x“
# Semantic search across research papers
curl "https://arxiv.gg/api/v1/search?qsemantic=embodied+multimodal+robotics&limit=10"
curl “https://www.nature.com/articles/s41598-026-47145-x#Figa“
# Citation graph retrieval
curl "https://arxiv.org/api/v1/papers/1706.03762/graph"

```

#### BYOND Dream Maker (.dm) Game Scripting Syntax

For simulated world environments, the Dream Maker engine relies on strict tab indentation, object hierarchies, and console output streaming:

```dmi
world
    fps = 30
    view = 6
    turf = /turf/floor

mob
    var/hp = 100
    var/max_hp = 100

    verb/check_status()
        set category = "Commands"
        src << "Your current HP is [hp]/[max_hp]."

```

<a href="https://daily.dev/webfourapplication"><img src="https://api.daily.dev/devcards/v2/mIrC3lJHqAvqNKsjGw9w0.png?type=default&r=6hw" width="356" alt="web4's Dev Card"
/>
     
![AUTHOR](https://creatoroftheyear.live/play/seriki_yakub)

[](href=“https://ty1yf59s.r.ap-south-1.awstrack.me/L0/)

### Physical actuation safety

The vision/arm controller is a separate hardware-dependent path. Physical arm actuation is **disabled by default**. The operator must explicitly set `LAMIS_ENABLE_ARM_ACTUATION=true` after checking the robot, SDK, emergency stop, and workspace. Without that opt-in, the vision controller runs analysis-only and refuses arm commands. This guard is a conservative default, not a substitute for independent hardware interlocks or a validated confidence-gating policy.

### Vision-to-action safety gate

The vision arm controller now requires a strict JSON decision containing exactly `action`, `confidence`, and `reason`. The action must match the controller allowlist, and actionable decisions must meet `LAMIS_MIN_ACTION_CONFIDENCE` (default `0.95`). The deployment must separately opt in with `LAMIS_ENABLE_ARM_ACTUATION=true`, and per-action operator confirmation is required by default through `LAMIS_REQUIRE_ACTION_APPROVAL=true`. The confirmation phrase is specific to the requested action. Invalid, ambiguous, low-confidence, or unapproved decisions are rejected. This software gate does not replace robot-side safety interlocks, emergency-stop testing, collision checking, or supervised hardware validation.
