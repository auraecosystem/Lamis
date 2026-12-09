import hashlib
import json
import random
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


@dataclass
class TransitionModel:
    """
    Online world model that learns action dynamics and reward signals
    purely from interaction inside novel ARC-AGI-3 environments.
    """

    transitions: Dict[Tuple[str, int], str] = field(default_factory=dict)
    action_effects: Dict[int, int] = field(default_factory=lambda: defaultdict(int))
    visited_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    dead_end_actions: Dict[str, set] = field(default_factory=lambda: defaultdict(set))

    @staticmethod
    def hash_grid(grid: np.ndarray) -> str:
        return hashlib.sha256(grid.tobytes()).hexdigest()[:16]

    def update(
        self,
        state_hash: str,
        action: int,
        next_state_hash: str,
        reward: float,
    ) -> None:
        self.visited_counts[next_state_hash] += 1
        if state_hash == next_state_hash and reward <= 0:
            # Action had no visible effect; mark as unproductive in this state
            self.dead_end_actions[state_hash].add(action)
        else:
            self.transitions[(state_hash, action)] = next_state_hash
            self.action_effects[action] += 1


class InteractiveARC3Agent:
    """
    Exploration-driven agent implementing the ARC-AGI-3 loop:
    Percept -> Plan -> Action -> Memory Update.
    """

    def __init__(self, available_actions: List[int], seed: int = 42):
        self.available_actions = available_actions
        self.rng = random.Random(seed)
        self.world_model = TransitionModel()
        self.trajectory: List[Dict[str, Any]] = []

    def percept(self, raw_obs: Any) -> Tuple[np.ndarray, str]:
        grid = np.asarray(raw_obs, dtype=np.int8)
        state_hash = self.world_model.hash_grid(grid)
        return grid, state_hash

    def plan_and_act(self, state_hash: str) -> int:
        dead_ends = self.world_model.dead_end_actions[state_hash]
        candidate_actions = [a for a in self.available_actions if a not in dead_ends]

        if not candidate_actions:
            candidate_actions = self.available_actions

        # 1. Prioritize actions never tried in the current state
        untried = [
            a
            for a in candidate_actions
            if (state_hash, a) not in self.world_model.transitions
        ]
        if untried:
            # Bias toward actions that historically caused state changes
            untried.sort(
                key=lambda a: self.world_model.action_effects[a], reverse=True
            )
            return untried[0]

        # 2. Otherwise, pick the action leading to the least-visited next state
        scored_actions = []
        for a in candidate_actions:
            next_hash = self.world_model.transitions.get((state_hash, a))
            visits = self.world_model.visited_counts.get(next_hash, 0)
            scored_actions.append((visits, self.rng.random(), a))

        scored_actions.sort()
        return scored_actions[0][2]

    def run_episode(self, env: Any, game_id: str, max_steps: int = 200) -> Dict[str, Any]:
        obs = env.reset()
        grid, state_hash = self.percept(obs)
        self.world_model.visited_counts[state_hash] += 1

        actions_taken: List[int] = []
        total_reward = 0.0
        solved = False

        for step in range(max_steps):
            action = self.plan_and_act(state_hash)
            next_obs, reward, done, info = env.step(action)
            next_grid, next_state_hash = self.percept(next_obs)

            self.world_model.update(state_hash, action, next_state_hash, reward)
            actions_taken.append(int(action))
            total_reward += float(reward)

            state_hash = next_state_hash
            if done:
                solved = bool(info.get("solved", reward > 0))
                break

        return {
            "game_id": game_id,
            "solved": solved,
            "steps": len(actions_taken),
            "total_reward": total_reward,
            "actions": json.dumps(actions_taken),
        }


class MockARC3Env:
    """
    Lightweight local simulator mimicking an ARC-AGI-3 interactive game
    (e.g., ls20) for offline testing before connecting the official SDK.
    """

    def __init__(self, grid_size: int = 8):
        self.grid_size = grid_size
        self.agent_pos = [0, 0]
        self.goal_pos = [grid_size - 1, grid_size - 1]

    def reset(self) -> np.ndarray:
        self.agent_pos = [0, 0]
        return self._render()

    def _render(self) -> np.ndarray:
        grid = np.zeros((self.grid_size, self.grid_size), dtype=np.int8)
        grid[self.goal_pos[0], self.goal_pos[1]] = 3
        grid[self.agent_pos[0], self.agent_pos[1]] = 1
        return grid

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, Dict[str, Any]]:
        # Actions: 0=Up, 1=Down, 2=Left, 3=Right, 4=Interact
        r, c = self.agent_pos
        if action == 0 and r > 0:
            r -= 1
        elif action == 1 and r < self.grid_size - 1:
            r += 1
        elif action == 2 and c > 0:
            c -= 1
        elif action == 3 and c < self.grid_size - 1:
            c += 1

        self.agent_pos = [r, c]
        solved = self.agent_pos == self.goal_pos
        reward = 1.0 if solved else 0.0
        return self._render(), reward, solved, {"solved": solved}


def build_submission(output_path: str = "submission.parquet") -> None:
    game_ids = [
        "ar25", "bp35", "cd82", "cn04", "dc22", "ft09", "g50t", "ka59",
        "lf52", "lp85", "ls20", "m0r0", "r11l", "re86", "s5i5", "sb26",
        "sc25", "sk48", "sp80", "su15", "tn36", "tr87", "tu93", "vc33", "wa30",
    ]

    records = []
    for gid in game_ids:
        # Replace MockARC3Env with the official ARC-AGI-3 SDK environment loader
        env = MockARC3Env(grid_size=8)
        agent = InteractiveARC3Agent(available_actions=[0, 1, 2, 3, 4])
        result = agent.run_episode(env, game_id=gid, max_steps=150)
        records.append(result)

    df = pd.DataFrame(records)
    df.to_parquet(output_path, index=False)
    print(f"Saved {len(df)} game trajectories to {output_path}")
    print(df[["game_id", "solved", "steps", "total_reward"]].head())


if __name__ == "__main__":
    build_submission("submission.parquet")
