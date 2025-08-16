from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import json

from ..services.rag_service import rag_service
from ..services.chat_session_service import chat_session_service
from ..models.chat_models import (
    ChatRequest, ChatResponse, ChatHistory, 
    CreateSessionRequest, ChatSession, SessionListResponse,
    SessionSummaryRequest
)

router = APIRouter()

# Legacy models for backward compatibility
class LegacyChatMessage(BaseModel):
    message: str
    doc_id: Optional[str] = None
    top_k: Optional[int] = 5

class LegacyChatResponse(BaseModel):
    answer: str
    sources: List[dict]
    chunks_used: int
    total_chunks: int
    timestamp: str

class LegacyChatHistory(BaseModel):
    messages: List[dict]
    total_messages: int

# In-memory chat history (legacy)
chat_history = []

# Legacy endpoint for backward compatibility
@router.post("/chat", response_model=LegacyChatResponse)
async def chat_with_rag_legacy(chat_message: LegacyChatMessage):
    """
    Gửi tin nhắn và nhận phản hồi từ RAG system
    """
    try:
        # Validate input
        if not chat_message.message.strip():
            raise HTTPException(status_code=400, detail="Tin nhắn không được để trống")
        
        # Check for special commands
        message_lower = chat_message.message.lower().strip()
        
        # Handle document list request
        if any(keyword in message_lower for keyword in ["danh sách", "list", "tài liệu", "documents", "files"]):
            from ..utils.file_utils import list_files_in_directory, get_upload_dir
            
            try:
                upload_dir = get_upload_dir()
                files = list_files_in_directory(upload_dir)
                
                if not files:
                    answer = "Hiện tại chưa có tài liệu nào được upload. Vui lòng upload một số tài liệu để bắt đầu."
                else:
                    answer = f"Danh sách tài liệu hiện có ({len(files)} tài liệu):\n\n"
                    for i, file_info in enumerate(files, 1):
                        # Get original filename from RAG metadata if available
                        original_filename = file_info["filename"]
                        for meta in rag_service.chunk_metadata:
                            if meta["filename"] == file_info["filename"] and "original_filename" in meta:
                                original_filename = meta["original_filename"]
                                break
                        
                        answer += f"{i}. **{original_filename}**\n"
                        answer += f"   - Loại file: {file_info['file_type'].upper()}\n"
                        answer += f"   - Kích thước: {file_info['size_mb']:.2f} MB\n"
                        answer += f"   - Chunks trong RAG: {sum(1 for meta in rag_service.chunk_metadata if meta['filename'] == file_info['filename'])}\n\n"
                
                response = {
                    "answer": answer,
                    "sources": [],
                    "chunks_used": 0,
                    "total_chunks": len(rag_service.document_chunks)
                }
                
            except Exception as e:
                response = {
                    "answer": f"Xin lỗi, có lỗi khi lấy danh sách tài liệu: {str(e)}",
                    "sources": [],
                    "chunks_used": 0,
                    "total_chunks": len(rag_service.document_chunks)
                }
        else:
            # Query RAG system for normal questions
            response = await rag_service.query(
                question=chat_message.message,
                top_k=chat_message.top_k
            )
        
        # Add to chat history
        from datetime import datetime
        current_time = datetime.now().isoformat()
        
        chat_entry = {
            "user_message": chat_message.message,
            "ai_response": response["answer"],
            "timestamp": current_time,
            "sources_count": len(response["sources"])
        }
        chat_history.append(chat_entry)
        
        # Limit chat history to last 100 messages
        if len(chat_history) > 100:
            chat_history.pop(0)
        
        # Return response
        return LegacyChatResponse(
            answer=response["answer"],
            sources=response["sources"],
            chunks_used=response["chunks_used"],
            total_chunks=response["total_chunks"],
            timestamp=current_time
        )
        
    except Exception as e:
        print(f"❌ Error in chat_with_rag: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi khi xử lý chat: {str(e)}")

# New session-based endpoints
@router.post("/chat/sessions", response_model=ChatSession)
async def create_chat_session(request: CreateSessionRequest):
    """
    Tạo session chat mới
    """
    try:
        session = chat_session_service.create_session(
            user_id=request.user_id,
            title=request.title
        )
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tạo session: {str(e)}")

