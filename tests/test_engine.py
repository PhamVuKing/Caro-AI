import numpy as np

from engine.board import BLACK, BOARD_SIZE, EMPTY, WHITE, Board


def _play_moves(board: Board, black_moves: list[tuple[int, int]], white_moves: list[tuple[int, int]]) -> None:
    """Đánh xen kẽ các nước Đen và Trắng lên bàn cờ."""
    for i in range(max(len(black_moves), len(white_moves))):
        if i < len(black_moves):
            assert board.make_move(*black_moves[i]) is True
        if i < len(white_moves):
            assert board.make_move(*white_moves[i]) is True


def test_initial_state() -> None:
    board = Board()
    assert board.size == BOARD_SIZE == 15
    assert board.grid.shape == (15, 15)
    assert board.grid.dtype == np.int8
    assert np.all(board.grid == EMPTY)
    assert board.current_player == BLACK
    assert board.move_history == []
    assert board.winner == EMPTY
    assert board.is_draw is False
    assert board.is_game_over() is False
    assert len(board.get_legal_moves()) == 225


def test_invalid_moves_out_of_bounds_and_occupied() -> None:
    board = Board()
    for pos in [(-1, 0), (0, -1), (15, 0), (0, 15), (-5, 20)]:
        assert board.is_in_bounds(*pos) is False
        assert board.is_valid_move(*pos) is False
        assert board.make_move(*pos) is False

    assert board.make_move(7, 7) is True
    assert board.grid[7, 7] == BLACK
    assert board.current_player == WHITE

    # Không cho đánh đè vào ô đã có quân
    assert board.make_move(7, 7) is False
    assert board.grid[7, 7] == BLACK
    assert board.current_player == WHITE
    assert len(board.move_history) == 1
    assert len(board.get_legal_moves()) == 224


def test_win_horizontal() -> None:
    board = Board()
    _play_moves(
        board,
        black_moves=[(7, 3), (7, 4), (7, 5), (7, 6), (7, 7)],
        white_moves=[(0, 0), (0, 1), (0, 2), (0, 3)],
    )
    assert board.winner == BLACK
    assert board.is_game_over() is True
    assert board.make_move(10, 10) is False
    assert board.get_legal_moves() == []


def test_win_vertical() -> None:
    board = Board()
    _play_moves(
        board,
        black_moves=[(0, 0), (0, 1), (0, 2), (0, 3), (14, 14)],
        white_moves=[(3, 8), (4, 8), (5, 8), (6, 8), (7, 8)],
    )
    assert board.winner == WHITE
    assert board.is_game_over() is True


def test_win_diagonal_main() -> None:
    board = Board()
    _play_moves(
        board,
        black_moves=[(2, 2), (3, 3), (4, 4), (5, 5), (6, 6)],
        white_moves=[(0, 10), (0, 11), (0, 12), (0, 13)],
    )
    assert board.winner == BLACK
    assert board.is_game_over() is True


def test_win_diagonal_anti() -> None:
    board = Board()
    _play_moves(
        board,
        black_moves=[(10, 4), (9, 5), (8, 6), (7, 7), (6, 8)],
        white_moves=[(14, 0), (14, 1), (14, 2), (14, 3)],
    )
    assert board.winner == BLACK
    assert board.is_game_over() is True


