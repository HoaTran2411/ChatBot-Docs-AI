from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
from datetime import datetime

from ..services.rag_service import rag_service
from ..utils.file_utils import (
    save_upload_file, 
    list_files_in_directory, 
    delete_file, 
    get_upload_dir,
    get_file_content
)

router = APIRouter()

class DocumentInfo(BaseModel):
    filename: str
    original_filename: str
    file_path: str
    size_mb: float
    file_type: str
    created_time: float
    chunks_in_rag: int = 0

class UploadResponse(BaseModel):
    message: str
    filename: str
    chunks_added: int
    total_chunks: int

class DeleteResponse(BaseModel):
    message: str
    filename: str
    chunks_removed: int

@router.post("/documents/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None)
):
    """
    Upload tài liệu mới (txt, pdf)
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="Tên file không được để trống")
        
        # Store original filename
        original_filename = file.filename
        
        # Generate unique filename for storage
        file_ext = os.path.splitext(file.filename)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}{file_ext}"
        
        # Save file with unique name
        file_path = await save_upload_file(file, unique_filename)
        
        # Add to RAG system with original filename in metadata
        rag_result = await rag_service.add_document(file_path, unique_filename, original_filename)
        
        return UploadResponse(
            message="Tài liệu đã được upload và thêm vào RAG system thành công",
            filename=unique_filename,
            chunks_added=rag_result["chunks_added"],
            total_chunks=rag_result["total_chunks"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi upload tài liệu: {str(e)}")

@router.get("/documents", response_model=List[DocumentInfo])
async def list_documents():
    """
    Lấy danh sách tài liệu đã upload
    """
    try:
        upload_dir = get_upload_dir()
        files = list_files_in_directory(upload_dir)
        
        # Get RAG stats for each document
        rag_documents = rag_service.list_documents()
        rag_stats = {}
        
        for doc_name in rag_documents:
            # Count chunks for this document
            chunk_count = sum(1 for meta in rag_service.chunk_metadata if meta["filename"] == doc_name)
            rag_stats[doc_name] = chunk_count
        
        # Combine file info with RAG stats
        documents = []
        for file_info in files:
            # Get original filename from RAG metadata if available
            original_filename = file_info["filename"]  # Default to stored filename
            for meta in rag_service.chunk_metadata:
                if meta["filename"] == file_info["filename"] and "original_filename" in meta:
                    original_filename = meta["original_filename"]
                    break
            
            doc_info = DocumentInfo(
                filename=file_info["filename"],
                original_filename=original_filename,
                file_path=file_info["file_path"],
                size_mb=file_info["size_mb"],
                file_type=file_info["file_type"],
                created_time=file_info["created_time"],
                chunks_in_rag=rag_stats.get(file_info["filename"], 0)
            )
            documents.append(doc_info)
        
        return documents
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy danh sách tài liệu: {str(e)}")

@router.get("/documents/{filename}")
async def get_document(filename: str):
    """
    Lấy nội dung tài liệu
    """
    try:
        # Validate filename
        if not filename or filename == "undefined":
            raise HTTPException(status_code=400, detail="Tên file không hợp lệ")
        
        upload_dir = get_upload_dir()
        file_path = os.path.join(upload_dir, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Tài liệu không tồn tại")
        
        # Return file content
        content = get_file_content(file_path)
        if content is None:
            raise HTTPException(status_code=500, detail="Không thể đọc nội dung tài liệu")
        
        return {
            "filename": filename,
            "content": content,
            "size_mb": os.path.getsize(file_path) / (1024 * 1024)
        }
        
    except Exception as e:
        if "404" in str(e):
            raise e
        raise HTTPException(status_code=500, detail=f"Lỗi khi đọc tài liệu: {str(e)}")

@router.delete("/documents/{filename}", response_model=DeleteResponse)
async def delete_document(filename: str):
    """
    Xóa tài liệu
    """
    try:
        # Validate filename
        if not filename or filename == "undefined":
            raise HTTPException(status_code=400, detail="Tên file không hợp lệ")
        
        upload_dir = get_upload_dir()
        file_path = os.path.join(upload_dir, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Tài liệu không tồn tại")
        
        # Remove from RAG system first
        chunks_removed = 0
        try:
            rag_result = await rag_service.remove_document(filename)
            if rag_result:
                # Count chunks that were removed
                chunks_removed = sum(1 for meta in rag_service.chunk_metadata if meta["filename"] == filename)
        except Exception as rag_error:
            print(f"Warning: Could not remove document from RAG: {rag_error}")
        
        # Delete physical file
        if delete_file(file_path):
            return DeleteResponse(
                message="Tài liệu đã được xóa thành công",
                filename=filename,
                chunks_removed=chunks_removed
            )
        else:
            raise HTTPException(status_code=500, detail="Không thể xóa file vật lý")
        
    except Exception as e:
        if "404" in str(e):
            raise e
        raise HTTPException(status_code=500, detail=f"Lỗi khi xóa tài liệu: {str(e)}")

@router.get("/documents/stats")
async def get_documents_stats():
    """
    Lấy thống kê về tài liệu
    """
    try:
        upload_dir = get_upload_dir()
        files = list_files_in_directory(upload_dir)
        
        # Calculate stats
        total_files = len(files)
        total_size_mb = sum(file_info["size_mb"] for file_info in files)
        file_types = {}
        
        for file_info in files:
            file_type = file_info["file_type"]
            file_types[file_type] = file_types.get(file_type, 0) + 1
        
        # Get RAG stats
        rag_stats = rag_service.get_stats()
        
        return {
            "document_stats": {
                "total_files": total_files,
                "total_size_mb": round(total_size_mb, 2),
                "file_types": file_types
            },
            "rag_stats": rag_stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy thống kê: {str(e)}")

@router.post("/documents/reindex")
async def reindex_documents():
    """
    Reindex tất cả tài liệu trong RAG system
    """
    try:
        upload_dir = get_upload_dir()
        files = list_files_in_directory(upload_dir)
        
        if not files:
            return {"message": "Không có tài liệu nào để reindex"}
        
        # Clear existing RAG index
        await rag_service._create_new_faiss_index()
        
        # Re-add all documents
        total_chunks = 0
        for file_info in files:
            try:
                rag_result = await rag_service.add_document(
                    file_info["file_path"], 
                    file_info["filename"]
                )
                total_chunks += rag_result["chunks_added"]
            except Exception as e:
                print(f"Warning: Could not reindex {file_info['filename']}: {e}")
        
        return {
            "message": "Reindex hoàn tất",
            "documents_processed": len(files),
            "total_chunks_added": total_chunks
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi reindex: {str(e)}")
