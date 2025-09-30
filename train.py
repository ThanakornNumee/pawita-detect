import os, cv2, pickle, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
from utils import LOCAL_BASE, FOLDER_MODELS

MODEL_FILE = "animal_classifier.pkl"


def load_images(folder, label):
    X, y = [], []
    for fname in os.listdir(folder):
        path = os.path.join(folder, fname)
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            print(f"⚠️ โหลดรูปไม่สำเร็จ: {path}")
            continue
        img = cv2.resize(img, (200, 200)).flatten()
        X.append(img)
        y.append(label)
    return X, y


def train_model():
    print("📥 กำลังโหลด dataset จาก:", LOCAL_BASE)

    X, y = [], []

    # ✅ fix order class ด้วย sorted()
    class_names = sorted([
        name for name in os.listdir(LOCAL_BASE)
        if os.path.isdir(os.path.join(LOCAL_BASE, name)) and name != "models"
    ])

    if not class_names:
        raise Exception("❌ ไม่พบ dataset (ต้องมีโฟลเดอร์ใน dataset/)")

    print("✅ Classes ที่ใช้ train:", class_names)

    # ✅ โหลด dataset ทีละ class
    for name in class_names:
        folder = os.path.join(LOCAL_BASE, name)
        Xi, yi = load_images(folder, name)
        print(f"📊 {name}: {len(Xi)} รูป")
        X.extend(Xi)
        y.extend(yi)

    if len(X) == 0:
        raise Exception("❌ Dataset ว่างเปล่า ไม่สามารถ train ได้")

    X = np.array(X)
    y = np.array(y)

    print(f"📦 รวมรูปทั้งหมด: {len(X)} | Classes: {len(class_names)}")

    # ✅ train / test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print("🧠 กำลัง train โมเดล SVM ...")
    model = SVC(probability=True, kernel="linear")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"✅ Accuracy: {acc:.3f}")

    # ✅ Save model
    os.makedirs(FOLDER_MODELS, exist_ok=True)
    model_path = os.path.join(FOLDER_MODELS, MODEL_FILE)
    with open(model_path, "wb") as f:
        pickle.dump({"model": model, "classes": class_names}, f)

    print(f"💾 โมเดลถูกบันทึกแล้ว: {model_path}")

    return {"accuracy": acc, "classes": class_names}


# ---------------- Run standalone ----------------
if __name__ == "__main__":
    try:
        metrics = train_model()
        print("🎉 Training finished!")
        print("📊 Accuracy:", metrics["accuracy"])
        print("🐾 Classes:", metrics["classes"])
    except Exception as e:
        print("❌ Training error:", e)
