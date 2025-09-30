import os
import shutil

# ---------------- Local Dataset Config ----------------
LOCAL_BASE = "dataset"
FOLDER_MODELS = os.path.join(LOCAL_BASE, "models")

# ✅ ensure dirs exist
os.makedirs(LOCAL_BASE, exist_ok=True)
os.makedirs(FOLDER_MODELS, exist_ok=True)


# 📂 คืน path โฟลเดอร์ของสัตว์ (เช่น dataset/Lucky)
def get_or_create_folder(name):
    folder = os.path.join(LOCAL_BASE, name)
    os.makedirs(folder, exist_ok=True)
    return folder


# 📤 Save file to local dataset
def upload_file_local(filepath, filename, folder_path):
    try:
        dest_path = os.path.join(folder_path, filename)
        shutil.copy(filepath, dest_path)
        print(f"✅ Saved local file: {dest_path}")
        return dest_path
    except Exception as e:
        print(f"❌ Upload local error: {e}")
        raise


# 📥 Copy all files from dataset folder
def download_files_from_folder(folder_path, local_dir):
    os.makedirs(local_dir, exist_ok=True)
    try:
        files = os.listdir(folder_path)
        for f in files:
            src = os.path.join(folder_path, f)
            dst = os.path.join(local_dir, f)
            shutil.copy(src, dst)
            print(f"⬇️ Copied: {dst}")
        return files
    except Exception as e:
        print(f"❌ Download local error: {e}")
        raise


# 📥 Copy single file
def download_file(file_path, local_path):
    try:
        shutil.copy(file_path, local_path)
        print(f"⬇️ File saved: {local_path}")
        return local_path
    except Exception as e:
        print(f"❌ Download file error: {e}")
        raise


# 📊 Count images in dataset folder
def count_images(folder_path):
    try:
        return len([
            f for f in os.listdir(folder_path)
            if os.path.isfile(os.path.join(folder_path, f))
        ])
    except Exception as e:
        print(f"❌ Count error: {e}")
        return 0


__all__ = [
    "upload_file_local",
    "download_files_from_folder",
    "download_file",
    "count_images",
    "get_or_create_folder",
    "FOLDER_MODELS",
]
