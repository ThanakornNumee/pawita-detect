from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2, pickle, numpy as np, os
from utils import (
    upload_file_local,
    download_files_from_folder,
    download_file,
    count_images,
    get_or_create_folder,
    FOLDER_MODELS,
)
from train import train_model

# ---------------- Flask Setup ----------------
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

MODEL_FILE = "animal_classifier.pkl"


# ---------------- Upload --------------------
@app.route("/upload/<label>", methods=["POST"])
def upload(label):
    print(f"📥 [UPLOAD] endpoint /upload/{label}")

    name = request.form.get("name", "").strip()
    if not name:
        return jsonify({"error": "ต้องใส่ชื่อสัตว์"}), 400

    files = request.files.getlist("images")
    if not files:
        return jsonify({"error": "ไม่พบไฟล์"}), 400

    folder_path = get_or_create_folder(name)
    saved = []

    os.makedirs("temp_upload", exist_ok=True)

    for f in files:
        filename = f"{name}_{f.filename}"
        temp_path = os.path.join("temp_upload", filename)

        try:
            # save ชั่วคราว
            f.save(temp_path)
            print("✅ saved temp:", temp_path)

            # ย้ายไป dataset จริง
            file_path = upload_file_local(temp_path, filename, folder_path)
            saved.append({"name": filename, "path": file_path})
            print("✅ uploaded to dataset:", file_path)

        except Exception as e:
            print(f"❌ ERROR upload {filename}: {e}")
            return jsonify({"error": f"อัปโหลดล้มเหลว: {str(e)}"}), 500
        finally:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except PermissionError:
                    print(f"⚠️ ไม่สามารถลบไฟล์ได้ (ถูก lock): {temp_path}")

    return jsonify({"ok": True, "saved": saved})


# ---------------- Train ---------------------
@app.route("/train", methods=["POST"])
def train():
    try:
        metrics = train_model()
        return jsonify({"ok": True, "metrics": metrics})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ---------------- Predict -------------------
@app.route("/predict", methods=["POST"])
def predict():
    print("📥 [PREDICT] เรียกใช้งาน /predict")

    # ✅ โหลดโมเดล
    model_path = os.path.join(FOLDER_MODELS, MODEL_FILE)
    if not os.path.exists(model_path):
        print("❌ ไม่พบโมเดล:", model_path)
        return jsonify({"error": "ยังไม่มีโมเดล"}), 400

    try:
        with open(model_path, "rb") as f:
            data = pickle.load(f)
            model = data["model"]
            classes = data["classes"]
        print(f"✅ โหลดโมเดลสำเร็จ มี classes: {classes}")
    except Exception as e:
        print("❌ ERROR โหลดโมเดล:", e)
        return jsonify({"error": f"โหลดโมเดลล้มเหลว: {str(e)}"}), 500

    # ✅ โหลดไฟล์ภาพจาก request
    file = request.files.get("image")
    if not file:
        print("❌ ไม่พบไฟล์ image ใน request")
        return jsonify({"error": "ไม่พบไฟล์"}), 400

    print(f"➡️ ได้รับไฟล์: {file.filename}, mimetype={file.mimetype}")
    file_bytes = file.read()
    print(f"➡️ ขนาดไฟล์ที่รับมา: {len(file_bytes)} bytes")

    try:
        img = cv2.imdecode(np.frombuffer(file_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    except Exception as e:
        print("❌ ERROR imdecode:", e)
        return jsonify({"error": f"cv2.imdecode error: {str(e)}"}), 500

    if img is None:
        print("❌ โหลดภาพไม่สำเร็จ (cv2.imdecode คืนค่า None)")
        return jsonify({"error": "โหลดภาพไม่สำเร็จ"}), 400

    print("✅ โหลดภาพสำเร็จ:", img.shape)

    # ✅ เตรียมภาพเข้าโมเดล
    try:
        img = cv2.resize(img, (200, 200)).flatten().reshape(1, -1)
        probs = model.predict_proba(img)[0]
        pred_idx = int(np.argmax(probs))
        pred = classes[pred_idx]
        confidence = float(probs[pred_idx])
    except Exception as e:
        print("❌ ERROR ตอน predict:", e)
        return jsonify({"error": f"predict error: {str(e)}"}), 500

    print(f"🎯 Prediction: {pred}, confidence={confidence:.4f}")

    return jsonify({"ok": True, "prediction": pred, "confidence": confidence})

# ---------------- Status --------------------
@app.route("/status", methods=["GET"])
def status():
    try:
        # นับจำนวนรูปต่อ class
        stats = {}
        for name in os.listdir("dataset"):
            folder = os.path.join("dataset", name)
            if not os.path.isdir(folder) or name == "models":
                continue
            stats[name] = count_images(folder)

        model_exists = os.path.exists(os.path.join(FOLDER_MODELS, MODEL_FILE))

        return jsonify({
            "counts": stats,
            "model_exists": model_exists
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ---------------- Main ----------------------
if __name__ == "__main__":
    print("🚀 Flask app starting...")
    app.run(host="10.15.2.16", port=5000, debug=True)
