# Mini Google Maps - Tìm Đường Đi Ngắn Nhất (Dijkstra)

Ứng dụng desktop mô phỏng hệ thống định tuyến bản đồ giao thông khu vực **Quận 7 và Quận 8 (TP. Hồ Chí Minh)** bằng **Python**, kết hợp thuật toán **Dijkstra** có xét hệ số tắc đường (`traffic_factor`) và giao diện trực quan bằng **Tkinter + Matplotlib**.

---

## Tính năng chính

* **Tìm đường đi tối ưu (Dijkstra):** Tính toán lộ trình ngắn nhất theo trọng số $Weight = distance \times traffic\_factor$ và hiển thị rõ khoảng cách thực tế.
* **Mô phỏng tắc đường:** Cập nhật trực tiếp hệ số giao thông cho từng tuyến đường để quan sát thuật toán đổi lộ trình theo thời gian thực.
* **Quản lý dữ liệu bản đồ (CRUD):** Thêm, sửa, xóa địa điểm (đỉnh) và tuyến đường (cạnh) ngay trên giao diện.
* **Đọc / Ghi dữ liệu qua file `.txt`:** Nạp và lưu trữ mạng lưới đồ thị với bộ dữ liệu **30 địa điểm thật tại Q7 – Q8** (`datafinal.txt` / `data_final.txt`).
* **Trực quan hóa bản đồ mượt mà:**
  * Phân loại nhãn công trình rõ ràng (Trường học, Bệnh viện, Trung tâm thương mại, Cầu/Ngã tư, Công viên, Nhà thờ, Hành chính...).
  * Hỗ trợ **phóng to / thu nhỏ** bằng con lăn chuột, **kéo thả (pan)** bản đồ, bật/tắt nhãn tên và khoảng cách cạnh.
  * Tô nổi bật lộ trình tối ưu (màu đỏ) và tuyến đường đang tắc (cam nét đứt).

---

## Công nghệ sử dụng

* **Ngôn ngữ:** Python 3.x
* **Cấu trúc dữ liệu & Giải thuật (`graph.py`):** Đồ thị vô hướng có trọng số (Danh sách kề), thuật toán Dijkstra (`heapq`), công thức Haversine.
* **Giao diện & Trực quan hóa (`main.py`):** `tkinter` / `ttk`, `matplotlib`.

---

## Cấu trúc thư mục

```text
.
├── main.py          # Giao diện chính Tkinter + vẽ bản đồ Matplotlib (Zoom/Pan)
├── graph.py         # Cài đặt cấu trúc đồ thị, đọc/ghi file và thuật toán Dijkstra
├── datafinal.txt    # Bộ dữ liệu 30 địa điểm & các tuyến đường thực tế Q7 - Q8
├── .gitignore       # Bỏ qua file cache/tạm của Python và IDE
└── README.md        # Tài liệu hướng dẫn sử dụng dự án
```

---

## Hướng dẫn cài đặt & chạy chương trình

1. **Cài đặt thư viện cần thiết:**
   ```bash
   pip install matplotlib
   ```

2. **Chạy ứng dụng:**
   ```bash
   python main.py
   ```

> **Lưu ý:** Đảm bảo file dữ liệu (`datafinal.txt` hoặc `data_final.txt`) nằm cùng thư mục với `main.py` và `graph.py`. Bạn cũng có thể bấm nút **Mở file...** trên giao diện để chọn bất kỳ file dữ liệu `.txt` nào khác.

---
