import http.server
import socketserver
import subprocess
import sys
import os
import webbrowser
import threading
import time

PORT = 8080
os.chdir(os.path.dirname(os.path.abspath(__file__)))

PYTHON = r"C:\Users\DELL\AppData\Local\Python\bin\python.exe"

# Charge les variables depuis .env si present
_env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(_env_path):
    with open(_env_path) as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip())

print("Collecte des donnees financieres...")
subprocess.run([PYTHON, "scripts/fetch_data.py"])
print("Collecte des actualites...")
subprocess.run([PYTHON, "scripts/fetch_news.py"])
# predict.py désactivé temporairement (en cours de développement)
# subprocess.run([PYTHON, "scripts/predict.py"])

def run_script(name):
    print(f"[auto] {name}...")
    subprocess.run([PYTHON, f"scripts/{name}"], env=os.environ)

def scheduler():
    last_data = time.time()
    last_news = time.time()
    while True:
        time.sleep(60)
        now = time.time()
        if now - last_data >= 900:   # 15 min
            run_script("fetch_data.py")
            run_script("predict.py")
            last_data = now
        if now - last_news >= 1800:  # 30 min
            run_script("fetch_news.py")
            last_news = now

def open_browser():
    webbrowser.open(f"http://localhost:{PORT}")

threading.Timer(1.0, open_browser).start()
threading.Thread(target=scheduler, daemon=True).start()

print(f"\nServeur demarre -> http://localhost:{PORT}")
print("Appuie sur Ctrl+C pour arreter.\n")

with socketserver.TCPServer(("", PORT), http.server.SimpleHTTPRequestHandler) as httpd:
    httpd.serve_forever()
