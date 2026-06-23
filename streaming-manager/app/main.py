from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import subprocess
from typing import Optional
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

processes = {}

class StreamRequest(BaseModel):
    rtsp_source: Optional[str] = "rtsp://pvlinh:Vanlinh%402026@172.17.0.250:554/Streaming/Channels/401"

@app.get("/")
def root():
    return {"status": "running"}

@app.get("/streams")
def list_streams():
    active_streams = {}
    for camera_id in list(processes.keys()):
        p_info = processes[camera_id]
        process = p_info["process"]
        if process.poll() is None:
            active_streams[camera_id] = {
                "rtsp_source": p_info["rtsp_source"],
                "rtsp_play_url": f"rtsp://localhost:8554/{camera_id}",
                "hls_play_url": f"http://localhost:8888/{camera_id}/",
                "webrtc_play_url": f"http://localhost:8889/{camera_id}/",
                "webrtc_iframe": f"<iframe src='http://localhost:8889/{camera_id}/' width='100%' height='100%' frameborder='0' allow='autoplay; encrypted-media' allowfullscreen></iframe>"
            }
        else:
            del processes[camera_id]
    return {"active_streams": active_streams}

@app.post("/streams/start/{camera_id}")
def start_stream(camera_id: str, request: Optional[StreamRequest] = None):
    # Extract the requested RTSP source
    rtsp_source = "rtsp://pvlinh:Vanlinh%402026@172.17.0.250:554/Streaming/Channels/401"
    if request and request.rtsp_source:
        rtsp_source = request.rtsp_source

    # First, clean up terminated processes from memory
    for cid in list(processes.keys()):
        p_info = processes[cid]
        if p_info["process"].poll() is not None:
            del processes[cid]

    # Check if the requested camera is already running with the SAME source
    if camera_id in processes:
        p_info = processes[camera_id]
        if p_info["rtsp_source"] == rtsp_source:
            # Already running the exact same camera and source, keep it alive
            return {
                "camera_id": camera_id,
                "status": "already_running",
                "rtsp_play_url": f"rtsp://localhost:8554/{camera_id}",
                "hls_play_url": f"http://localhost:8888/{camera_id}/",
                "webrtc_play_url": f"http://localhost:8889/{camera_id}/",
                "webrtc_iframe": f"<iframe src='http://localhost:8889/{camera_id}/' width='100%' height='100%' frameborder='0' allow='autoplay; encrypted-media' allowfullscreen></iframe>"
            }

    # If it is a different camera or a different source, stop ALL currently running streams
    for cid in list(processes.keys()):
        p_info = processes[cid]
        proc = p_info["process"]
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        del processes[cid]

    mediamtx_target = f"rtsp://mediamtx:8554/{camera_id}"

    # Use the precise ffmpeg flags provided by the user
    cmd = [
        "ffmpeg",
        "-rtsp_transport", "tcp",
        "-i", rtsp_source,
        "-an",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-tune", "zerolatency",
        "-profile:v", "baseline",
        "-bf", "0",
        "-g", "25",
        "-pix_fmt", "yuv420p",
        "-f", "rtsp",
        "-rtsp_transport", "tcp",
        mediamtx_target
    ]

    try:
        # Start ffmpeg as a background subprocess
        process = subprocess.Popen(cmd)
        processes[camera_id] = {
            "process": process,
            "rtsp_source": rtsp_source
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to start ffmpeg: {str(e)}"
        }

    return {
        "camera_id": camera_id,
        "status": "started",
        "rtsp_play_url": f"rtsp://localhost:8554/{camera_id}",
        "hls_play_url": f"http://localhost:8888/{camera_id}/",
        "webrtc_play_url": f"http://localhost:8889/{camera_id}/",
        "webrtc_iframe": f"<iframe src='http://localhost:8889/{camera_id}/' width='100%' height='100%' frameborder='0' allow='autoplay; encrypted-media' allowfullscreen></iframe>"
    }

@app.post("/streams/stop/{camera_id}")
def stop_stream(camera_id: str):
    p_info = processes.get(camera_id)

    if not p_info:
        return {"error": f"Stream '{camera_id}' is not running"}

    process = p_info["process"]
    if process.poll() is None:
        process.terminate()  # Use terminate first for clean exit
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()   # Force kill if it doesn't stop
            process.wait()
    
    del processes[camera_id]
    return {"status": "stopped", "camera_id": camera_id}