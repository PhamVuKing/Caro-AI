from __future__ import annotations

import math
import random
import time
from typing import TYPE_CHECKING

from ai.base_agent import BaseAgent

if TYPE_CHECKING:
    from engine.board import Board


class V1Minimax(BaseAgent):
    '''Bot Gomoku dùng thuật toán Minimax cơ bản (mặc định depth = 2).'''

    WIN_SCORE: float = 10_000.0
    DIRECTIONS: tuple[tuple[int, int], ...] = ((0, 1), (1, 0), (1, 1), (1, -1))
    PATTERN_SCORES: dict[tuple[int, int], float] = {
        (4, 2): 1_000.0,  # Mở 4 (gần như chắc thắng ở lượt sau)
        (4, 1): 100.0,    # Chặn 1 đầu 4
        (3, 2): 100.0,    # Mở 3 (đe dọa tạo mở 4)
        (3, 1): 15.0,     # Chặn 1 đầu 3
        (2, 2): 10.0,     # Mở 2
        (2, 1): 2.0,      # Chặn 1 đầu 2
    }
    CENTER_WEIGHT: float = 0.05 # Điểm thưởng khi đánh ở trung tâm, giữ giá trị nhỏ để không ảnh hưởng tới logic

    def __init__(self, name: str | None = None, depth: int = 2, seed: int | None = None, radius: int = 1) -> None:
        super().__init__(name)
        if depth < 1:
            raise ValueError('depth phải lớn hơn hoặc bằng 1')
        if radius < 1:
            raise ValueError("radius phải lớn hơn hoặc bằng 1")
        self.depth: int = depth
        self.seed: int | None = seed
        self._rng = random.Random(seed)
        self._nodes: int = 0
        self.radius: int = radius

    def get_move(self, board: Board, time_limit: float = 2.0) -> tuple[int, int]:
        '''
        Chọn nước đi tốt nhất theo góc nhìn của board.current_player.
        Cam kết giữ nguyên trạng thái board sau khi kết thúc hàm.
        '''
        start_time = time.perf_counter()
        self._nodes = 0
        root_player: int = board.current_player

        # Nếu chưa có quân nào được đánh thì đánh ở ô trung tâm
        if not board.move_history:
            elapsed = time.perf_counter() - start_time
            self._set_stats(nodes=0, depth=0, time=elapsed, score=0.0)
            return (int(board.size // 2), int(board.size // 2))

        moves = self._get_candidate_moves(board)
        if not moves:
            raise ValueError("Không còn nước đi hợp lệ nào.")

        best_score = -math.inf
        best_moves: list[tuple[int, int]] = []

        # Thử lần lượt từng nước trong ứng viên để tìm ra best_scores và best_moves
        for row, col in moves:
            if board.make_move(row, col):
                try:
                    score = self._minimax(board, self.depth - 1, False, root_player)

                finally:
                    board.undo_move()
                    
                if score > best_score:
                    best_score = score
                    best_moves = [(row, col)]

                elif score == best_score:
                    best_moves.append((row, col))


        # Không thể không có best_moves, nếu best_moves rỗng nghĩa là chương trình bị lỗi
        if not best_moves:
            raise ValueError('Không thể thực hiện nước đi hợp lệ nào trên bàn cờ hiện tại.')
        chosen_row, chosen_col = self._rng.choice(best_moves)

        # Cập nhật đầy đủ 4 khóa trong self.last_stats
        elapsed = time.perf_counter() - start_time
        self._set_stats(nodes=self._nodes, depth=self.depth, time=elapsed, score=float(best_score))

        return (int(chosen_row), int(chosen_col))

    
    def _minimax(self, board: Board, depth: int, is_maximizing: bool, root_player: int) -> float:
        '''Đệ quy DFS Minimax trả về điểm thế cờ theo góc nhìn root_player.'''
        # Mỗi lần gọi lại hàm số nước đã nhìn tăng lên 1
        self._nodes += 1

        # Base case trả về kết quả hàm đánh giá
        if board.is_game_over() or depth == 0:
            return self._evaluate(board, depth, root_player)

        moves = self._get_candidate_moves(board)
        if not moves:
            return self._evaluate(board, depth, root_player)

        '''Một lượt chơi bắt đầu bằng việc best score vòng ngoài cần tìm giá trị max,
        với mỗi vòng trong best score ở vòng đó (là score ở vòng ngoài) thực hiện tìm
        min hoặc max tương tự để trả về và lựa chọn cho best_score ở vòng ngoài'''

        # Nước của bot, thử với từng nước rồi xuống độ sâu sâu hơn để thử nước của đối thủ
        if is_maximizing:
            best_score = -math.inf
            for row, col in moves:
                if board.make_move(row, col):
                    try:
                        score = self._minimax(board, depth - 1, False, root_player)
                    finally:
                        board.undo_move()
                    if score > best_score:
                        best_score = score

            return best_score

        # Nước của đối thủ (tương tự nước của bot nhưng best_score của đối thủ là min)
        else:
            best_score = math.inf
            for row, col in moves:
                if board.make_move(row, col):
                    try:
                        score = self._minimax(board, depth - 1, True, root_player)
                    finally:
                        board.undo_move()
                    if score < best_score:
                        best_score = score

            return best_score

    def _evaluate(self, board: Board, depth: int, root_player: int) -> float:
        '''Chấm điểm trạng thái hiện tại theo góc nhìn root_player.'''
        
        if board.winner == root_player:
            return self.WIN_SCORE + depth
        elif board.winner != 0:
            return -(self.WIN_SCORE + depth)
        elif board.is_draw:
            return 0.0

        return self._evaluate_heuristic(board, root_player)

    def _get_candidate_moves(self, board: Board) -> list[tuple[int, int]]:
        """
        Chỉ sinh các ô trống nằm trong bán kính self.radius quanh các quân đã đánh.
        Nếu chưa có quân nào hoặc không tìm được ô lân cận, quay về board.get_legal_moves().
        """
        move_history = board.move_history
        if not move_history:
            return board.get_legal_moves()


        candidates: set[tuple[int, int]] = set()
        size = board.size
        grid = board.grid   # Bàn cờ

        for r, c in move_history:
            for dr in range(-self.radius, self.radius + 1):
                for dc in range(-self.radius, self.radius + 1):
                    if dr == 0 and dc == 0:
                        continue

                    nr = r + dr
                    nc = c + dc

                    if (0 <= nr < size and 0 <= nc < size) and grid[nr][nc] == 0:
                        candidates.add((nr, nc))

        if not candidates:
            return board.get_legal_moves()
        else:
            return sorted(candidates)


    def _evaluate_heuristic(self, board: Board, root_player: int) -> float:
        """
        Ước lượng điểm thế cờ chưa kết thúc theo nguyên lý Zero-sum:
        + điểm chuỗi của root_player, - điểm chuỗi của đối thủ.
        """
        size: int = board.size
        grid = board.grid
        center: int = size // 2
        max_dist: int = center * 2  # Khoảng cách Manhattan lớn nhất từ góc tới tâm
        total_score: float = 0.0


        # Xác định dấu Zero-sum: sign = 1.0 nếu player == root_player, ngược lại -1.0.
        for r, c in board.move_history:
            player = grid[r][c]
            if player == 0:
                continue
            sign = 1.0 if player == root_player else -1

            # Điểm thưởng gần tâm
            dist = abs(r - center) + abs(c - center)
            center_bonus = (max_dist - dist) * self.CENTER_WEIGHT
            total_score += sign * center_bonus


        # Duyệt từng hướng trong 4 hướng để tìm chuỗi lien tiếp
            for dr, dc in self.DIRECTIONS:
                pr = r - dr
                pc = c - dc
                # Đảm bảo chỉ xét các ô đứng đầu chuỗi, khi gặp ô ở giữa thì bỏ qua
                if (0 <= pr < size and 0 <= pc < size) and grid[pr][pc] == player:
                    continue

                nr = r + dr
                nc = c + dc
                length = 1
                # Duyệt chuỗi
                while (0 <= nr < size and 0 <= nc < size) and grid[nr][nc] == player:
                    length += 1
                    nr += dr
                    nc += dc

                # Kiểm tra 2 đầu có mở không
                open_ends = 0
                if (0 <= pr < size and 0 <= pc < size) and grid[pr][pc] == 0:
                    open_ends += 1
                if (0 <= nr < size and 0 <= nc < size) and grid[nr][nc] == 0:
                    open_ends += 1

                # Trả về thang điểm tương ứng
                if length >= 2 and open_ends > 0:
                    pattern_score = self.PATTERN_SCORES.get((length, open_ends), 0.0)
                    total_score += sign * pattern_score

        return total_score

    