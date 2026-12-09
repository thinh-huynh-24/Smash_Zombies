# Smash Zombies (`LTG_BTL1_Smash_Zombies`)

Game 2D phong cách arcade được xây dựng bằng **Python + Pygame**, hỗ trợ chạy trực tiếp trên **máy tính (Desktop)** và **trình duyệt (Web / HTML5 — WebAssembly)** thông qua **Pygbag**.

- **Tài liệu mô tả dự án:** [Google Drive](https://drive.google.com/file/d/15iRr5jQo_GcAU1PXl2QGlJIFrqoYD5Bi/view?usp=sharing)

---

## Tính năng nổi bật

- **Chế độ sinh tồn vô hạn thời gian:** Không giới hạn thời gian chơi, hệ thống đếm thời gian sinh tồn tăng dần và lưu lại ở màn hình Game Over.
- **Độ khó tăng tiến theo thời gian:**
  - Tốc độ spawn zombie tăng dần từ `2.0s`/đợt xuống tối đa `0.45s`/đợt.
  - Số lượng zombie mỗi đợt tăng dần (`1` → `1–2` → `2–3` zombie/đợt, tối đa 7 ngôi mộ cùng lúc) và thời gian chờ trước khi zombie tấn công cũng rút ngắn dần.
- **Hệ thống 5 mạng (`Lives: 5/5`):** Người chơi bắt đầu với 5 mạng; mỗi lần không chém kịp để zombie tấn công sẽ mất 1 mạng kèm hiệu ứng cảnh báo đỏ. Hết mạng sẽ kết thúc màn chơi.
- **Rơi thưởng hồi máu & kỹ năng đặc biệt khi hạ zombie:**
  - **12% — Hồi máu (`+1 LIFE!`):** Hồi ngay 1 mạng (tối đa `5/5`). Nếu đã đầy máu sẽ thưởng `+2` điểm.
  - **15% — Nhận ngẫu nhiên 1 trong 3 kỹ năng đặc biệt:**
    - **Freeze (`FREEZE 5s`):** Đóng băng toàn bộ sân chơi trong 5 giây (tạm dừng spawn mới và ngăn zombie tấn công).
    - **Double Score (`2X SCORE 8s`):** Nhân đôi điểm mỗi zombie tiêu diệt trong 8 giây.
    - **Mega Smash (`0/3`):** Tích trữ tối đa 3 lần; kích hoạt để tiêu diệt toàn bộ zombie đang có trên màn hình cùng lúc.
- **Hỗ trợ đa nền tảng:** Tương thích `pygame` / `pygame-ce` trên Python 3.12–3.14 và WebAssembly (`pygbag`).

---

## Điều khiển

| Thao tác | Chức năng |
| --- | --- |
| **Chuột trái** | Chém zombie / chọn nút menu |
| **Chuột phải** / phím **`E`** / **`Q`** / click **`Mega Smash`** | Kích hoạt kỹ năng **Mega Smash** (khi có lượt) |
| Phím **`ESC`** / **`P`** / **`Space`** / nút **Pause** | Tạm dừng game |

---

## 1. Cài đặt môi trường

Yêu cầu **Python 3.12+** (đã kiểm thử tốt với `pygame-ce` trên Python 3.14):

```bash
git clone https://github.com/thinh-huynh-24/Smash_Zombies.git
cd Smash_Zombies
pip install pygame-ce
```

*(Nếu dùng Python 3.12, bạn có thể cài `pip install pygame` hoặc `pip install pygame-ce`.)*

---

## 2. Chạy trên Desktop

```bash
python main.py
```

---

## 3. Chạy & Build bản Web (HTML5 / itch.io)

Cài đặt **Pygbag**:

```bash
pip install pygbag
```

### Chạy thử trên trình duyệt cục bộ
```bash
python -m pygbag --disable-sound-format-error .
```
Sau đó mở trình duyệt tại **http://localhost:8000/**.

### Build bản Web tĩnh để upload (itch.io / Netlify / GitHub Pages)
```bash
python -m pygbag --build --disable-sound-format-error .
```
Toàn bộ file build nằm trong thư mục `build/web/`. Để upload lên **itch.io**, nén các file bên trong `build/web/` (sao cho `index.html` nằm ngay ở gốc file `.zip`) và chọn **This file will be played in the browser**.
