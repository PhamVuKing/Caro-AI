from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.board import Board


class BaseAgent(ABC):
    """Giao diện chuẩn (contract) mà mọi phiên bản AI (v0 -> v4) phải kế thừa."""

    def __init__(self, name: str | None = None) -> None:
        self.name: str = name or self.__class__.__name__
        self.last_stats: dict[str, int | float] = self._empty_stats()

    @abstractmethod
    def get_move(self, board: Board, time_limit: float = 2.0) -> tuple[int, int]:
        """Trả về tọa độ (row, col) hợp lệ tốt nhất trong giới hạn time_limit (giây)."""
        raise NotImplementedError

    @staticmethod
    def _empty_stats() -> dict[str, int | float]:
        return {
            "nodes": 0,
            "depth": 0,
            "time": 0.0,
            "score": 0.0,
        }

    def _set_stats(self, *, nodes: int = 0, depth: int = 0, time: float = 0.0, score: float = 0.0) -> None:
        """Gán dict thống kê mới sau mỗi nước đi để tránh ghi đè tham chiếu cũ."""
        self.last_stats = {
            "nodes": nodes,
            "depth": depth,
            "time": time,
            "score": score,
        }

    def reset(self) -> None:
        """Reset trạng thái theo từng ván đấu (thống kê, cache); không reset seed RNG."""
        self.last_stats = self._empty_stats()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r})"
