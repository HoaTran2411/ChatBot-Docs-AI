import os
import shutil
from pathlib import Path
from typing import List, Optional
import PyPDF2
import aiofiles
from fastapi import UploadFile, HTTPException

def ensure_directories():
    """Tạo các thư mục cần thiết nếu chưa tồn tại"""
    # Get the current directory (backend/app)
    current_dir = Path(__file__).parent.parent
    
    directories = [
        current_dir / "data" / "docs",
        current_dir / "data" / "faiss_index",
        current_dir / "data" / "uploads"
    ]
    
    for directory in directories:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"✅ Directory ensured: {directory}")
        except Exception as e:
            print(f"⚠️ Warning: Could not create directory {directory}: {str(e)}")
            # Don't raise the error, just log it
            print(f"⚠️ Continuing without directory: {directory}")

def get_upload_dir() -> str:
    """Lấy đường dẫn thư mục upload"""
    current_dir = Path(__file__).parent.parent
    upload_dir = os.getenv("UPLOAD_DIR", str(current_dir / "data" / "uploads"))
    print(f"🔍 Upload directory: {upload_dir}")
    return upload_dir

def get_faiss_index_dir() -> str:
    """Lấy đường dẫn thư mục FAISS index"""
    current_dir = Path(__file__).parent.parent
    return os.getenv("FAISS_INDEX_DIR", str(current_dir / "data" / "faiss_index"))

def get_data_dir() -> str:
    """Lấy đường dẫn thư mục data chung"""
    current_dir = Path(__file__).parent.parent
    return os.getenv("DATA_DIR", str(current_dir / "data"))

def is_valid_file_type(filename: str) -> bool:
    """Kiểm tra file type có hợp lệ không"""
    allowed_extensions = {'.txt', '.pdf'}
    file_ext = Path(filename).suffix.lower()
    return file_ext in allowed_extensions

def get_file_size_mb(file_path: str) -> float:
    """Lấy kích thước file theo MB"""
    size_bytes = os.path.getsize(file_path)
    return round(size_bytes / (1024 * 1024), 2)

async def save_upload_file(upload_file: UploadFile, filename: str) -> str:
    """Lưu file upload vào thư mục"""
    if not is_valid_file_type(filename):
        raise HTTPException(
            status_code=400, 
            detail=f"File type không được hỗ trợ. Chỉ chấp nhận: .txt, .pdf"
        )
    
    upload_dir = get_upload_dir()
    
    # Ensure upload directory exists
    Path(upload_dir).mkdir(parents=True, exist_ok=True)
    
    file_path = os.path.join(upload_dir, filename)
    
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await upload_file.read()
            await f.write(content)
        print(f"✅ File saved: {file_path}")
        return file_path
    except Exception as e:
        print(f"❌ Error saving file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi khi lưu file: {str(e)}")

def extract_text_from_pdf(file_path: str) -> str:
    """Trích xuất text từ file PDF"""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi đọc PDF: {str(e)}")

def extract_text_from_txt(file_path: str) -> str:
    """Trích xuất text từ file TXT"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read().strip()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi đọc TXT: {str(e)}")

def extract_text_from_file(file_path: str) -> str:
    """Trích xuất text từ file (PDF hoặc TXT)"""
    file_ext = Path(file_path).suffix.lower()
    
    if file_ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif file_ext == '.txt':
        return extract_text_from_txt(file_path)
    else:
        raise HTTPException(status_code=400, detail="File type không được hỗ trợ")

def delete_file(file_path: str) -> bool:
    """Xóa file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception as e:
        print(f"Lỗi khi xóa file {file_path}: {str(e)}")
        return False

def list_files_in_directory(directory: str) -> List[dict]:
    """Liệt kê các file trong thư mục"""
    files = []
    try:
        # Ensure directory exists
        Path(directory).mkdir(parents=True, exist_ok=True)
        
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path):
                file_info = {
                    "filename": filename,
                    "file_path": file_path,
                    "size_mb": get_file_size_mb(file_path),
                    "file_type": Path(filename).suffix.lower().lstrip('.'),
                    "created_time": os.path.getctime(file_path)
                }
                files.append(file_info)
    except Exception as e:
        print(f"Lỗi khi liệt kê files: {str(e)}")
    
    return sorted(files, key=lambda x: x["created_time"], reverse=True)

def get_file_content(file_path: str) -> Optional[str]:
    """Lấy nội dung file"""
    try:
        return extract_text_from_file(file_path)
    except Exception as e:
        print(f"Lỗi khi đọc file {file_path}: {str(e)}")
        return None
