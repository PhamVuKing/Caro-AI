from __future__ import annotations

import copy
import math
import time

from ai.bots.v0_random import V0Random
from ai.bots.v1_minimax import V1Minimax

try:
    from engine.board import Board as RealBoard
except ImportError:
    RealBoard = None


class MiniBoard:
    """Bàn cờ giả tối giản tuân thủ đúng hợp đồng của Board để test độc lập."""

    def __init__(self, size: int = 5) -> None:
        self.size: int = size
        self.grid: list[list[int]] = [[0] * size for _ in range(size)]
        self.current_player: int = 1
        self.move_history: list[tuple[int, int]] = []
        self.winner: int = 0
        self.is_draw: bool = False

    def is_game_over(self) -> bool:
        return self.winner != 0 or self.is_draw

    def get_legal_moves(self) -> list[tuple[int, int]]:
        if self.is_game_over():
            return []
        return [
            (r, c)
            for r in range(self.size)
            for c in range(self.size)
            if self.grid[r][c] == 0
        ]

    def _check_win_at(self, row: int, col: int, player: int) -> bool:
        directions = ((0, 1), (1, 0), (1, 1), (1, -1))
        for dr, dc in directions:
            count = 1
            for sign in (1, -1):
                r, c = row + dr * sign, col + dc * sign
                while 0 <= r < self.size and 0 <= c < self.size and self.grid[r][c] == player:
                    count += 1
                    r += dr * sign
                    c += dc * sign
            if count >= 5:
                return True
        return False

    def make_move(self, row: int, col: int) -> bool:
        if self.is_game_over() or self.grid[row][col] != 0:
            return False
        player = self.current_player
        self.grid[row][col] = player
        self.move_history.append((row, col))
        if self._check_win_at(row, col, player):
            self.winner = player
        elif len(self.move_history) == self.size * self.size:
            self.is_draw = True
        self.current_player = 2 if player == 1 else 1
        return True

    def undo_move(self) -> bool:
        if not self.move_history:
            return False
        row, col = self.move_history.pop()
        last_player = self.grid[row][col]
        self.grid[row][col] = 0
        self.winner = 0
        self.is_draw = False
        self.current_player = last_player
        return True


def make_board_15x15():
    """Ưu tiên dùng engine.board.Board thật nếu đã có, ngược lại dùng MiniBoard(15)."""
    if RealBoard is not None:
        return RealBoard(size=15)
    return MiniBoard(size=15)


def snapshot_board(board) -> tuple:
    grid_copy = board.grid.copy() if hasattr(board.grid, "copy") else copy.deepcopy(board.grid)
    return (
        grid_copy,
        board.current_player,
        list(board.move_history),
        board.winner,
        board.is_draw,
    )


def assert_board_unchanged(board, snapshot: tuple) -> None:
    grid_before, player_before, history_before, winner_before, draw_before = snapshot
    if hasattr(board.grid, "tolist"):
        assert board.grid.tolist() == grid_before.tolist(), "Lỗi: grid bị thay đổi sau get_move!"
    else:
        assert board.grid == grid_before, "Lỗi: grid bị thay đổi sau get_move!"
    assert board.current_player == player_before, "Lỗi: current_player bị lệch!"
    assert board.move_history == history_before, "Lỗi: move_history bị lệch!"
    assert board.winner == winner_before, "Lỗi: winner bị lệch!"
    assert board.is_draw == draw_before, "Lỗi: is_draw bị lệch!"


# ================= CHẶNG 3: KIỂM THỬ HỒI QUY LÕI MINIMAX =================

def test_empty_board_shortcut() -> None:
    board = MiniBoard(size=5)
    bot = V1Minimax(depth=2, seed=42)
    snap = snapshot_board(board)

    move = bot.get_move(board)
    assert move == (2, 2), f"Kỳ vọng (2, 2), nhận {move}"
    assert bot.last_stats["nodes"] == 0
    assert bot.last_stats["depth"] == 0
    assert_board_unchanged(board, snap)
    print("[PASS] Test 1: Lối tắt bàn cờ trống")


def test_win_immediately_over_block() -> None:
    board = MiniBoard(size=5)
    for r, c in [(0, 0), (4, 0), (0, 1), (4, 1), (0, 2), (4, 2), (0, 3), (4, 3)]:
        assert board.make_move(r, c)

    bot = V1Minimax(depth=2, seed=42)
    snap = snapshot_board(board)

    move = bot.get_move(board)
    assert move == (0, 4), f"Kỳ vọng ăn thắng ngay tại (0, 4), nhận {move}"
    assert bot.last_stats["score"] == 10_001.0
    assert_board_unchanged(board, snap)
    print("[PASS] Test 2: Ưu tiên thắng ngay ở ply 1")


