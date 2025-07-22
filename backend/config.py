import os

UPLOAD_FOLDER: str = "uploads"
ALLOWED_EXTENSIONS: set[str] = {".xlsx"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
