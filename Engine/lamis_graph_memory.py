import asyncio
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import networkx as nx
import numpy as np


@dataclass
class MemoryChunk:
    chunk_id: str
    text: str
    embedding: np.ndarray
    timestamp: float = field(default_factory=time.time)
    entities: List[str] = field(default_factory=list)


class LAMISGraphMemory:
    """
    Hybrid GraphRAG Contextual Memory for LAMIS (Phase 4).
    Combines dense vector similarity (S_vec) with 2-hop knowledge graph
    proximity (S_graph) based on Parihar et al. (Scientific Reports, 2026).
    """

    def __init__(self, fusion_lambda: float = 0.6, max_hops: int = 2):
        self.fusion_lambda = fusion_lambda
        self.max_hops = max_hops
        self.chunks: Dict[str, MemoryChunk] = {}
        self.graph = nx.DiGraph()

    @staticmethod
    def _cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return float(np.dot(vec_a, vec_b) / (norm_a * norm_b))

    async def ingest_interaction(
        self,
        chunk_id: str,
        text: str,
        embedding: List[float],
        triples: List[Tuple[str, str, str]],
    ) -> None:
        """
        Asynchronously stores a spoken/visual observation and updates the
        relational knowledge graph with (subject, predicate, object) triples.
        """
        emb_array = np.array(embedding, dtype=np.float32)
        entities = set()

        for subj, pred, obj in triples:
            subj_norm = subj.strip().lower()
            obj_norm = obj.strip().lower()
            entities.update([subj_norm, obj_norm])

            self.graph.add_node(subj_norm)
            self.graph.add_node(obj_norm)
            self.graph.add_edge(
                subj_norm,
                obj_norm,
                relation=pred.strip().lower(),
                chunk_id=chunk_id,
                timestamp=time.time(),
            )

        self.chunks[chunk_id] = MemoryChunk(
            chunk_id=chunk_id,
            text=text,
            embedding=emb_array,
            entities=list(entities),
        )

    def _compute_graph_score(
        self, chunk: MemoryChunk, query_entities: List[str]
    ) -> float:
        """
        Computes S_graph(c | q) = max_{v in c} sum_{u in N_k(v)} exp(-d_G(v, u))
        restricted to entities linked to the active query.
        """
        if not chunk.entities or not query_entities:
            return 0.0

        undirected = self.graph.to_undirected()
        normalized_q_entities = [
            e.strip().lower() for e in query_entities if e.strip().lower() in undirected
        ]
        if not normalized_q_entities:
            return 0.0

        max_score = 0.0
        for v in chunk.entities:
            if v not in undirected:
                continue
            lengths = nx.single_source_shortest_path_length(
                undirected, v, cutoff=self.max_hops
            )
            node_score = sum(
                np.exp(-dist)
                for u, dist in lengths.items()
                if u in normalized_q_entities
            )
            if node_score > max_score:
                max_score = node_score

        return float(np.tanh(max_score))

    async def retrieve_context(
        self,
        query_embedding: List[float],
        query_entities: List[str],
        top_k: int = 3,
    ) -> Dict[str, List[str]]:
        """
        Executes hybrid retrieval S_hyb = lambda * S_vec + (1 - lambda) * S_graph
        and returns top-K memory chunks plus active 2-hop relational triples.
        """
        q_vec = np.array(query_embedding, dtype=np.float32)
        scored_chunks: List[Tuple[float, MemoryChunk]] = []

        for chunk in self.chunks.values():
            s_vec = self._cosine_similarity(q_vec, chunk.embedding)
            s_graph = self._compute_graph_score(chunk, query_entities)
            s_hyb = (self.fusion_lambda * s_vec) + (
                (1.0 - self.fusion_lambda) * s_graph
            )
            scored_chunks.append((s_hyb, chunk))

        scored_chunks.sort(key=lambda item: item[0], reverse=True)
        top_chunks = [c.text for _, c in scored_chunks[:top_k]]

        subgraph_triples: List[str] = []
        undirected = self.graph.to_undirected()
        for ent in query_entities:
            ent_norm = ent.strip().lower()
            if ent_norm in undirected:
                neighbors = nx.single_source_shortest_path_length(
                    undirected, ent_norm, cutoff=self.max_hops
                ).keys()
                sub = self.graph.subgraph(neighbors)
                for u, v, data in sub.edges(data=True):
                    subgraph_triples.append(f"({u}) -[{data['relation']}]-> ({v})")

        return {
            "retrieved_memories": top_chunks,
            "relational_triples": list(dict.fromkeys(subgraph_triples))[:10],
        }
