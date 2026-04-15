import os
from datetime import datetime


def create_uploads_dir():
    """Create uploads directory if it doesn't exist"""
    if not os.path.exists("uploads"):
        os.makedirs("uploads")


def get_file_path(filename: str) -> str:
    """Generate safe file path"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    return os.path.join("uploads", f"{timestamp}_{filename}")
