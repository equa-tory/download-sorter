import os
import time
import shutil
import zipfile

DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads")

ROOT = r"Z:\Media\_SRV\Photo\inbox"
ZIP_ROOT = os.path.join(ROOT, "_")

MEDIA_EXT = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".mp4", ".webm", ".mov", ".mkv", ".avi"
}

TEMP_EXT = {
    ".part",
    ".crdownload",
    ".tmp"
}

known_files = set()


def build_initial_file_list():
    for dirpath, _, filenames in os.walk(DOWNLOADS):
        for filename in filenames:
            known_files.add(
                os.path.abspath(
                    os.path.join(dirpath, filename)
                )
            )


def wait_until_ready(path, timeout=60):
    last_size = -1
    stable = 0

    for _ in range(timeout):
        if not os.path.exists(path):
            return False

        try:
            size = os.path.getsize(path)
        except:
            return False

        if size == last_size:
            stable += 1
        else:
            stable = 0
            last_size = size

        if stable >= 2:
            return True

        time.sleep(1)

    return False


def unique_path(path):
    if not os.path.exists(path):
        return path

    base, ext = os.path.splitext(path)

    i = 1
    while True:
        candidate = f"{base}_{i}{ext}"

        if not os.path.exists(candidate):
            return candidate

        i += 1


def process_file(path):
    ext = os.path.splitext(path)[1].lower()

    if ext in TEMP_EXT:
        return

    if not wait_until_ready(path):
        return

    try:
        if ext == ".zip":
            zip_name = os.path.splitext(
                os.path.basename(path)
            )[0]

            target_dir = unique_path(
                os.path.join(ZIP_ROOT, zip_name)
            )

            os.makedirs(target_dir, exist_ok=True)

            with zipfile.ZipFile(path, "r") as z:
                z.extractall(target_dir)

            os.remove(path)

            print(f"[ZIP] {zip_name}")
            return

        if ext in MEDIA_EXT:
            dest = unique_path(
                os.path.join(
                    ROOT,
                    os.path.basename(path)
                )
            )

            shutil.move(path, dest)

            print(f"[MEDIA] {os.path.basename(dest)}")

    except Exception as e:
        print(f"[ERROR] {path}")
        print(e)


def scan():
    current_files = set()

    for dirpath, _, filenames in os.walk(DOWNLOADS):
        for filename in filenames:
            path = os.path.abspath(
                os.path.join(dirpath, filename)
            )

            current_files.add(path)

            if path in known_files:
                continue

            known_files.add(path)

            process_file(path)


if __name__ == "__main__":
    os.makedirs(ROOT, exist_ok=True)
    os.makedirs(ZIP_ROOT, exist_ok=True)

    print("Indexing existing files...")
    build_initial_file_list()

    print("Watching for NEW downloads only...")

    while True:
        scan()
        time.sleep(2)