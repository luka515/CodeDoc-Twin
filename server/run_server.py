
import sys
import subprocess
import threading
import time
from pathlib import Path

def run_flask():
    print("[Flask API] Starting on http://127.0.0.1:8765")
    subprocess.run([sys.executable, "-m", "api"], cwd=str(Path(__file__).parent))

def run_mkdocs():
    print("[MkDocs] Starting on http://127.0.0.1:8766")
    docs_dir = Path(__file__).parent / "docs"
    subprocess.run([sys.executable, "-m", "mkdocs", "serve", "--dev-addr", "127.0.0.1:8766"], cwd=str(docs_dir))

def main():
    print("=" * 50)
    print("  CodeDoc Twin 服务端启动")
    print("=" * 50)
    print()
    
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    mkdocs_thread = threading.Thread(target=run_mkdocs, daemon=True)
    
    flask_thread.start()
    time.sleep(1)
    mkdocs_thread.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在停止服务...")

if __name__ == "__main__":
    main()
