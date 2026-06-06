"""财智风控桌面应用启动器"""

import sys
import os
import threading
import time
import socket
import subprocess
import webbrowser
import traceback

LOG_FILE = os.path.join(os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__)), "error.log")

def log_error(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except:
        pass

PORT = 8520

def main():
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))
        import uvicorn
        from app.config import settings

        def start_backend():
            uvicorn.run("app.main:app", host="0.0.0.0", port=PORT, log_level="warning")

        def find_free_port() -> int:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.bind(("", 0))
            p = s.getsockname()[1]
            s.close()
            return p

        def find_edge():
            paths = [
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            ]
            for p in paths:
                if os.path.exists(p):
                    return p
            return None

        threading.Thread(target=start_backend, daemon=True).start()

        for _ in range(120):
            try:
                import urllib.request
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health")
                break
            except Exception:
                time.sleep(0.1)

        url = f"http://127.0.0.1:{PORT}"
        edge = find_edge()
        if edge:
            subprocess.Popen(
                [edge, f"--app={url}", "--new-window", "--no-first-run"],
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
        else:
            webbrowser.open(url)

        while True:
            time.sleep(1)

    except Exception:
        log_error(traceback.format_exc())

if __name__ == "__main__":
    main()
