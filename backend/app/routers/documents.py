from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
from datetime import datetime
from pathlib import Path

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
        # Check both upload and docs directories for backward compatibility
        upload_dir = get_upload_dir()
        docs_dir = str(Path(__file__).parent.parent / "data" / "docs")
        
        print(f"🔍 Looking for documents in: {upload_dir}")
        print(f"🔍 Also checking legacy docs directory: {docs_dir}")
        
        # Get files from both directories
        upload_files = list_files_in_directory(upload_dir)
        docs_files = list_files_in_directory(docs_dir)
        
        # Combine files, avoiding duplicates
        all_files = {}
        for file_info in upload_files:
            all_files[file_info["filename"]] = file_info
        
        for file_info in docs_files:
            if file_info["filename"] not in all_files:
                all_files[file_info["filename"]] = file_info
        
        files = list(all_files.values())
        print(f"📁 Found {len(files)} total files ({len(upload_files)} in uploads, {len(docs_files)} in docs)")
        
        # Get RAG stats for each document
        try:
            rag_documents = rag_service.list_documents()
            print(f"📊 RAG documents: {len(rag_documents)}")
        except Exception as rag_error:
            print(f"⚠️ Warning: Could not get RAG documents: {rag_error}")
            rag_documents = []
        
        rag_stats = {}
        
        for doc_info in rag_documents:
            try:
                # doc_info is a dictionary, we need the filename from it
                filename = doc_info.get("filename", "")
                if filename:
                    # Count chunks for this document
                    chunk_count = sum(1 for meta in rag_service.chunk_metadata if meta["filename"] == filename)
                    rag_stats[filename] = chunk_count
                    print(f"📊 Document {filename}: {chunk_count} chunks")
            except Exception as e:
                print(f"⚠️ Warning: Could not count chunks for {doc_info}: {e}")
                if filename:
                    rag_stats[filename] = 0
        
        # Combine file info with RAG stats
        documents = []
        for file_info in files:
            try:
                # Get original filename from RAG metadata if available
                original_filename = file_info["filename"]  # Default to stored filename
                
                # Look for original_filename in RAG metadata
                try:
                    for meta in rag_service.chunk_metadata:
                        if meta["filename"] == file_info["filename"] and "original_filename" in meta:
                            original_filename = meta["original_filename"]
                            print(f"Found original filename for {file_info['filename']}: {original_filename}")
                            break
                except Exception as e:
                    print(f"⚠️ Warning: Could not search RAG metadata: {e}")
                
                # Debug: print what we're getting
                print(f"File: {file_info['filename']}, Original: {original_filename}")
                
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
            except Exception as e:
                print(f"⚠️ Warning: Could not process file {file_info.get('filename', 'unknown')}: {e}")
                continue
        
        print(f"✅ Successfully processed {len(documents)} documents")
        return documents
        
    except Exception as e:
        print(f"❌ Error in list_documents: {str(e)}")
        import traceback
        traceback.print_exc()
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

@router.get("/documents/{filename}/download")
async def download_document(filename: str):
    """
    Download tài liệu
    """
    try:
        # Validate filename
        if not filename or filename == "undefined":
            raise HTTPException(status_code=400, detail="Tên file không hợp lệ")
        
        upload_dir = get_upload_dir()
        file_path = os.path.join(upload_dir, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Tài liệu không tồn tại")
        
        # Get original filename from RAG metadata if available
        original_filename = filename
        for meta in rag_service.chunk_metadata:
            if meta["filename"] == filename and "original_filename" in meta:
                original_filename = meta["original_filename"]
                break
        
        # Get file extension
        file_ext = os.path.splitext(filename)[1].lower()
        
        # Set appropriate media type
        media_type = 'application/octet-stream'
        if file_ext == '.pdf':
            media_type = 'application/pdf'
        elif file_ext == '.txt':
            media_type = 'text/plain'
        
        # Return file for download
        return FileResponse(
            path=file_path,
            filename=original_filename,
            media_type=media_type,
            headers={
                'Content-Disposition': f'attachment; filename="{original_filename}"'
            }
        )
        
    except Exception as e:
        if "404" in str(e):
            raise e
        raise HTTPException(status_code=500, detail=f"Lỗi khi download tài liệu: {str(e)}")

@router.get("/documents/{filename}/view")
async def view_document(filename: str):
    """
    Xem tài liệu (PDF viewer hoặc text viewer)
    """
    try:
        # Validate filename
        if not filename or filename == "undefined":
            raise HTTPException(status_code=400, detail="Tên file không hợp lệ")
        
        upload_dir = get_upload_dir()
        file_path = os.path.join(upload_dir, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Tài liệu không tồn tại")
        
        file_ext = os.path.splitext(filename)[1].lower()
        
        if file_ext == '.pdf':
            # Get original filename from RAG metadata if available
            original_filename = filename
            for meta in rag_service.chunk_metadata:
                if meta["filename"] == filename and "original_filename" in meta:
                    original_filename = meta["original_filename"]
                    break
            
            # Return PDF file for viewing with original filename in header
            return FileResponse(
                path=file_path,
                media_type='application/pdf',
                headers={
                    'Content-Disposition': f'inline; filename="{original_filename}"'
                }
            )
        elif file_ext == '.txt':
            # Return text content directly
            content = get_file_content(file_path)
            if content is None:
                raise HTTPException(status_code=500, detail="Không thể đọc nội dung tài liệu")
            
            # Clean up content - remove extra quotes and fix newlines
            if content.startswith('"') and content.endswith('"'):
                content = content[1:-1]  # Remove surrounding quotes
            
            # Convert \n to actual newlines
            content = content.replace('\\n', '\n')
            
            # Return as plain text with proper headers
            from fastapi.responses import Response
            return Response(
                content=content,
                media_type='text/plain; charset=utf-8',
                headers={
                    'Content-Disposition': 'inline',
                    'Content-Type': 'text/plain; charset=utf-8'
                }
            )
        else:
            raise HTTPException(status_code=400, detail="File type không được hỗ trợ để xem")
        
    except Exception as e:
        if "404" in str(e):
            raise e
        raise HTTPException(status_code=500, detail=f"Lỗi khi xem tài liệu: {str(e)}")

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

@router.get("/documents/test-text/{filename}")
async def test_text_reading(filename: str):
    """
    Test endpoint để kiểm tra việc đọc file text
    """
    try:
        upload_dir = get_upload_dir()
        file_path = os.path.join(upload_dir, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File không tồn tại")
        
        # Đọc file trực tiếp
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_content = f.read()
        
        # Đọc qua get_file_content
        processed_content = get_file_content(file_path)
        
        return {
            "filename": filename,
            "raw_content_length": len(raw_content),
            "raw_content_start": repr(raw_content[:100]),
            "raw_content_end": repr(raw_content[-100:]),
            "processed_content_length": len(processed_content) if processed_content else 0,
            "processed_content_start": repr(processed_content[:100]) if processed_content else None,
            "processed_content_end": repr(processed_content[-100:]) if processed_content else None,
            "file_size_bytes": os.path.getsize(file_path)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi test: {str(e)}")

@router.get("/documents/raw-text/{filename}")
async def get_raw_text(filename: str):
    """
    Lấy nội dung file text thô, không qua xử lý
    """
    try:
        upload_dir = get_upload_dir()
        file_path = os.path.join(upload_dir, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File không tồn tại")
        
        # Đọc file trực tiếp
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Return raw content
        from fastapi.responses import Response
        return Response(
            content=content,
            media_type='text/plain; charset=utf-8'
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi đọc file: {str(e)}")
