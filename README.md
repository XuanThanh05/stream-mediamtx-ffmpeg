# Hướng Dẫn Cài Đặt và Khởi Chạy Hệ Thống Dockerized RTSP & WebRTC Stream Manager

Tài liệu này hướng dẫn chi tiết cách cài đặt các công cụ cần thiết, cấu hình hệ thống Docker, xử lý xung đột mạng và khởi chạy hệ thống stream camera một luồng duy nhất (Single-Stream - Yêu cầu mới nhất đè yêu cầu cũ).

---

## 1. Yêu Cầu Cài Đặt Hệ Thống

Để khởi chạy dự án này, máy tính của bạn bắt buộc phải được cài đặt **Docker Desktop** (môi trường Windows/macOS/Linux).

### Cách tải và cài đặt Docker Desktop trên Windows:
1. Truy cập trang chủ Docker: [https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/) và nhấn nút **Download for Windows**.
2. Khởi chạy bộ cài đặt `.exe` vừa tải xuống.
3. Đảm bảo bạn đã tick chọn **Use WSL 2 instead of Hyper-V** (Khuyên dùng cho hiệu năng tối ưu trên Windows 10/11).
4. Nhấn **OK** và chờ quá trình cài đặt hoàn tất, sau đó restart lại máy tính nếu được yêu cầu.
5. Sau khi khởi động lại, mở Docker Desktop lên để kích hoạt Docker Daemon.

---

## 2. Thông Tin Cấu Hình Docker Trong Hệ Thống

Hệ thống được thiết kế chạy đa container thông qua tệp `docker-compose.yml` gồm hai dịch vụ chính:

### Dịch vụ 1: MediaMTX (`mediamtx`)
Trình chủ xử lý và định tuyến các luồng truyền dẫn thời gian thực.
- **Image gốc**: `bluenviron/mediamtx:latest`
- **Ánh xạ cổng kết nối (Ports)**:
  - `8554:8554` (RTSP): Dùng để đẩy và kéo luồng qua giao thức RTSP (ví dụ qua đầu phát VLC).
  - `8888:8888` (HLS): Dùng để phát luồng qua HLS.
  - `8889:8889` (WebRTC): Dùng để kéo luồng trực tiếp bằng trình duyệt qua giao thức WebRTC (độ trễ dưới 1s).
  - `8189:8189/udp` (WebRTC UDP): Cổng UDP bắt buộc phục vụ việc đàm phán kết nối ICE (Interactive Connectivity Establishment) giữa trình duyệt của máy khách và MediaMTX.
- **Biến môi trường (Environment)**:
  - `MTX_WEBRTCADDITIONALHOSTS=127.0.0.1`: Khai báo IP của host làm candidate để đàm phán WebRTC ICE cục bộ (giúp tránh lỗi đứt kết nối `DELETE .../whep/...` hoặc đàm phán ICE thất bại).
- **Thư mục liên kết (Volumes)**:
  - Ánh xạ cấu hình ngoài `./mediamtx/mediamtx.yml:/mediamtx.yml` để tùy biến các giao thức.

### Dịch vụ 2: Stream Manager (`streaming-manager`)
Ứng dụng API FastAPI điều khiển tiến trình transcode video qua FFmpeg.
- **Cách build**: Dựng ảnh đĩa (build) trực tiếp từ thư mục chứa Dockerfile `./streaming-manager`.
- **Cổng kết nối**: Ánh xạ cổng host `8010` vào cổng container `8000` (`8010:8000`) nhằm tránh xung đột với cổng `8000` của máy chủ NestJS Backend.
- **Phụ thuộc**: Chờ container `mediamtx` khởi động xong trước (`depends_on`).

---

## 3. Xử lý Tránh Xung Đột IP Camera (Lỗi kết nối Timeout / No Route to Host)

> [!IMPORTANT]
> **Nguyên nhân lỗi:**
> Nếu Camera trong mạng LAN/Wi-Fi của bạn có địa chỉ IP nằm trong dải `172.17.x.x` (ví dụ: `172.17.0.250`), khi container Docker cố gắng kết nối tới camera sẽ bị lỗi **No route to host** hoặc **Timeout**. Do dải mạng mặc định của Docker Bridge hoặc dải mạng tự động của Docker Compose trùng với dải mạng camera, khiến gói tin không gửi được ra card mạng vật lý của máy tính.

### Giải pháp 1: Sử dụng cấu hình Subnet riêng trong docker-compose (Đã tích hợp sẵn)
Chúng tôi đã thêm trực tiếp cấu hình dải mạng `192.168.120.0/24` cho mạng default của dự án trong tệp `docker-compose.yml`:
```yaml
networks:
  default:
    ipam:
      config:
        - subnet: 192.168.120.0/24
```
Việc này buộc Docker Compose tạo một mạng nội bộ riêng cho dự án nằm ngoài dải `172.17.x.x`, giải quyết triệt để xung đột IP mà không cần bạn phải cấu hình hệ thống Docker Desktop toàn cục.

### Giải pháp 2: Thay đổi dải mạng mặc định (bip) của Docker (Nếu giải pháp 1 chưa đủ)
Nếu bạn vẫn gặp lỗi kết nối với dải `172.17.x.x` ở các dự án khác:
1. Mở giao diện **Docker Desktop** -> **Settings** (biểu tượng bánh răng) -> **Docker Engine**.
2. Thêm hoặc thay đổi cấu hình `bip` trong tệp cấu hình JSON để đổi dải mạng mặc định của Docker Bridge (ví dụ: `192.168.250.1/24`):
   ```json
   {
     "bip": "192.168.250.1/24"
   }
   ```
3. Click **Apply & restart**.
4. Mở **PowerShell** với quyền Administrator và chạy lệnh sau để tắt ảo hóa WSL2:
   ```bash
   wsl --shutdown
   ```
5. Khởi động lại Docker Desktop.

---

## 4. Hướng Dẫn Khởi Chạy và Kiểm Tra

### Bước 1: Build và khởi động các container
Mở terminal tại thư mục chứa dự án `stream-mediamtx-ffmpeg` (nơi có file `docker-compose.yml`) và chạy lệnh:
```bash
docker-compose up --build
```
Chờ cho đến khi hệ thống báo tải thành công cả hai container `mediamtx` và `streaming-manager`.

### Bước 2: API và Luồng chạy xem camera
Hệ thống áp dụng chính sách **Single-Stream (Latest Request Wins)**. Khi có một yêu cầu POST xem camera mới gửi đến, tiến trình FFmpeg của camera cũ sẽ tự động bị kết thúc và giải phóng.

- **Khởi chạy luồng stream cho camera `cam1`**:
  ```bash
  # Dùng curl hoặc PowerShell Invoke-RestMethod gửi yêu cầu:
  Invoke-RestMethod -Method Post -Uri "http://localhost:8010/streams/start/cam1" -ContentType "application/json" -Body '{"rtsp_source": "rtsp://link-rtsp-camera-cua-ban"}'
  ```

- **Đường dẫn phát luồng trên Frontend**:
  - Giao thức WebRTC độ trễ thấp (nhúng trực tiếp vào thẻ `<iframe src="http://localhost:8889/cam1/" ... />`):
    ```
    http://localhost:8889/cam1/
    ```
  - Xem qua HLS:
    ```
    http://localhost:8888/cam1/
    ```
  - Xem qua trình phát VLC (RTSP):
    ```
    rtsp://localhost:8554/cam1
    ```