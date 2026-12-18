from __future__ import annotations

import random
import time
from typing import TYPE_CHECKING

from ai.base_agent import BaseAgent

if TYPE_CHECKING:
    from engine.board import Board


class V0Random(BaseAgent):
    """Bot baseline v0: chọn ngẫu nhiên một nước đi hợp lệ."""

    def __init__(self, name: str | None = None, seed: int | None = None) -> None:
        super().__init__(name)
        self.seed = seed
        self._rng = random.Random(seed)

    def get_move(self, board: Board, time_limit: float = 2.0) -> tuple[int, int]:
        start_time = time.perf_counter()

        legal_moves = list(board.get_legal_moves())
        if len(legal_moves) == 0:
            raise ValueError("Không còn nước đi hợp lệ")

        row, col = self._rng.choice(legal_moves)
        elapsed = time.perf_counter() - start_time

        # v0 không duyệt cây tìm kiếm nên nodes=0, depth=0
        self._set_stats(nodes=0, depth=0, time=elapsed, score=0.0)
        return (int(row), int(col))
