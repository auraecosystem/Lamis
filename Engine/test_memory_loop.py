import asyncio
from lamis_graph_memory import LAMISGraphMemory


async def main():
    memory = LAMISGraphMemory(fusion_lambda=0.6, max_hops=2)

    await memory.ingest_interaction(
        chunk_id="obs_001",
        text="Alex placed the blue toolbox next to the Unitree charging dock.",
        embedding=[0.82, 0.15, 0.44, 0.10],
        triples=[
            ("Alex", "placed", "blue toolbox"),
            ("blue toolbox", "located_next_to", "Unitree charging dock"),
        ],
    )

    await memory.ingest_interaction(
        chunk_id="obs_002",
        text="Sarah mentioned she needs the torque wrench inside the blue toolbox.",
        embedding=[0.40, 0.78, 0.21, 0.55],
        triples=[
            ("Sarah", "needs", "torque wrench"),
            ("torque wrench", "inside", "blue toolbox"),
        ],
    )

    # Multi-hop query: "Where is the item Sarah needs?"
    context = await memory.retrieve_context(
        query_embedding=[0.45, 0.72, 0.25, 0.50],
        query_entities=["Sarah"],
        top_k=2,
    )

    print("Retrieved Memories:", context["retrieved_memories"])
    print("2-Hop Graph Context:", context["relational_triples"])


if __name__ == "__main__":
    asyncio.run(main())
