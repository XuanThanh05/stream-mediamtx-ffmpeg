# RTSP Video Streamer (Mock Camera Tool)

Công cụ giả lập camera RTSP từ nguồn tệp tin video để thử nghiệm các tính năng camera AI/giám sát ở nhà mà không cần kết nối mạng trường.

## Tính năng
- Đọc tất cả các file video dạng `.mp4` trong thư mục được mount.
- Stream lặp lại vô hạn từng video thành luồng RTSP tương ứng (VD: `classroom.mp4` -> `rtsp://localhost:8554/classroom`).
- Tiết kiệm hiệu năng CPU bằng cách sao chép luồng dữ liệu gốc (`-c copy`) thay vì giải mã/nén lại.
- Hỗ trợ cả giao thức WebRTC (cổng `8889`) và HLS (cổng `8888`) nhờ tích hợp sẵn MediaMTX.

## Hướng dẫn sử dụng

### 1. Chuẩn bị Video
Hãy chắc chắn rằng bạn có ít nhất một tệp video định dạng `.mp4` bên trong thư mục sau trên máy tính của bạn:
`C:\Users\default.LAPTOP-PTP9VI01\Videos\Captures`

### 2. Khởi động Container
Mở Command Prompt/PowerShell hoặc Terminal và di chuyển vào thư mục này:
```bash
cd "c:\Users\default.LAPTOP-PTP9VI01\Desktop\Git project\stream-video-as-rtsp"
```

Khởi chạy bằng Docker Compose:
```bash
docker compose up --build -d
```

### 3. Kiểm tra Luồng Phát bằng VLC Media Player
1. Mở **VLC Media Player**.
2. Chọn **Media** -> **Open Network Stream...** (hoặc nhấn `Ctrl + N`).
   ```
   rtsp://localhost:8555/classroom
   ```
   > [!NOTE]
   > Nếu tên file video chứa khoảng trắng (ví dụ: `Hollow Knight.mp4`), hệ thống sẽ tự động đổi khoảng trắng thành dấu gạch dưới `_` trong đường dẫn RTSP (ví dụ: `rtsp://localhost:8555/Hollow_Knight`).
4. Bấm **Play** để xem video luồng phát.

### 4. Dừng Container
Khi không cần sử dụng nữa, bạn có thể tắt bằng lệnh:
```bash
docker compose down
```
