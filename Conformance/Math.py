from collections import Counter, deque
from typing import Dict, List, Optional, Tuple


class MacroLibrary:
    """
    Discovers and stores reusable multi-step action sequences (macros)
    from successful state transitions.
    """

    def __init__(self, max_macro_len: int = 4, min_support: int = 2):
        self.max_macro_len = max_macro_len
        self.min_support = min_support
        self.recent_actions: deque = deque(maxlen=max_macro_len)
        self.macro_counts: Counter = Counter()
        self.macro_rewards: Dict[Tuple[int, ...], float] = {}

    def observe_transition(
        self, action: int, state_changed: bool, reward: float
    ) -> None:
        if not state_changed and reward <= 0:
            self.recent_actions.clear()
            return

        self.recent_actions.append(action)
        seq = tuple(self.recent_actions)

        for length in range(2, len(seq) + 1):
            sub_seq = seq[-length:]
            self.macro_counts[sub_seq] += 1
            prev_best = self.macro_rewards.get(sub_seq, 0.0)
            self.macro_rewards[sub_seq] = max(prev_best, reward)

    def get_ranked_macros(self) -> List[Tuple[int, ...]]:
        """
        Returns discovered action macros ranked by reward and frequency.
        """
        valid = [
            seq
            for seq, count in self.macro_counts.items()
            if count >= self.min_support or self.macro_rewards.get(seq, 0.0) > 0
        ]
        valid.sort(
            key=lambda s: (self.macro_rewards.get(s, 0.0), self.macro_counts[s]),
            reverse=True,
        )
        return valid


class MacroExecutionQueue:
    """
    Executes a committed macro sequence step-by-step, aborting early
    if an action hits a dead end (no grid change).
    """

    def __init__(self):
        self.active_plan: deque = deque()

    def load_macro(self, macro: Tuple[int, ...]) -> None:
        self.active_plan = deque(macro)

    def has_pending(self) -> bool:
        return len(self.active_plan) > 0

    def pop_next(self) -> Optional[int]:
        return self.active_plan.popleft() if self.active_plan else None

    def abort(self) -> None:
        self.active_plan.clear()
