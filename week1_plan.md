# Kế hoạch & Báo cáo Chi tiết Tuần 1: Nền móng, Luật chơi & Baseline (Gomoku AI)

## 1. Mục tiêu Tuần 1 (Goal Description)
Dựa trên [plan.md](plan.md), mục tiêu của **Tuần 1** là xây dựng bộ khung dự án sạch theo nguyên tắc tách biệt **Engine** và **UI** (Decoupling), đảm bảo luật **Free-style Gomoku 15×15** chính xác 100%, hoàn thiện giao diện chơi **Người vs Người** trên Pygame, và chạy được đấu trường headless đầu tiên giữa hai đối thủ mốc (`v0_random` và `v1_minimax` độ sâu 2).

**Milestone cuối Tuần 1:**
1. Chơi được hoàn chỉnh một ván Gomoku 15×15 Người vs Người trên giao diện Pygame.
2. Toàn bộ Unit Test cho luật chơi (`tests/test_engine.py`) pass 100%.
3. Chạy được `training/arena.py` với **50 ván tự đấu** (25 ván tiên, 25 ván hậu) và in ra tỷ lệ thắng của `v1_minimax` vs `v0_random` trên terminal.

---

## 2. Những điểm cần lưu ý & quyết định (User Review Required)

> [!IMPORTANT]
> **1. Môi trường Python trên máy hiện tại:**
> Lệnh `python` đang trỏ tới Windows Store alias, trong khi máy đã cài sẵn **Python 3.12** và **Python 3.13** (gọi qua `py -3.12` / `py -3.13`). Đề xuất dùng **Python 3.12** để tạo virtual environment (`.venv`) vì `numba` (sẽ dùng ở Tuần 2) và `pygame` tương thích ổn định nhất trên Python 3.12.

> [!WARNING]
> **2. Rủi ro hiệu năng của `v1_minimax` (độ sâu 2) trên bàn 15×15:**
> Trên bàn 15×15 có tối đa 225 ô trống. Nếu duyệt toàn bàn ở độ sâu 2 bằng Python thuần, mỗi nước đi sẽ phải xét tới $225 \times 224 \approx 50.400$ nút lá — chạy 50 ván trong Arena sẽ rất chậm (có thể mất hàng chục phút).
> - **Đề xuất giải pháp cho Tuần 1:** Viết sẵn một hàm lọc nước đi lân cận đơn giản (ví dụ chỉ xét các ô trống cách quân đã đánh trong bán kính 1–2 ô; nếu bàn cờ trống thì đánh trung tâm `(7, 7)`) trong `v1_minimax` (sau này tách chuẩn hóa vào `engine/move_generator.py` ở Tuần 2). Cách này giảm nhánh từ ~225 xuống ~15–40 nước, giúp 50 ván chạy xong trong vài giây.

> [!NOTE]
> **3. Hàm đánh giá (Evaluation) tối thiểu cho `v1_minimax` ở Tuần 1:**
> Vì `ai/eval_heuristic.py` đầy đủ nằm ở Tuần 2, nếu `v1_minimax` ở độ sâu 2 chỉ chấm điểm thắng/thua (`+10000` / `-10000` / `0`), bot sẽ chỉ biết ăn khi có sẵn 4 quân và chặn khi đối thủ có sẵn 4 quân; các nước đi đầu trận đều bằng `0` nên sẽ đánh gần như ngẫu nhiên.
> - **Đề xuất:** Cho `v1_minimax` một hàm đánh giá siêu nhẹ (chỉ gồm: thắng/thua tuyệt đối + điểm cộng nhỏ theo độ dài chuỗi 2/3/4 quân hiện có hoặc gần trung tâm) để `v1` thể hiện rõ tư duy cơ bản và thắng áp đảo `v0` ngay ở Tuần 1.

---

