# Kế hoạch Triển khai Dự án: Gomoku AI (Hướng 1+ Search & Data-Driven Tuning)

## 1. Tổng quan Dự án
- **Mục tiêu:** Xây dựng hệ thống AI chơi cờ Gomoku có chiều sâu kỹ thuật về giải thuật tìm kiếm cây trò chơi (Game Tree Search) kết hợp quy trình tối ưu hóa/huấn luyện hàm đánh giá dựa trên dữ liệu tự đấu (Self-play) trên Google Colab/Kaggle.
- **Quy mô nhóm:** 3 thành viên (người mới, tập trung nắm vững tư duy bản chất và quy trình kỹ thuật AI).
- **Thời gian thực hiện:** 4 tuần.
- **Bộ luật chuẩn (Free-style Gomoku):**
  - Kích thước bàn cờ: **15×15**.
  - Điều kiện thắng: Đạt **từ 5 quân liên tiếp trở lên** theo hàng ngang, hàng dọc hoặc hai đường chéo (không áp dụng luật chặn 2 đầu, không cấm nước đôi 3-3/4-4).
  - Hòa: Bàn cờ kín 225 ô mà chưa có bên nào thắng.

---

## 2. Kiến trúc Hệ thống & Công nghệ

### Nguyên tắc thiết kế cốt lõi
1. **Tách biệt hoàn toàn Engine và UI (Decoupling):** Toàn bộ logic bàn cờ và AI chạy độc lập (headless) để có thể tự đấu hàng nghìn ván trên Colab/Kaggle. Pygame chỉ đóng vai trò hiển thị trạng thái và nhận sự kiện chuột.
2. **Tối ưu hiệu năng Python:** Sử dụng **NumPy** biểu diễn bàn cờ và **Numba (`@njit`)** biên dịch các hàm lõi (sinh nước đi, kiểm tra thắng thua, Alpha-Beta, hàm đánh giá) sang mã máy để tăng tốc độ duyệt cây lên hàng chục lần.
3. **Quản lý phiên bản Bot (Versioning):** Không ghi đè bot cũ. Lưu trữ độc lập các phiên bản `v0` đến `v4` để đánh giá định lượng qua hệ thống Arena & Elo.

### Công nghệ sử dụng
- **Ngôn ngữ:** Python 3.10+
- **Thư viện cốt lõi:** `numpy`, `numba`, `pygame`
- **Huấn luyện & Đánh giá (Colab/Kaggle):** `scikit-learn` (Logistic Regression cho Texel Tuning) hoặc `torch` (nếu mở rộng mạng MLP đánh giá), `matplotlib` (vẽ biểu đồ Elo/Winrate).

### Cấu trúc thư mục đề xuất
```text
caro-ai/
├── engine/
│   ├── board.py            # Logic bàn cờ 15x15, kiểm tra thắng, Zobrist Hashing
│   └── move_generator.py   # Sinh tập nước đi ứng viên (bán kính 1-2 ô quanh quân đã đánh)
├── ai/
│   ├── base_agent.py       # Interface chuẩn cho mọi phiên bản Bot
│   ├── eval_heuristic.py   # Nhận diện mẫu quân (mở 3, mở 4...) & tính điểm thế cờ
│   ├── search_alphabeta.py # Minimax, Alpha-Beta, Move Ordering, TT, Iterative Deepening, VCF
│   └── bots/
│       ├── v0_random.py
│       ├── v1_minimax.py
│       ├── v2_alphabeta.py
│       ├── v3_optimized.py # + Move Ordering + Transposition Table + Iterative Deepening
│       └── v4_tuned.py     # + Trọng số tối ưu từ Colab/Kaggle (+ VCF)
├── training/
│   ├── arena.py            # Chạy giải đấu headless, tính Winrate & điểm Elo
│   ├── generate_data.py    # Sinh dữ liệu thế cờ tự đấu (Self-play)
│   └── tune_weights.py     # Kịch bản Texel Tuning / Genetic Algorithm chạy trên Colab/Kaggle
├── ui/
│   └── pygame_app.py       # Giao diện người dùng (Người vs Người, Người vs AI, hiển thị thông số AI)
├── configs/
│   └── weights.json        # Lưu trữ bộ trọng số Heuristic thủ công và sau khi huấn luyện
├── tests/
│   └── test_engine.py      # Unit test kiểm tra luật thắng thua, Zobrist Hash, tốc độ duyệt nút
└── main.py                 # Điểm khởi chạy ứng dụng Pygame
```

