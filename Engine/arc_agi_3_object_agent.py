import hashlib
import json
import random
from collections import deque, defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class GridObject:
    color: int
    pixels: Tuple[Tuple[int, int], ...]

    @property
    def size(self) -> int:
        return len(self.pixels)

    @property
    def centroid(self) -> Tuple[float, float]:
        rows = [p[0] for p in self.pixels]
        cols = [p[1] for p in self.pixels]
        return (round(sum(rows) / len(rows), 2), round(sum(cols) / len(cols), 2))


def extract_objects(grid: np.ndarray, background_color: int = 0) -> List[GridObject]:
    """
    Extracts 4-connected colored components from an ARC-AGI-3 grid.
    """
    rows, cols = grid.shape
    visited = np.zeros((rows, cols), dtype=bool)
    objects: List[GridObject] = []

    for r in range(rows):
        for c in range(cols):
            color = int(grid[r, c])
            if visited[r, c] or color == background_color:
                continue

            queue = deque([(r, c)])
            visited[r, c] = True
            pixels: List[Tuple[int, int]] = []

            while queue:
                cr, cc = queue.popleft()
                pixels.append((cr, cc))
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = cr + dr, cc + dc
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and not visited[nr, nc]
                        and int(grid[nr, nc]) == color
                    ):
                        visited[nr, nc] = True
                        queue.append((nr, nc))

            objects.append(GridObject(color=color, pixels=tuple(sorted(pixels))))

    return objects


@dataclass
class ObjectWorldModel:
    """
    Learns object-level action dynamics and builds a navigable state graph
    for shortest-path frontier exploration.
    """

    transitions: Dict[Tuple[str, int], str] = field(default_factory=dict)
    adjacency: Dict[str, List[Tuple[int, str]]] = field(default_factory=lambda: defaultdict(list))
    dead_end_actions: Dict[str, Set[int]] = field(default_factory=lambda: defaultdict(set))
    visited_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    action_causal_scores: Dict[int, float] = field(default_factory=lambda: defaultdict(float))
    controllable_colors: Dict[int, int] = field(default_factory=lambda: defaultdict(int))

    @staticmethod
    def hash_grid(grid: np.ndarray) -> str:
        return hashlib.sha256(grid.tobytes()).hexdigest()[:16]

    def record_step(
        self,
        prev_grid: np.ndarray,
        prev_hash: str,
        action: int,
        next_grid: np.ndarray,
        next_hash: str,
        reward: float,
    ) -> None:
        self.visited_counts[next_hash] += 1

        if prev_hash == next_hash and reward <= 0:
            self.dead_end_actions[prev_hash].add(action)
            return

        if (prev_hash, action) not in self.transitions:
            self.transitions[(prev_hash, action)] = next_hash
            self.adjacency[prev_hash].append((action, next_hash))

        # Compute object-level delta between prev_grid and next_grid
        prev_objs = extract_objects(prev_grid)
        next_objs = extract_objects(next_grid)

        prev_by_color: Dict[int, List[GridObject]] = defaultdict(list)
        next_by_color: Dict[int, List[GridObject]] = defaultdict(list)
        for obj in prev_objs:
            prev_by_color[obj.color].append(obj)
        for obj in next_objs:
            next_by_color[obj.color].append(obj)

        delta_events = 0
        all_colors = set(prev_by_color.keys()) | set(next_by_color.keys())
        for color in all_colors:
            p_set = {o.pixels for o in prev_by_color[color]}
            n_set = {o.pixels for o in next_by_color[color]}
            if p_set != n_set:
                delta_events += 1
                self.controllable_colors[color] += 1

        # Reward actions that cause clean, sparse object updates (typical of player avatars)
        if delta_events > 0:
            sparsity_bonus = 1.0 / delta_events
            self.action_causal_scores[action] += sparsity_bonus + max(0.0, reward * 5.0)


