import asyncio
import json
import os
from typing import Any, Callable, Dict, List, Tuple

import websockets

from lamis_graph_memory import LAMISGraphMemory

OPENAI_REALTIME_URL = "wss://https://openai.com"

LAMIS_TOOLS = [
    {
        "type": "function",
        "name": "store_relational_memory",
        "description": "Store entities and relationships observed via camera or speech into persistent GraphRAG memory.",
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {"type": "string", "description": "Concise summary of the observation."},
                "triples": {
                    "type": "array",
                    "items": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 3,
                        "maxItems": 3,
                    },
                    "description": "List of [subject, predicate, object] triples.",
                },
            },
            "required": ["summary", "triples"],
        },
    },
    {
        "type": "function",
        "name": "query_relational_memory",
        "description": "Retrieve multi-hop relational context and past observations about people, objects, or locations.",
        "parameters": {
            "type": "object",
            "properties": {
                "query_text": {"type": "string"},
                "entities": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Key entity names to anchor 2-hop graph traversal.",
                },
            },
            "required": ["query_text", "entities"],
        },
    },
    {
        "type": "function",
        "name": "trigger_safe_gesture",
        "description": "Execute a pre-validated Unitree G1 arm gesture when confidence is high.",
        "parameters": {
            "type": "object",
            "properties": {
                "gesture_name": {
                    "type": "string",
                    "enum": ["wave", "nod", "point_forward", "open_palm_greet"],
                },
                "confidence": {"type": "number", "minimum": 0.0, "maximum": 1.0},
            },
            "required": ["gesture_name", "confidence"],
        },
    },
]


class LAMISRealtimeBridge:
    """
    Async bridge linking OpenAI Realtime voice/vision sessions with
    LAMIS GraphRAG memory and safety-gated Unitree actuation.
    """

    def __init__(
        self,
        memory: LAMISGraphMemory,
        embed_fn: Callable[[str], List[float]],
        arm_sdk_callback: Callable[[str], None],
        min_gesture_confidence: float = 0.85,
    ):
        self.memory = memory
        self.embed_fn = embed_fn
        self.arm_sdk_callback = arm_sdk_callback
        self.min_gesture_confidence = min_gesture_confidence
        self._obs_counter = 0

    async def handle_tool_call(self, name: str, args: Dict[str, Any]) -> str:
        if name == "store_relational_memory":
            self._obs_counter += 1
            chunk_id = f"live_obs_{self._obs_counter:04d}"
            summary = args["summary"]
            triples: List[Tuple[str, str, str]] = [
                (t[0], t[1], t[2]) for t in args.get("triples", []) if len(t) == 3
            ]
            embedding = self.embed_fn(summary)
            await self.memory.ingest_interaction(chunk_id, summary, embedding, triples)
            return json.dumps({"status": "stored", "chunk_id": chunk_id, "triple_count": len(triples)})

        if name == "query_relational_memory":
            q_emb = self.embed_fn(args["query_text"])
            context = await self.memory.retrieve_context(
                query_embedding=q_emb,
                query_entities=args.get("entities", []),
                top_k=3,
            )
            return json.dumps(context)

        if name == "trigger_safe_gesture":
            gesture = args["gesture_name"]
            confidence = float(args["confidence"])
            # Safety > Aesthetics: enforce strict confidence gate before physical actuation
            if confidence < self.min_gesture_confidence:
                return json.dumps({
                    "status": "blocked_by_safety_gate",
                    "reason": f"Confidence {confidence:.2f} below threshold {self.min_gesture_confidence:.2f}",
                })
            self.arm_sdk_callback(gesture)
            return json.dumps({"status": "executed", "gesture": gesture})

        return json.dumps({"error": f"Unknown tool: {name}"})

    async def run_session(self) -> None:
        api_key = os.environ["OPENAI_API_KEY"]
        headers = {
            "Authorization": f"Bearer {api_key}",
            "OpenAI-Beta": "realtime=v1",
        }

        async with websockets.connect(OPENAI_REALTIME_URL, additional_headers=headers) as ws:
            session_update = {
                "type": "session.update",
                "session": {
                    "modalities": ["audio", "text"],
                    "instructions": (
                        "You are LAMIS, an embodied AI robot. Use store_relational_memory "
                        "to remember people and objects, query_relational_memory for multi-hop "
                        "recall, and trigger_safe_gesture only when socially appropriate."
                    ),
                    "tools": LAMIS_TOOLS,
                    "tool_choice": "auto",
                },
            }
            await ws.send(json.dumps(session_update))

            async for raw_msg in ws:
                event = json.loads(raw_msg)
                if event.get("type") == "response.function_call_arguments.done":
                    call_id = event["call_id"]
                    fn_name = event["name"]
                    fn_args = json.loads(event["arguments"])

                    result_payload = await self.handle_tool_call(fn_name, fn_args)

                    await ws.send(
                        json.dumps({
                            "type": "conversation.item.create",
                            "item": {
                                "type": "function_call_output",
                                "call_id": call_id,
                                "output": result_payload,
                            },
                        })
                    )
                    await ws.send(json.dumps({"type": "response.create"}))
