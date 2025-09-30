import os
from utils import upload_file_to_drive, FOLDER_CAT, FOLDER_DOG,FOLDER_MODELS

# ✅ กำหนด path รูปที่จะลองอัปโหลด (เปลี่ยนเป็น path ของคุณเอง)
local_image = "test_cat.png"   # ต้องมีไฟล์นี้ในโฟลเดอร์เดียวกัน
upload_as = "test_cat_uploaded.jpg"

if not os.path.exists(local_image):
    print(f"❌ ไม่พบไฟล์ {local_image} กรุณาใส่ไฟล์รูปเพื่อทดสอบ")
else:
    try:
        # อัปโหลดไปที่โฟลเดอร์แมว
        file_id = upload_file_to_drive(local_image, upload_as, FOLDER_MODELS)
        print(f"✅ อัปโหลดสำเร็จ! file_id = {file_id}")
        print(f"🔗 ลิงก์ไฟล์: https://drive.google.com/file/d/{file_id}/view")
    except Exception as e:
        print(f"❌ อัปโหลดล้มเหลว: {e}")
