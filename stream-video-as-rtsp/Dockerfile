FROM alpine:3.19

# Cai dat ffmpeg, curl va libc6-compat (can cho binary mediamtx chay tren Alpine)
RUN apk add --no-cache ffmpeg curl libc6-compat

WORKDIR /app

# Tai ve mediamtx ban Linux AMD64 va giai nen
RUN curl -L -o mediamtx.tar.gz https://github.com/bluenviron/mediamtx/releases/download/v1.9.0/mediamtx_v1.9.0_linux_amd64.tar.gz && \
    tar -xzf mediamtx.tar.gz && \
    rm mediamtx.tar.gz

# Sao chep entrypoint.sh va cap quyen thuc thi
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Mount directory cho videos
RUN mkdir /videos

# Expose ports:
# 8554: RTSP
# 8888: HLS
# 8889: WebRTC
EXPOSE 8554 8888 8889

ENTRYPOINT ["/app/entrypoint.sh"]