## 3. Các quyết định đã chốt (Confirmed Decisions)
1. **Bước triển khai trước tiên:** Tạo toàn bộ sơ đồ cây thư mục và các file rỗng theo đúng cấu trúc trong [plan.md](plan.md) (chưa sinh code), khởi tạo Git và push lên GitHub (bao gồm cả `plan.md`).
2. **Thiết kế `v1_minimax`:** Giữ nguyên theo đúng kế hoạch trong [plan.md](plan.md) (Minimax độ sâu 2 và hàm đánh giá theo kế hoạch, không thay đổi kế hoạch hiện tại).
3. **Môi trường & Giao diện Pygame:**
   - Sử dụng **Python 3.12**.
   - Giao diện Pygame vẽ **quân cờ đặt bên trong ô vuông** (kiểu lưới ô cờ caro).

---

## 4. Kiến thức & Kỹ thuật cần học và nắm vững trong Tuần 1

Dành cho nhóm 3 thành viên mới bắt đầu — chia thành **kiến thức chung** và **kiến thức chuyên sâu theo vai trò** để học đến đâu áp dụng ngay đến đó.

### 4.1. Kiến thức nền tảng chung (Cả 3 thành viên bắt buộc nắm)
| Chủ đề | Nội dung cụ thể cần học & nắm vững | Áp dụng trong Tuần 1 |
| :--- | :--- | :--- |
| **Git & Làm việc nhóm** | `git init`, `.gitignore`, nhánh (`branch`), `git pull/push`, Pull Request, quy tắc không commit trực tiếp lên `main`, xử lý Merge Conflict cơ bản. | 3 người làm song song `engine/`, `ai/`, `training/` không ghi đè code của nhau. |
| **Môi trường Python** | Virtual Environment (`.venv`), cài thư viện qua `pip` & `requirements.txt`, cách Python tìm module (`__init__.py`, import tuyệt đối từ thư mục gốc). | Tránh lỗi "máy mình chạy được, máy bạn lỗi thư viện/import". |
| **OOP & Interface Contract** | Abstract Base Class (`abc.ABC`, `@abstractmethod`), kế thừa (Inheritance), Type Hints (`tuple[int, int]`, `int`, `float`). | Thiết kế `BaseAgent` để `arena.py` và `pygame_app.py` gọi mọi phiên bản bot (`v0`–`v4`) như nhau. |
| **Kiến trúc Decoupling (MVC cơ bản)** | Tách hoàn toàn **Logic trò chơi (Engine)** khỏi **Hiển thị (UI)**. Engine không bao giờ `import pygame`. | Chạy được 50 ván tự đấu headless trên terminal (và hàng nghìn ván trên Colab ở Tuần 3). |
| **Luật Free-style Gomoku** | Bàn 15×15, quy ước màu quân (`0`: trống, `1`: Đen đi trước, `2`: Trắng đi sau), điều kiện thắng `>= 5` quân liên tiếp theo 4 trục, điều kiện hòa 225 nước. | Thống nhất luật giữa Board, Unit Test, AI và UI. |

### 4.2. Kiến thức & Kỹ thuật chuyên sâu theo mô-đun

#### A. Core Engine, Testing & Pygame UI (Thành viên 1)
1. **NumPy 2D Array cơ bản:**
   - Cách tạo và thao tác mảng 2 chiều `np.zeros((15, 15), dtype=np.int8)`.
   - Quy ước chỉ số `(row, col)` — **cực kỳ dễ nhầm với `(x, y)` trên màn hình Pygame** (`row` tương ứng trục dọc `y`, `col` tương ứng trục ngang `x`).
   - Lý do dùng `np.int8` thay vì `list` lồng nhau: tiết kiệm bộ nhớ và tương thích trực tiếp với **Numba `@njit`** ở Tuần 2.
