import os
import socket
import sys
import threading
import traceback
import webbrowser

import uvicorn

from backend.app.main import app


def find_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def main() -> None:
    cache = os.getenv("VOICE_ENHANCE_CACHE")
    if not cache:
        local_app_data = os.getenv("LOCALAPPDATA")
        if local_app_data:
            cache = os.path.join(local_app_data, "VoiceEnhanceStudio", "cache")
        else:
            cache = os.path.join(os.path.expanduser("~"), ".cache", "voice-enhance-studio")
    os.environ["VOICE_ENHANCE_CACHE"] = cache
    os.environ.setdefault("HF_HOME", cache)
    os.environ.setdefault("HUGGINGFACE_HUB_CACHE", os.path.join(cache, "hub"))
    os.environ.setdefault("TRANSFORMERS_CACHE", os.path.join(cache, "transformers"))

    port = find_loopback_port()
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="info", access_log=False)
    )
    threading.Timer(1.5, webbrowser.open, args=(f"http://127.0.0.1:{port}/",)).start()
    try:
        server.run()
    except Exception:
        log_dir = os.path.dirname(cache)
        os.makedirs(log_dir, exist_ok=True)
        with open(os.path.join(log_dir, "portable-launch.log"), "w", encoding="utf-8") as log:
            log.write(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