### Giao diện chuẩn giữa các Mô-đun (Contract)
Mọi phiên bản AI phải kế thừa `BaseAgent` và tuân thủ chữ ký hàm thống nhất để Arena và UI có thể gọi trực tiếp:
```python
class BaseAgent:
    def get_move(self, board, time_limit: float = 2.0) -> tuple[int, int]:
        """Trả về tọa độ (row, col) tốt nhất trong giới hạn thời gian cho phép."""
        raise NotImplementedError
```

---

## 3. Phân công Vai trò (Nhóm 3 người)

| Thành viên | Mô-đun phụ trách | Nhiệm vụ chính |
| :--- | :--- | :--- |
| **Thành viên 1** | **Core Engine & UI** (`engine/`, `ui/`, `tests/`) | - Biểu diễn bàn cờ bằng mảng NumPy 2D (`0`: trống, `1`: Đen, `2`: Trắng).<br>- Cài đặt kiểm tra thắng/thua cục bộ quanh nước vừa đánh ($O(1)$).<br>- Cài đặt **Zobrist Hashing** cập nhật trạng thái bàn cờ.<br>- Viết hàm sinh nước đi ứng viên (chỉ xét các ô trống nằm trong bán kính 1–2 ô quanh các quân hiện có).<br>- Xây dựng giao diện Pygame tách biệt, hiển thị thông số AI (độ sâu, số nút đã duyệt, thời gian nghĩ, điểm đánh giá). |
| **Thành viên 2** | **Search Engine** (`ai/search_alphabeta.py`, `ai/bots/`) | - Cài đặt **Minimax** cơ bản (`v1`).<br>- Nâng cấp lên **Alpha-Beta Pruning** (`v2`).<br>- Tích hợp **Move Ordering** (ưu tiên nước tạo mẫu nguy hiểm/gần trung tâm), **Transposition Table** (dùng Zobrist Hash), và **Iterative Deepening** theo `time_limit` (`v3`).<br>- Tối ưu tốc độ bằng **Numba (`@njit`)**.<br>- *(Mở rộng)* Cài đặt **VCF (Victory by Continuous Fours)** tìm chuỗi chiếu 4 ép thắng ở độ sâu lớn. |
| **Thành viên 3** | **Evaluation, Tuning & Arena** (`ai/eval_heuristic.py`, `training/`) | - Thiết kế bộ nhận diện mẫu quân Gomoku (5 liên tiếp, mở 4, chặn 4, mở 3, chặn 3, mở 2, nước đôi).<br>- Xây dựng hệ thống **Arena** chạy headless, tự đấu luân phiên đi tiên/hậu và tính bảng xếp hạng **Elo**.<br>- Viết pipeline chạy trên **Google Colab/Kaggle**: cho bot tự đấu sinh dữ liệu thế cờ, sau đó chạy **Texel Tuning** (tối ưu trọng số Heuristic bằng Logistic Regression khớp với xác suất thắng) hoặc **Genetic Algorithm** để tạo `v4`.<br>- Tổng hợp số liệu, vẽ biểu đồ cho báo cáo. |

---

## 4. Lộ trình Triển khai Chi tiết (4 Tuần)

### Tuần 1: Nền móng, Luật chơi & Baseline
- **Mục tiêu:** Dựng xong khung dự án sạch, đảm bảo luật Gomoku chính xác 100% và có đối thủ mốc.
- **Công việc:**
  - Khởi tạo Git repository, thống nhất cấu trúc thư mục và `BaseAgent`.
  - Hoàn thiện `engine/board.py` kèm Unit Test (kiểm tra thắng ngang, dọc, chéo, biên bàn cờ, hòa).
  - Hoàn thiện giao diện Pygame chế độ Người vs Người.
  - Cài đặt `v0_random.py` và `v1_minimax.py` (độ sâu 2).
  - Hoàn thiện `training/arena.py` chạy được 50 ván tự đấu giữa `v0` và `v1`.
- **Milestone cuối tuần 1:** Chạy được ván đấu trên Pygame và xuất được tỷ lệ thắng giữa `v1` vs `v0` trên terminal.

