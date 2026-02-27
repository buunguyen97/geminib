import sys
import subprocess
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class CodeReloader(FileSystemEventHandler):
    def __init__(self):
        self.process = None
        self.start_app()
    
    def start_app(self):
        if self.process:
            self.process.terminate()
            self.process.wait()
        print("\n🔄 Đang khởi động lại ứng dụng...\n")
        self.process = subprocess.Popen([sys.executable, "main.py"])
    
    def on_modified(self, event):
        if event.src_path.endswith('.py'):
            print(f"\n📝 Phát hiện thay đổi: {event.src_path}")
            time.sleep(0.5)
            self.start_app()

if __name__ == "__main__":
    print("🚀 Chế độ Auto-Reload đã bật!")
    print("📂 Đang theo dõi thay đổi file .py...\n")
    
    handler = CodeReloader()
    observer = Observer()
    observer.schedule(handler, path=".", recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        if handler.process:
            handler.process.terminate()
    observer.join()