def test_win_at_edges_and_corners() -> None:
    # Sát cạnh trên (row = 0)
    b_top = Board()
    _play_moves(
        b_top,
        black_moves=[(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
        white_moves=[(1, 0), (1, 1), (1, 2), (1, 3)],
    )
    assert b_top.winner == BLACK

    # Sát cạnh dưới và góc phải dưới (row = 14, col = 14)
    b_bottom = Board()
    _play_moves(
        b_bottom,
        black_moves=[(14, 10), (14, 11), (14, 12), (14, 13), (14, 14)],
        white_moves=[(13, 10), (13, 11), (13, 12), (13, 13)],
    )
    assert b_bottom.winner == BLACK

    # Cột biên trái (col = 0)
    b_left = Board()
    _play_moves(
        b_left,
        black_moves=[(10, 0), (11, 0), (12, 0), (13, 0), (14, 0)],
        white_moves=[(10, 1), (11, 1), (12, 1), (13, 1)],
    )
    assert b_left.winner == BLACK

    # Chéo chạm góc phải trên (0, 14)
    b_corner = Board()
    _play_moves(
        b_corner,
        black_moves=[(0, 14), (1, 13), (2, 12), (3, 11), (4, 10)],
        white_moves=[(5, 0), (5, 1), (5, 2), (5, 3)],
    )
    assert b_corner.winner == BLACK


def test_four_in_a_row_does_not_win() -> None:
    board = Board()
    _play_moves(
        board,
        black_moves=[(7, 4), (7, 5), (7, 6), (7, 7)],
        white_moves=[(0, 0), (0, 1), (0, 2)],
    )
    assert board.winner == EMPTY
    assert board.is_game_over() is False


def test_freestyle_six_in_a_row_wins() -> None:
    board = Board()
    # Đặt 5 quân hở 1 ô ở giữa rồi nối quân thứ 6 để tạo chuỗi 6 liên tiếp
    _play_moves(
        board,
        black_moves=[(7, 2), (7, 3), (7, 5), (7, 6), (7, 7), (7, 4)],
        white_moves=[(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)],
    )
    assert board.winner == BLACK
    assert board.is_game_over() is True


def test_undo_move_restores_state() -> None:
    board = Board()
    assert board.undo_move() is None

    _play_moves(
        board,
        black_moves=[(7, 3), (7, 4), (7, 5), (7, 6), (7, 7)],
        white_moves=[(0, 0), (0, 1), (0, 2), (0, 3)],
    )
    assert board.winner == BLACK

    # Hoàn tác nước thắng
    undone = board.undo_move()
    assert undone == (7, 7)
    assert board.grid[7, 7] == EMPTY
    assert board.current_player == BLACK
    assert board.winner == EMPTY
    assert board.is_draw is False
    assert board.is_game_over() is False
    assert len(board.move_history) == 8

    # Đánh lại nước khác vẫn hoạt động bình thường
    assert board.make_move(8, 8) is True
    assert board.grid[8, 8] == BLACK
    assert board.current_player == WHITE


def test_copy_and_reset() -> None:
    board = Board()
    board.make_move(7, 7)
    copied = board.copy()

    copied.make_move(7, 8)
    assert board.grid[7, 8] == EMPTY
    assert board.current_player == WHITE
    assert len(board.move_history) == 1

    board.reset()
    assert np.all(board.grid == EMPTY)
    assert board.current_player == BLACK
    assert board.move_history == []
    assert board.winner == EMPTY
    assert board.is_draw is False


def test_draw_when_board_is_full() -> None:
    # Pattern ((r // 2) + c) % 2 phủ kín 15x15 không tạo chuỗi 5 liên tiếp nào.
    black_cells: list[tuple[int, int]] = []
    white_cells: list[tuple[int, int]] = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if ((r // 2) + c) % 2 == 0:
                black_cells.append((r, c))
            else:
                white_cells.append((r, c))

    assert len(black_cells) + len(white_cells) == BOARD_SIZE * BOARD_SIZE
    if len(black_cells) < len(white_cells):
        black_cells, white_cells = white_cells, black_cells

    board = Board()
    _play_moves(board, black_moves=black_cells, white_moves=white_cells)

    assert len(board.move_history) == 225
    assert board.winner == EMPTY
    assert board.is_draw is True
    assert board.is_game_over() is True
    assert board.get_legal_moves() == []

    # Undo 1 nước từ trạng thái hòa phải khôi phục lại is_draw = False
    board.undo_move()
    assert board.is_draw is False
    assert board.is_game_over() is False