class ObjectCentricARC3Agent:
    """
    Interactive ARC-AGI-3 agent combining object-centric delta tracking
    with BFS frontier planning.
    """

    def __init__(self, available_actions: List[int], seed: int = 42):
        self.available_actions = available_actions
        self.rng = random.Random(seed)
        self.model = ObjectWorldModel()

    def _has_untried_actions(self, state_hash: str) -> bool:
        dead = self.model.dead_end_actions[state_hash]
        for a in self.available_actions:
            if a not in dead and (state_hash, a) not in self.model.transitions:
                return True
        return False

    def _bfs_to_frontier(self, start_hash: str) -> Optional[int]:
        """
        Finds the first action along the shortest known path to any state
        that still has untried, non-dead-end actions.
        """
        queue = deque([(start_hash, None)])
        seen = {start_hash}

        while queue:
            curr_hash, first_action = queue.popleft()
            if curr_hash != start_hash and self._has_untried_actions(curr_hash):
                return first_action

            for action, nxt_hash in self.model.adjacency.get(curr_hash, []):
                if nxt_hash not in seen:
                    seen.add(nxt_hash)
                    queue.append((nxt_hash, action if first_action is None else first_action))

        return None

    def select_action(self, state_hash: str) -> int:
        dead = self.model.dead_end_actions[state_hash]
        valid_actions = [a for a in self.available_actions if a not in dead]
        if not valid_actions:
            valid_actions = list(self.available_actions)

        # 1. Try unexplored actions in the current state, ranked by causal object score
        untried = [a for a in valid_actions if (state_hash, a) not in self.model.transitions]
        if untried:
            untried.sort(
                key=lambda a: (self.model.action_causal_scores[a], self.rng.random()),
                reverse=True,
            )
            return untried[0]

        # 2. Navigate via shortest path to the nearest state with untried actions
        frontier_action = self._bfs_to_frontier(state_hash)
        if frontier_action is not None:
            return frontier_action

        # 3. Fallback: pick transition leading to the least-visited state
        candidates = []
        for a in valid_actions:
            nxt = self.model.transitions.get((state_hash, a), state_hash)
            candidates.append((self.model.visited_counts[nxt], self.rng.random(), a))
        candidates.sort()
        return candidates[0][2]

    def solve_game(self, env: Any, game_id: str, max_steps: int = 250) -> Dict[str, Any]:
        obs = np.asarray(env.reset(), dtype=np.int8)
        state_hash = self.model.hash_grid(obs)
        self.model.visited_counts[state_hash] += 1

        actions_log: List[int] = []
        total_reward = 0.0
        solved = False

        for _ in range(max_steps):
            action = self.select_action(state_hash)
            next_obs, reward, done, info = env.step(action)
            next_grid = np.asarray(next_obs, dtype=np.int8)
            next_hash = self.model.hash_grid(next_grid)

            self.model.record_step(obs, state_hash, action, next_grid, next_hash, float(reward))

            actions_log.append(int(action))
            total_reward += float(reward)
            obs, state_hash = next_grid, next_hash

            if done:
                solved = bool(info.get("solved", reward > 0))
                break

        dominant_avatar_color = (
            max(self.model.controllable_colors.items(), key=lambda kv: kv[1])[0]
            if self.model.controllable_colors
            else None
        )

        return {
            "game_id": game_id,
            "solved": solved,
            "steps": len(actions_log),
            "total_reward": total_reward,
            "discovered_avatar_color": dominant_avatar_color,
            "actions": json.dumps(actions_log),
        }


class ARC3SDKAdapter:
    """
    Unified wrapper supporting either the official `arc_agi_3` SDK or a local
    fallback environment so the pipeline runs seamlessly in Kaggle notebooks.
    """

    def __init__(self, game_id: str):
        self.game_id = game_id
        self._env = self._load_env(game_id)

    @staticmethod
    def _load_env(game_id: str) -> Any:
        try:
            import arc_agi_3  # Official competition SDK when running in Kaggle runtime
            return arc_agi_3.make(game_id)
        except ImportError:
            return _LocalFallbackEnv(game_id)

    @property
    def action_space(self) -> List[int]:
        if hasattr(self._env, "action_space") and hasattr(self._env.action_space, "n"):
            return list(range(self._env.action_space.n))
        return getattr(self._env, "available_actions", [0, 1, 2, 3, 4])

    def reset(self) -> np.ndarray:
        out = self._env.reset()
        return out[0] if isinstance(out, tuple) else out

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, Dict[str, Any]]:
        res = self._env.step(action)
        if len(res) == 5:
            obs, reward, terminated, truncated, info = res
            return obs, float(reward), bool(terminated or truncated), info
        obs, reward, done, info = res
        return obs, float(reward), bool(done), info


class _LocalFallbackEnv:
    """
    Local multi-object puzzle environment for offline verification.
    """

    def __init__(self, game_id: str, size: int = 10):
