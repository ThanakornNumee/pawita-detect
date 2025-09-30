from __future__ import print_function
import os.path
import io
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# scope สำหรับ full drive access
SCOPES = ["https://www.googleapis.com/auth/drive.file"]

def main():
    creds = None
    # token.json จะเก็บ refresh token ไว้หลังจาก login ครั้งแรก
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    # เริ่มใช้ Google Drive API
    service = build("drive", "v3", credentials=creds)

    # 📤 ลองอัปโหลดไฟล์
    file_metadata = {"name": "test_upload.txt"}
    media = MediaFileUpload("test_upload.txt", resumable=True)
    file = service.files().create(body=file_metadata, media_body=media, fields="id").execute()
    print("✅ Uploaded File ID:", file.get("id"))

if __name__ == "__main__":
    # สร้างไฟล์ทดสอบก่อน
    with open("test_upload.txt", "w", encoding="utf-8") as f:
        f.write("Hello Google Drive! 🚀")

    main()
