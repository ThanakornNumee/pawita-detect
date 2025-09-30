from flask import Flask, request, jsonify
from gdrive_utils import upload_to_drive
import os

app = Flask(__name__)

@app.route("/upload-drive", methods=["POST"])
def upload_drive():
    if "image" not in request.files:
        return jsonify({"ok": False, "error": "No file uploaded"}), 400
    
    image = request.files["image"]
    save_path = os.path.join("temp", image.filename)
    os.makedirs("temp", exist_ok=True)
    image.save(save_path)

    # อัปโหลดไป Google Drive
    drive_file = upload_to_drive(save_path, image.filename)

    # ลบไฟล์ local หลังอัปโหลด
    os.remove(save_path)

    return jsonify({
        "ok": True,
        "file_id": drive_file.get("id"),
        "view_link": drive_file.get("webViewLink"),
        "download_link": drive_file.get("webContentLink"),
    })
