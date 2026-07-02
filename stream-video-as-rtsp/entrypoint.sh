#!/bin/sh

# Khoi dong mediamtx o background
./mediamtx &

# Cho mediamtx khoi dong xong
sleep 2

# Thumuc chua cac video duoc mount tu host
VIDEO_DIR="/videos"

# Quet tat ca cac file .mp4 va tao luong RTSP tuong ung
if [ -d "$VIDEO_DIR" ]; then
  echo "Scanning for mp4 videos in $VIDEO_DIR..."
  for file in "$VIDEO_DIR"/*.mp4; do
    if [ -f "$file" ]; then
      filename=$(basename "$file")
      stream_name="${filename%.*}"
      # Thay the tat ca khoang trang bang dau gach duoi (_) de URL hop le
      stream_name=$(echo "$stream_name" | tr ' ' '_')
      echo "Publishing stream: rtsp://localhost:8554/$stream_name from $filename"
      # Stream lap vo han video, su dung '-c copy' de tiep kiem CPU va RAM toi da
      ffmpeg -re -stream_loop -1 -i "$file" -c copy -f rtsp "rtsp://localhost:8554/$stream_name" &
    fi
  done
else
  echo "Error: Thu muc $VIDEO_DIR khong ton tai. Vui lau mount thu muc video vao /videos."
fi

# Giu container luon chay
wait
