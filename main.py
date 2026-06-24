

import os
import time
import shutil
import zipfile
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

DOWNLOADS = os.path.join(os.path.expanduser("\~"), "Downloads")

INBOX = r"Z:\Media\_SRV\Photo\inbox"
ZIP_BASE = r"Z:\Media\_SRV\Photo\inbox\_"

MEDIA_EXT = {".mp4", ".png", ".jpg", ".jpeg", ".gif", ".webm"}

def wait_until_ready(path, timeout=60):

    last_size = -1
    stable_count = 0


    for _ in range(timeout * 2):
        if not os.path.exists(path):
            return False

        size = os.path.getsize(path)

        if size == last_size:
            stable_count += 1
        else:
            stable_count = 0
            last_size = size

        if stable_count >= 3:
            return True

        time.sleep(0.5)

    return False


def handle_file(path):
    if not os.path.exists(path):
        return

    ext = os.path.splitext(path)[1].lower()

    if not wait_until_ready(path):
        print(f"Skipped (not ready): {path}")
        return

    try:
        # ZIP handling
        if ext == ".zip":
            name = os.path.splitext(os.path.basename(path))[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target_dir = os.path.join(ZIP_BASE, f"{name}_{timestamp}")

            os.makedirs(target_dir, exist_ok=True)

            with zipfile.ZipFile(path, 'r') as zip_ref:
                zip_ref.extractall(target_dir)

            print(f"Extracted ZIP: {path}")

        # Media handling
        elif ext in MEDIA_EXT:
            os.makedirs(INBOX, exist_ok=True)

            dest = os.path.join(INBOX, os.path.basename(path))
            shutil.move(path, dest)

            print(f"Moved: {path}")

        else:
            print(f"Ignored: {path}")

    except Exception as e:
        print(f"Error: {path} -> {e}")


    class Handler(FileSystemEventHandler):
        def on_created(self, event):
            if not event.is_directory:
                handle_file(event.src_path)

        def on_moved(self, event):
            if not event.is_directory:
                handle_file(event.dest_path)

            if __name__ == "__main__":
                print("Watching Downloads folder...")

                observer = Observer()
                observer.schedule(Handler(), DOWNLOADS, recursive=False)
                observer.start()

                try:
                    while True:
                        time.sleep(2)
                except KeyboardInterrupt:
                    observer.stop()

                observer.join()