2. **Thuật toán kiểm tra thắng cục bộ $O(1)$ theo 4 trục hướng:**
   - Thay vì quét lại toàn bộ 225 ô sau mỗi nước đi ($O(N^2)$), chỉ kiểm tra xung quanh nước vừa đánh `(r, c)` theo 4 trục: ngang `(0, 1)`, dọc `(1, 0)`, chéo chính `(1, 1)`, chéo phụ `(1, -1)`.
   - Với mỗi trục `(dr, dc)`, đếm số quân cùng màu đi về phía dương `(+dr, +dc)` và phía âm `(-dr, -dc)`. Nếu `1 + pos + neg >= 5` → Thắng.
   - Nắm chắc kiểm tra biên `0 <= nr < 15 and 0 <= nc < 15` để tránh lỗi index âm của Python/NumPy (`grid[-1]` tự vòng sang cuối hàng!).
3. **Kỹ thuật Make Move / Undo Move ($O(1)$):**
   - Lưu lịch sử nước đi bằng danh sách (stack) `move_history`.
   - Khi Minimax thử một nước rồi quay lui (backtrack), gọi `undo_move()` để khôi phục trạng thái (`grid[r, c] = 0`, đổi lại lượt, reset `winner`) thay vì sao chép bàn cờ mỗi nút.
4. **Unit Testing với `pytest`:**
   - Cách viết hàm test độc lập, dùng `assert`, kiểm tra các trường hợp biên (edge cases): thắng ở sát mép/góc bàn cờ, chuỗi 6 quân vẫn thắng, không cho đánh đè vào ô đã có quân, ván hòa kín 225 ô, `undo_move()` khôi phục đúng trạng thái cũ.
5. **Lập trình Pygame cơ bản:**
   - Vòng lặp Game Loop: đọc sự kiện (`pygame.event.get()`), cập nhật logic, vẽ khung hình (`screen.fill`, `pygame.draw.*`), cập nhật màn hình (`pygame.display.flip()`), giữ FPS (`clock.tick(60)`).
   - Công thức chuyển đổi tọa độ chuột `(mx, my)` ↔ chỉ số bàn cờ `(row, col)` và bắt lỗi click ngoài vùng bàn cờ.

#### B. Search AI Cơ bản — `v0` & `v1` (Thành viên 2)
1. **Lý thuyết trò chơi cơ bản (Game Theory):**
   - Hiểu đặc trưng của Gomoku: trò chơi 2 người, tổng bằng không (**Zero-sum**: điểm lợi của mình là điểm hại của đối thủ), thông tin hoàn hảo (**Perfect Information**), tất định (**Deterministic**).
2. **Cây trò chơi (Game Tree) & Thuật toán Minimax:**
   - Khái niệm nút `MAX` (lượt AI muốn tối đa hóa điểm) và nút `MIN` (lượt đối thủ muốn tối thiểu hóa điểm).
   - Khái niệm **depth / ply**: độ sâu 2 nghĩa là AI thử 1 nước của mình (`depth 1`) và giả định đối thủ đáp trả tối ưu 1 nước (`depth 2`).
   - Viết đệ quy DFS kết hợp `make_move` / `undo_move` (đảm bảo sau khi chạy xong `get_move`, bàn cờ trở về nguyên trạng).
   - Phá hòa (Tie-breaking): nếu nhiều nước đi có điểm bằng nhau, tránh luôn chọn ô góc trên trái `(0, 0)` bằng cách ưu tiên trung tâm hoặc chọn ngẫu nhiên có kiểm soát.
3. **Độ phức tạp tìm kiếm ($O(b^d)$):**
   - Nắm rõ vì sao hệ số nhánh $b$ là nút thắt cổ chai của Gomoku 15×15, tạo nền tảng trực giác cho **Move Generator** và **Alpha-Beta Pruning** ở Tuần 2.
4. **Kỹ thuật tạo Baseline & Tái lập thí nghiệm:**
   - Vai trò của `v0_random` làm thước đo tối thiểu (sanity check) và cách dùng `random.Random(seed)` để tái hiện lại một ván đấu khi debug.

