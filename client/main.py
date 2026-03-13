
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from sync import SyncManager
from watcher import start_watcher

def main():
    print("=" * 50)
    print("  CodeDoc Twin 客户端启动")
    print("=" * 50)
    print()
    
    watch_dir = Path.cwd()
    if len(sys.argv) > 1:
        watch_dir = Path(sys.argv[1])
    
    print(f"监听目录: {watch_dir}")
    print()
    
    sync_manager = SyncManager(watch_dir)
    
    def on_file_change(file_path):
        sync_manager.sync_code_to_doc(file_path)
    
    observer = start_watcher(watch_dir, on_file_change)
    sync_manager.start()
    
    print("客户端已启动，按 Ctrl+C 停止...")
    print()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在停止...")
        observer.stop()
        observer.join()
        sync_manager.stop()

if __name__ == "__main__":
    main()