@router.get("/chat/sessions/{user_id}", response_model=SessionListResponse)
async def get_user_sessions(user_id: str):
    """
    Lấy danh sách sessions của user
    """
    try:
        sessions = chat_session_service.get_user_sessions(user_id)
        return SessionListResponse(
            sessions=sessions,
            total_sessions=len(sessions)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy sessions: {str(e)}")

@router.post("/chat/sessions/{session_id}/message", response_model=ChatResponse)
async def send_message_with_session(session_id: str, request: ChatRequest):
    """
    Gửi tin nhắn trong session cụ thể với context history
    """
    try:
        # Validate session
        session = chat_session_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session không tồn tại")
        
        if session.user_id != request.user_id:
            raise HTTPException(status_code=403, detail="Không có quyền truy cập session này")
        
        # Get conversation context
        context = ""
        if request.include_history:
            context = chat_session_service.get_session_context(session_id, request.history_limit)
        
        # Query RAG system directly with the user's question
        # Don't include chat history context to prioritize document search
        rag_response = await rag_service.query(
            question=request.message,
            top_k=5
        )
        
        # Save message to session
        chat_message = chat_session_service.add_message(
            session_id=session_id,
            user_id=request.user_id,
            message=request.message,
            response=rag_response["answer"],
            metadata={
                "sources": rag_response["sources"],
                "chunks_used": rag_response["chunks_used"],
                "total_chunks": rag_response["total_chunks"]
            }
        )
        
        # Generate context summary
        context_summary = None
        if context:
            context_summary = f"Dựa trên {len(context.split('User:')) - 1} câu hỏi trước đó, "
        
        return ChatResponse(
            session_id=session_id,
            user_id=request.user_id,
            message=request.message,
            response=rag_response["answer"],
            timestamp=chat_message.timestamp,
            context_used=context.split('\n\n') if context else [],
            history_summary=context_summary
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi xử lý tin nhắn: {str(e)}")

@router.get("/chat/sessions/{session_id}/history", response_model=ChatHistory)
async def get_session_history(session_id: str, user_id: str, limit: Optional[int] = 20):
    """
    Lấy lịch sử chat của session
    """
    try:
        # Validate session
        session = chat_session_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session không tồn tại")
        
        if session.user_id != user_id:
            raise HTTPException(status_code=403, detail="Không có quyền truy cập session này")
        
        messages = chat_session_service.get_session_history(session_id, limit or 20)
        
        return ChatHistory(
            session_id=session_id,
            user_id=user_id,
            messages=messages,
            total_messages=len(messages),
            session_title=session.title
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy lịch sử: {str(e)}")

@router.post("/chat/sessions/{session_id}/summary")
async def get_session_summary(request: SessionSummaryRequest):
    """
    Tạo tóm tắt session
    """
    try:
        # Validate session
        session = chat_session_service.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session không tồn tại")
        
        if session.user_id != request.user_id:
            raise HTTPException(status_code=403, detail="Không có quyền truy cập session này")
        
        summary = chat_session_service.generate_session_summary(request.session_id)
        
        return {
            "session_id": request.session_id,
            "summary": summary,
            "message_count": session.message_count,
            "created_at": session.created_at,
            "updated_at": session.updated_at
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tạo tóm tắt: {str(e)}")

@router.delete("/chat/sessions/{session_id}")
async def delete_session(session_id: str, user_id: str):
    """
    Xóa session
    """
    try:
        success = chat_session_service.delete_session(session_id, user_id)
        if not success:
            raise HTTPException(status_code=404, detail="Session không tồn tại hoặc không có quyền xóa")
        
        return {"message": "Session đã được xóa thành công"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi xóa session: {str(e)}")

# Legacy endpoints for backward compatibility
@router.get("/chat/history", response_model=LegacyChatHistory)
async def get_chat_history(limit: Optional[int] = 50):
    """
    Lấy lịch sử chat
    """
    try:
        if limit and limit > 0:
            recent_history = chat_history[-limit:] if len(chat_history) > limit else chat_history
        else:
            recent_history = chat_history
        
        return ChatHistory(
            messages=recent_history,
            total_messages=len(chat_history)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy lịch sử chat: {str(e)}")

@router.delete("/chat/history")
async def clear_chat_history():
    """
    Xóa lịch sử chat
    """
    try:
        global chat_history
        chat_history.clear()
        return {"message": "Lịch sử chat đã được xóa"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi xóa lịch sử chat: {str(e)}")

@router.get("/chat/stats")
async def get_chat_stats():
    """
    Lấy thống kê về chat và RAG system
    """
    try:
        rag_stats = rag_service.get_stats()
        
        return {
            "chat_stats": {
                "total_messages": len(chat_history),
                "recent_messages": len(chat_history[-10:]) if chat_history else 0
            },
            "rag_stats": rag_stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy thống kê: {str(e)}")

@router.post("/chat/summarize")
async def summarize_document(doc_id: str):
    """
    Tóm tắt một document cụ thể
    """
    try:
        # Query RAG system với câu hỏi tóm tắt
        response = await rag_service.query(
            question="Hãy tóm tắt tài liệu này một cách ngắn gọn và dễ hiểu",
            top_k=10
        )
        
        return {
            "summary": response["answer"],
            "sources_used": len(response["sources"]),
            "document_id": doc_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tóm tắt tài liệu: {str(e)}")

@router.post("/chat/search")
async def search_in_documents(query: str, top_k: Optional[int] = 5):
    """
    Tìm kiếm thông tin trong documents
    """
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="Từ khóa tìm kiếm không được để trống")
        
        response = await rag_service.query(
            question=query,
            top_k=top_k
        )
        
        return {
            "query": query,
            "results": response["sources"],
            "total_results": len(response["sources"]),
            "answer": response["answer"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tìm kiếm: {str(e)}")