#### C. Đấu trường Arena & Đánh giá (Thành viên 3)
1. **Thiết kế mô phỏng Headless (Arena):**
   - Viết vòng lặp điều phối 2 đối tượng `BaseAgent` tự đánh đến khi kết thúc ván đấu.
   - Phòng thủ lỗi từ Bot: kiểm tra nước đi bot trả về có hợp lệ không (`is_valid_move`), truyền bản sao bàn cờ (hoặc kiểm tra tính toàn vẹn) để bot lỗi không phá hỏng bàn cờ thật của Arena.
2. **Thiết kế thí nghiệm công bằng (Fair Benchmarking):**
   - **Lợi thế đi trước (First-mover advantage):** Trong Gomoku, Đen (đi tiên) có lợi thế tự nhiên rất lớn. Khi đấu 50 ván, bắt buộc chia **25 ván `v1` cầm Đen vs `v0` cầm Trắng** và **25 ván đảo màu**.
3. **Đo lường & Ghi nhận số liệu:**
   - Dùng `time.perf_counter()` đo thời gian trung bình mỗi nước đi.
   - Tổng hợp các chỉ số đầu ra: Số ván thắng / thua / hòa, Winrate tổng & Winrate theo từng màu quân, số nước trung bình/ván, thời gian suy nghĩ trung bình/nước.

---

## 5. Phân công & Lộ trình thực hiện trong Tuần 1

| Ngày | Mục tiêu | Thành viên 1 (Engine & UI) | Thành viên 2 (Search AI) | Thành viên 3 (Arena & Eval) |
| :--- | :--- | :--- | :--- | :--- |
| **Ngày 1** | Dựng khung & Hợp đồng API | Khởi tạo Git, `.venv` (Py 3.12), `requirements.txt`, cấu trúc thư mục. | Chốt interface `ai/base_agent.py` cùng cả nhóm. | Chốt format báo cáo kết quả Arena & kịch bản test 50 ván. |
| **Ngày 2–3** | Hoàn thiện Engine & Test | Code `engine/board.py` (`make_move`, `undo_move`, `check_win` $O(1)$). Viết `tests/test_engine.py`. | Code `v0_random.py`. Học & phác thảo đệ quy Minimax. | Viết khung `training/arena.py` chạy thử với `v0 vs v0`. |
| **Ngày 4–5** | Hoàn thiện UI & Bot v1 | Code `ui/pygame_app.py` + `main.py` (chế độ Người vs Người, highlight nước đi, chơi lại). | Code `v1_minimax.py` (độ sâu 2 + lọc vùng lân cận + đánh giá tối thiểu). | Chạy thử `v1 vs v0`, kiểm tra tốc độ & lỗi nước đi bất hợp lệ. |
| **Ngày 6–7** | Tích hợp & Kiểm thử Milestone | Review & sửa bug UI/Engine, test chơi tay nhiều ván (ngang/dọc/chéo/biên). | Tinh chỉnh `v1_minimax` đảm bảo không phá trạng thái board, tốc độ mượt. | Chạy chính thức 50 ván `v1 vs v0` (25 tiên / 25 hậu), ghi nhận log kết quả tuần 1. |

---

## 6. Kiến trúc & Các thay đổi đề xuất (Proposed Changes)

### Kiến trúc luồng tương tác Tuần 1
```mermaid
flowchart LR
    subgraph Core["Core Engine (Headless)"]
        B["engine/board.py\n(Board 15x15, O(1) win check, make/undo)"]
    end

    subgraph AI["AI Layer"]
        BA["ai/base_agent.py\n(BaseAgent ABC)"]
        V0["ai/bots/v0_random.py"]
        V1["ai/bots/v1_minimax.py\n(Depth 2)"]
        V0 --> BA
        V1 --> BA
    end

    subgraph Consumers["Consumers (Tách biệt hoàn toàn)"]
        UI["ui/pygame_app.py\n(Người vs Người)"]
        AR["training/arena.py\n(50 ván v1 vs v0)"]
    end

    UI --> B
    AR --> B
    AR --> BA
    BA -. "đọc/thử nước" .-> B
```

---