### Tuần 2: Cốt lõi Tìm kiếm & Hàm đánh giá (Hướng 1)
- **Mục tiêu:** Xây dựng AI có tư duy chiến thuật rõ rệt, biết chặn nước 3/4 và tổ chức tấn công.
- **Công việc:**
  - Hoàn thiện `engine/move_generator.py` (giới hạn vùng tìm kiếm bán kính 2 ô).
  - Hoàn thiện `ai/eval_heuristic.py` với bộ trọng số khởi tạo bằng tay lưu trong `configs/weights.json`.
  - Cài đặt `v2_alphabeta.py` (Alpha-Beta + Heuristic).
  - Bổ sung **Zobrist Hashing** vào `board.py`.
  - Cài đặt `v3_optimized.py` tích hợp **Move Ordering** và **Transposition Table**.
  - Áp dụng **Numba (`@njit`)** cho các vòng lặp nóng để đẩy tốc độ duyệt nút.
- **Milestone cuối tuần 2:** `v3` đánh thắng áp đảo `v2` và `v1`, có số liệu đo lường số nút duyệt giảm đi nhờ cắt tỉa và Transposition Table.

### Tuần 3: Kiểm soát Thời gian & Huấn luyện trên Colab/Kaggle
- **Mục tiêu:** Đảm bảo AI phản hồi mượt theo giới hạn thời gian thực và đưa yếu tố học từ dữ liệu (Data-driven) vào hàm đánh giá.
- **Công việc:**
  - Tích hợp **Iterative Deepening** vào `v3` (đảm bảo luôn trả về nước đi tốt nhất khi hết `time_limit`, ví dụ 2 giây/nước).
  - *(Mở rộng)* Thử nghiệm cài đặt tìm kiếm **VCF** để kết liễu ván đấu nhanh.
  - Đưa mã nguồn lên **Google Colab/Kaggle**, chạy `generate_data.py` để thu thập hàng chục nghìn thế cờ từ các ván tự đấu của `v3` (có thêm nhiễu ngẫu nhiên ở vài nước đầu để đa dạng thế cờ).
  - Chạy `tune_weights.py` (Texel Tuning / Genetic Algorithm) để tìm bộ trọng số Heuristic tối ưu nhất, lưu thành `v4_tuned.py`.
- **Milestone cuối tuần 3:** Có bộ trọng số mới sau huấn luyện trên Colab/Kaggle; `v4` đạt tỷ lệ thắng cao hơn `v3` (trọng số viết tay) trong đấu trường Arena.

### Tuần 4: Đánh giá Định lượng, Hoàn thiện UI & Báo cáo
- **Mục tiêu:** Thu thập đầy đủ bằng chứng khoa học, hoàn thiện trải nghiệm người dùng và chuẩn bị bảo vệ đồ án.
- **Công việc:**
  - Tổ chức giải đấu vòng tròn trên Colab/Kaggle giữa tất cả các phiên bản (`v0` → `v4`), mỗi cặp đấu tối thiểu 100 ván (50 tiên, 50 hậu).
  - Xuất bảng điểm **Elo**, ma trận **Winrate**, biểu đồ **Nodes/sec** và hiệu quả cắt tỉa qua từng kỹ thuật.
  - Hoàn thiện `ui/pygame_app.py`: thêm menu chọn cấp độ bot, nút Undo, đánh dấu nước vừa đi, hiển thị bảng thông số suy nghĩ của AI theo thời gian thực.
  - Hoàn thiện báo cáo đồ án và slide thuyết trình.
- **Milestone cuối tuần 4:** Hoàn tất sản phẩm demo mượt mà kèm bộ số liệu thực nghiệm đầy đủ.

---

## 5. Tiêu chí Đánh giá & Kiểm thử (KPIs)
1. **Tính đúng đắn:** 100% pass các Unit Test về luật Gomoku và tính nhất quán của Zobrist Hash (cùng một thế cờ đi theo thứ tự khác nhau phải ra cùng mã băm).
2. **Hiệu năng tìm kiếm:** Với giới hạn 2 giây/nước trên bàn 15×15, `v3`/`v4` đạt tối thiểu độ sâu 4–6 trong giai đoạn trung cuộc.
3. **Tính khoa học:** Thể hiện rõ đường cong tiến bộ qua điểm Elo tăng dần: `Elo(v0) < Elo(v1) < Elo(v2) < Elo(v3) < Elo(v4)`.