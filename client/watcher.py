import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class CodeFileHandler(FileSystemEventHandler):
    def __init__(self, callback, extensions=None):
        super().__init__()
        self.callback = callback
        self.extensions = extensions or {'.py', '.js', '.ts', '.java', '.go', '.rs', '.cpp', '.c', '.h', '.cs', '.php'}
        self.last_modified = {}
    
    def on_modified(self, event):
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        if file_path.suffix not in self.extensions:
            return
        
        current_time = time.time()
        last_time = self.last_modified.get(str(file_path), 0)
        
        if current_time - last_time < 0.5:
            return
        
        self.last_modified[str(file_path)] = current_time
        self.callback(str(file_path))

def start_watcher(directory, callback, extensions=None):
    event_handler = CodeFileHandler(callback, extensions)
    observer = Observer()
    observer.schedule(event_handler, str(directory), recursive=True)
    observer.start()
    return observer