def test_must_block_opponent_as_player_2() -> None:
    board = MiniBoard(size=5)
    for r, c in [(0, 0), (2, 2), (0, 1), (3, 3), (0, 2), (4, 0), (0, 3)]:
        assert board.make_move(r, c)

    bot = V1Minimax(depth=2, seed=42)
    snap = snapshot_board(board)

    move = bot.get_move(board)
    assert move == (0, 4), f"Kỳ vọng P2 chặn tại (0, 4), nhận {move}"
    # Chặng 4: Đã có heuristic nên điểm khác 0.0, nhưng chắc chắn không phải điểm thua (-10000)
    assert abs(bot.last_stats["score"]) < 5_000.0, f"Điểm bất thường: {bot.last_stats['score']}"
    assert_board_unchanged(board, snap)
    print(f"[PASS] Test 3: Chặn thua ở ply 2 (cầm Trắng) | score={bot.last_stats['score']:.2f}")


def test_tie_breaking_reproducibility() -> None:
    board = MiniBoard(size=5)
    board.make_move(2, 2)

    b1 = V1Minimax(depth=2, seed=99)
    b2 = V1Minimax(depth=2, seed=99)
    assert b1.get_move(board) == b2.get_move(board)
    assert b1.last_stats["nodes"] > 0
    print("[PASS] Test 4: Phá hòa tái lập với seed")


# ================= CHẶNG 4: LỌC BÁN KÍNH + HEURISTIC + BENCHMARK 15x15 =================

def test_candidate_moves_radius_1() -> None:
    """Kiểm tra lọc bán kính 1 ở tâm (đúng 8 ô) và ở góc (đúng 3 ô, không xuyên biên)."""
    bot = V1Minimax(depth=2, radius=1, seed=42)

    b_center = make_board_15x15()
    b_center.make_move(7, 7)
    moves_center = bot._get_candidate_moves(b_center)
    assert len(moves_center) == 8, f"1 quân ở tâm phải có đúng 8 ô lân cận, nhận {len(moves_center)}"
    assert (7, 7) not in moves_center, "Lỗi: Ô đã có quân lọt vào danh sách ứng viên!"

    b_corner = make_board_15x15()
    b_corner.make_move(0, 0)
    moves_corner = bot._get_candidate_moves(b_corner)
    assert set(moves_corner) == {(0, 1), (1, 0), (1, 1)}, f"Lân cận góc (0,0) bị sai: {moves_corner}"
    print("[PASS] Test 5: Lọc ứng viên radius=1 chuẩn xác (tâm=8 ô, góc=3 ô)")


def test_heuristic_exact_math_and_zero_sum() -> None:
    """Kiểm tra chống đếm trùng chuỗi, đối xứng Zero-sum và chuỗi chết bị chặn 2 đầu."""
    bot = V1Minimax(depth=2, radius=1, seed=42)
    board = make_board_15x15()

    # P1 tạo đúng 1 chuỗi Mở 3 ở giữa: (7,6), (7,7), (7,8) -> pattern=100.0, center_bonus=2.0
    # P2 đặt 2 quân ở góc (0,0), (0,14) -> dist=14 nên center_bonus=0.0, không tạo chuỗi
    for r, c in [(7, 6), (0, 0), (7, 7), (0, 14), (7, 8)]:
        assert board.make_move(r, c)

    score_p1 = bot._evaluate_heuristic(board, root_player=1)
    score_p2 = bot._evaluate_heuristic(board, root_player=2)
    assert math.isclose(score_p1, 102.0, abs_tol=1e-6), f"Kỳ vọng 102.0 (nếu ~302 là bị đếm trùng!), nhận {score_p1}"
    assert math.isclose(score_p2, -102.0, abs_tol=1e-6), f"Lỗi đối xứng Zero-sum: P1={score_p1}, P2={score_p2}"

    # P2 chặn kín cả 2 đầu chuỗi 3 của P1 tại (7,5) và (7,9) -> chuỗi 3 thành chuỗi chết (0 điểm!)
    for r, c in [(7, 5), (14, 0), (7, 9)]:
        assert board.make_move(r, c)

    score_dead = bot._evaluate_heuristic(board, root_player=1)
    # Lúc này P1 chỉ còn center_bonus=2.0, P2 có center_bonus=1.2 -> hiệu = +0.8
    assert math.isclose(score_dead, 0.8, abs_tol=1e-6), f"Chuỗi bị chặn 2 đầu phải về 0.8, nhận {score_dead}"
    print(f"[PASS] Test 6: Heuristic chuẩn toán học (Mở 3={score_p1:.1f}, Chặn 2 đầu={score_dead:.1f})")


