from __future__ import annotations

import numpy as np

BOARD_SIZE = 15
EMPTY, BLACK, WHITE = 0, 1, 2
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


class Board:
    def __init__(self, size: int = BOARD_SIZE) -> None:
        self.size = size
        self.grid = np.zeros((size, size), dtype=np.int8)
        self.current_player = BLACK
        self.move_history: list[tuple[int, int]] = []
        self.winner = EMPTY
        self.is_draw = False

    def reset(self) -> None:
        self.grid.fill(EMPTY)
        self.current_player = BLACK
        self.move_history.clear()
        self.winner = EMPTY
        self.is_draw = False

    def copy(self) -> Board:
        b = Board(self.size)
        b.grid = self.grid.copy()
        b.current_player = self.current_player
        b.move_history = self.move_history.copy()
        b.winner = self.winner
        b.is_draw = self.is_draw
        return b

    def is_in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size

    def is_game_over(self) -> bool:
        return self.winner != EMPTY or self.is_draw

    def is_valid_move(self, row: int, col: int) -> bool:
        return not self.is_game_over() and self.is_in_bounds(row, col) and self.grid[row, col] == EMPTY

    def get_legal_moves(self) -> list[tuple[int, int]]:
        if self.is_game_over():
            return []
        rows, cols = np.nonzero(self.grid == EMPTY)
        return list(zip(rows.tolist(), cols.tolist()))

    def make_move(self, row: int, col: int) -> bool:
        if not self.is_valid_move(row, col):
            return False
        player = self.current_player
        self.grid[row, col] = player
        self.move_history.append((row, col))
        if self.check_win_at(row, col):
            self.winner = player
        elif len(self.move_history) == self.size * self.size:
            self.is_draw = True
        self.current_player = WHITE if player == BLACK else BLACK
        return True

    def undo_move(self) -> tuple[int, int] | None:
        if not self.move_history:
            return None
        row, col = self.move_history.pop()
        self.current_player = int(self.grid[row, col])
        self.grid[row, col] = EMPTY
        self.winner = EMPTY
        self.is_draw = False
        return (row, col)

    def check_win_at(self, row: int, col: int) -> bool:
        player = self.grid[row, col]
        if player == EMPTY:
            return False
        for dr, dc in DIRECTIONS:
            count = 1
            for sign in (1, -1):
                r, c = row + sign * dr, col + sign * dc
                while self.is_in_bounds(r, c) and self.grid[r, c] == player:
                    count += 1
                    r += sign * dr
                    c += sign * dc
            if count >= 5:
                return True
        return False
