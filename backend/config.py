import logging
import os

UPLOAD_FOLDER: str = "uploads"
ALLOWED_EXTENSIONS: set[str] = {".xlsx"}
logger = logging.getLogger("gunicorn.error")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