def test_tactical_block_open_three_15x15() -> None:
    """P1 có chuỗi Mở 3 (_ X X X _). Lượt P2 -> V1Minimax phải tự biết chặn 1 trong 2 đầu."""
    board = make_board_15x15()
    for r, c in [(7, 6), (0, 0), (7, 7), (0, 14), (7, 8)]:
        assert board.make_move(r, c)

    bot = V1Minimax(depth=2, radius=1, seed=42)
    snap = snapshot_board(board)

    move = bot.get_move(board)
    assert move in {(7, 5), (7, 9)}, f"Kỳ vọng chặn Mở 3 tại (7,5) hoặc (7,9), nhưng bot đi {move}!"
    assert_board_unchanged(board, snap)
    print(f"[PASS] Test 7: Tự chặn chuỗi Mở 3 trên bàn 15x15 | move={move}, stats={bot.last_stats}")


def test_mini_arena_v1_vs_v0_15x15(num_games: int = 10) -> None:
    """Đấu thử 10 ván trên bàn 15x15 (5 tiên + 5 hậu) giữa V1Minimax và V0Random."""
    board_type = "engine.board.Board (Thật)" if RealBoard is not None else "MiniBoard(15x15)"
    v1_wins = 0
    v0_wins = 0
    draws = 0
    total_v1_moves = 0
    total_v1_nodes = 0
    total_v1_time = 0.0
    total_plies = 0

    t0 = time.perf_counter()
    for game_idx in range(num_games):
        board = make_board_15x15()
        v1 = V1Minimax(depth=2, radius=1, seed=100 + game_idx)
        v0 = V0Random(seed=200 + game_idx)

        # Luân phiên đi tiên/hậu để đánh giá công bằng
        v1_player = 1 if game_idx % 2 == 0 else 2
        agents = {v1_player: v1, (2 if v1_player == 1 else 1): v0}

        while not board.is_game_over():
            cur = board.current_player
            bot = agents[cur]
            snap = snapshot_board(board)
            move = bot.get_move(board)
            assert_board_unchanged(board, snap)
            assert board.make_move(*move), f"Nước đi không hợp lệ: {move}"

            if cur == v1_player:
                total_v1_moves += 1
                total_v1_nodes += bot.last_stats["nodes"]
                total_v1_time += bot.last_stats["time"]

        total_plies += len(board.move_history)
        if board.winner == v1_player:
            v1_wins += 1
        elif board.winner != 0:
            v0_wins += 1
        else:
            draws += 1

    wall_time = time.perf_counter() - t0
    avg_ms = (total_v1_time / max(total_v1_moves, 1)) * 1000
    avg_nodes = total_v1_nodes / max(total_v1_moves, 1)
    avg_plies = total_plies / num_games
    est_50_games = wall_time * (50 / num_games)

    print(
        f"[PASS] Test 8: Mini-Arena 15x15 ({board_type}, {num_games} ván: 5 tiên / 5 hậu)\n"
        f"       -> V1 thắng: {v1_wins}/{num_games} ({v1_wins / num_games * 100:.1f}%) | "
        f"V0 thắng: {v0_wins} | Hòa: {draws}\n"
        f"       -> Trung bình/nước của V1: {avg_nodes:.1f} nút | {avg_ms:.2f} ms\n"
        f"       -> Độ dài trung bình: {avg_plies:.1f} nước/ván | "
        f"Tổng {num_games} ván: {wall_time:.2f}s (ước tính 50 ván: ~{est_50_games:.1f}s)"
    )
    assert v1_wins >= int(num_games * 0.8), f"Tỷ lệ thắng của V1 quá thấp: {v1_wins}/{num_games}"


if __name__ == "__main__":
    test_empty_board_shortcut()
    test_win_immediately_over_block()
    test_must_block_opponent_as_player_2()
    test_tie_breaking_reproducibility()
    test_candidate_moves_radius_1()
    test_heuristic_exact_math_and_zero_sum()
    test_tactical_block_open_three_15x15()
    test_mini_arena_v1_vs_v0_15x15(num_games=10)
    print("\nALL V1 MINIMAX (CHẶNG 3 + 4) TESTS PASSED!")