### Component 1: Khởi tạo dự án & Cấu hình
#### [NEW] `.gitignore`
Loại trừ `.venv/`, `__pycache__/`, `.pytest_cache/`, file tạm và log không cần thiết.

#### [NEW] `requirements.txt`
```text
numpy>=1.26.0
pygame>=2.5.0
pytest>=8.0.0
```
*(Ghi chú: `numba`, `scikit-learn`, `matplotlib` sẽ bổ sung từ Tuần 2–3).*

---

### Component 2: Core Engine (`engine/`)
#### [NEW] `engine/__init__.py`
#### [NEW] `engine/board.py`
Thiết kế class `Board` gọn, sạch, chuẩn bị sẵn cho Zobrist Hash và Numba ở Tuần 2:
- Hằng số: `BOARD_SIZE = 15`, `EMPTY = 0`, `BLACK = 1`, `WHITE = 2`.
- Thuộc tính chính:
  - `self.size: int = 15`
  - `self.grid: np.ndarray` (`shape=(15, 15)`, `dtype=np.int8`)
  - `self.current_player: int` (`BLACK` đi trước)
  - `self.move_history: list[tuple[int, int]]`
  - `self.winner: int` (`0` chưa thắng, `1` Đen thắng, `2` Trắng thắng)
  - `self.is_draw: bool`
- Các phương thức cốt lõi:
  - `reset() -> None`
  - `copy() -> Board` (trả về bản sao độc lập để đưa vào Bot)
  - `is_in_bounds(row: int, col: int) -> bool`
  - `is_valid_move(row: int, col: int) -> bool`
  - `get_legal_moves() -> list[tuple[int, int]]`
  - `make_move(row: int, col: int) -> bool` (cập nhật bàn cờ, kiểm tra thắng cục bộ $O(1)$ quanh `(row, col)`, kiểm tra hòa khi `len(move_history) == size * size`, đổi lượt)
  - `undo_move() -> tuple[int, int] | None` (hoàn tác nước cuối, khôi phục `current_player`, `winner = 0`, `is_draw = False`)
  - `is_game_over() -> bool`
  - `check_win_at(row: int, col: int) -> bool` (duyệt 4 trục `(0,1), (1,0), (1,1), (1,-1)`, thắng nếu tổng quân liên tiếp `>= 5`)

---

### Component 3: Giao diện AI & Baseline Bots (`ai/`)
#### [NEW] `ai/__init__.py`
#### [NEW] `ai/base_agent.py`
```python
from abc import ABC, abstractmethod
from engine.board import Board


class BaseAgent(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def get_move(self, board: Board, time_limit: float = 2.0) -> tuple[int, int]:
        """Trả về tọa độ (row, col) tốt nhất trong giới hạn thời gian cho phép."""
        raise NotImplementedError
```

#### [NEW] `ai/bots/__init__.py`
#### [NEW] `ai/bots/v0_random.py`
- Kế thừa `BaseAgent`, nhận optional `seed: int | None = None`.
- Chọn ngẫu nhiên 1 nước đi trong `board.get_legal_moves()`.

#### [NEW] `ai/bots/v1_minimax.py`
- Kế thừa `BaseAgent`, mặc định `depth = 2`.
- Sử dụng `make_move` / `undo_move` trên bản sao bàn cờ.
- Áp dụng lọc ứng viên lân cận đơn giản (bán kính 1–2 ô quanh quân đã đánh; đánh `(7, 7)` nếu bàn trống) và hàm đánh giá cơ bản (thắng/thua tuyệt đối + điểm nhẹ cho chuỗi 2/3/4 quân) để hoàn thành 50 ván Arena trong vài giây.

---

