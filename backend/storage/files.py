import hashlib
from pathlib import Path
import aiofiles
from fastapi import UploadFile
from config import settings

def doc_id_for(filename: str) -> str:
    """
    Generate a unique document ID based on the filename.
    Replaces the file instead of duplication if existing document is found.
    """
    return hashlib.sha1(filename.encode("utf-8")).hexdigest()

async def save_upload(file: UploadFile) -> Path:
    """
    save uploaded file and overwrite if it already exists
    """
    safe_name = Path(file.filename).name
    path = settings.upload_dir / safe_name
    async with aiofiles.open(path, "wb") as buffer:
        while chunk := await file.read(1024 * 1024):
            await buffer.write(chunk)
    
    await file.seek(0)
    return path

def delete_file(path: Path) -> None:
    """
    Delete a file if it exists.
    """
    if path.exists():
        path.unlink()