### Component 4: Đấu trường Headless (`training/`)
#### [NEW] `training/__init__.py`
#### [NEW] `training/arena.py`
- Hàm `play_game(black_agent: BaseAgent, white_agent: BaseAgent, time_limit: float = 2.0) -> dict`: chạy 1 ván headless, trả về người thắng, số nước đi, thời gian trung bình mỗi bot, lý do kết thúc (win / draw / illegal move).
- Hàm `run_match(agent_a: BaseAgent, agent_b: BaseAgent, num_games: int = 50, time_limit: float = 2.0) -> dict`: chia đều số ván tiên/hậu (`num_games // 2` ván `A` cầm Đen, phần còn lại `B` cầm Đen), in bảng tổng kết tỷ lệ thắng, số ván hòa, số nước trung bình và thời gian/nước ra terminal.
- Cho phép chạy trực tiếp bằng lệnh `python -m training.arena`.

---

### Component 5: Giao diện Pygame (`ui/` & `main.py`)
#### [NEW] `ui/__init__.py`
#### [NEW] `ui/pygame_app.py`
- Hiển thị bàn cờ 15×15 (nền gỗ sáng, đường lưới rõ nét, 5 điểm sao Hoshi, tọa độ hàng/cột).
- Chế độ **Người vs Người**:
  - Click chuột để đặt quân Đen / Trắng luân phiên.
  - Đánh dấu nổi bật nước vừa đi cuối cùng.
  - Thanh trạng thái hiển thị lượt hiện tại, số nước đã đánh, thông báo khi có bên thắng hoặc hòa.
  - Phím tắt `R` (chơi lại ván mới) và `U` (Undo nước vừa đi để dễ kiểm tra nhanh).

#### [NEW] `main.py`
- Điểm khởi chạy ứng dụng Pygame (`python main.py`).

---

### Component 6: Unit Tests (`tests/`)
#### [NEW] `tests/test_engine.py`
Kiểm thử toàn diện `engine/board.py`:
- Trạng thái khởi tạo bàn 15×15, lượt Đen đi trước.
- Nước đi hợp lệ, từ chối nước ngoài biên (`-1`, `15`) và ô đã có quân.
- Thắng theo 4 hướng: ngang, dọc, chéo chính (`\`), chéo phụ (`/`).
- Thắng tại các vị trí biên và góc bàn cờ (`row=0`, `row=14`, `col=0`, `col=14`).
- Luật Free-style: chuỗi 6 quân liên tiếp vẫn tính thắng (`>= 5`); chuỗi 4 quân chưa thắng.
- Kiểm tra `undo_move()` khôi phục chính xác lưới, lượt chơi và cờ `winner`.
- Kiểm tra trạng thái hòa khi lấp đầy 225 ô không có chuỗi 5 nào (dùng mẫu xen kẽ chuẩn để phủ kín bàn cờ không tạo 5 liên tiếp).

---

## 7. Kế hoạch Kiểm thử & Nghiệm thu (Verification Plan)

### Kiểm thử tự động (Automated Tests)
Chạy trong môi trường `.venv` (Python 3.12):
```powershell
# 1. Chạy toàn bộ Unit Test cho Engine
.\.venv\Scripts\pytest -v tests/test_engine.py

# 2. Chạy giải đấu 50 ván giữa v1_minimax và v0_random
.\.venv\Scripts\python -m training.arena --games 50
```
**Tiêu chí đạt:**
- `pytest` pass 100% không lỗi.
- `arena.py` hoàn thành đủ 50 ván (25 tiên / 25 hậu) không xảy ra nước đi bất hợp lệ, `v1_minimax` đạt tỷ lệ thắng vượt trội so với `v0_random` (kỳ vọng > 90%).

### Kiểm thử thủ công (Manual Verification)
Chạy giao diện Pygame:
```powershell
.\.venv\Scripts\python main.py
```
1. Đánh thử các thế thắng ngang, dọc, chéo chính, chéo phụ và sát biên bàn cờ → Xác nhận thông báo thắng đúng màu quân và khóa bàn cờ sau khi kết thúc.
2. Thử click vào ô đã có quân hoặc ngoài vùng lưới → Xác nhận không bị crash và không mất lượt.
3. Nhấn `U` để Undo và `R` để Reset ván mới → Xác nhận trạng thái bàn cờ cập nhật chính xác.
