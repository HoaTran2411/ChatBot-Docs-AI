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
    Gửi tin nhắn và nhận phản hồi từ RAG system với Azure OpenAI Chat
    """
    try:
        print(f"📨 Legacy chat endpoint: {chat_message.message[:100]}...")
        
        # Validate input
        if not chat_message.message.strip():
            raise HTTPException(status_code=400, detail="Tin nhắn không được để trống")
        
        # Query RAG system with Azure OpenAI Chat
        response = await rag_service.query(
            question=chat_message.message,
            top_k=chat_message.top_k or 5
        )
        
        print(f"✅ Legacy chat response: {response.get('processing_method', 'unknown')} method")
        
        # Add to chat history
        from datetime import datetime
        current_time = datetime.now().isoformat()
        
        chat_entry = {
            "user_message": chat_message.message,
            "ai_response": response["answer"],
            "timestamp": current_time,
            "sources_count": len(response["sources"]),
            "processing_method": response.get("processing_method", "unknown"),
            "model_used": response.get("model_used", "unknown")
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
        print(f"❌ Error in legacy chat_with_rag: {str(e)}")
        import traceback
        traceback.print_exc()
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
    Gửi tin nhắn trong session cụ thể với context history và Azure OpenAI Chat
    """
    try:
        print(f"📨 Processing message in session {session_id}: {request.message[:100]}...")
        
        # Validate session
        session = chat_session_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session không tồn tại")
        
        if session.user_id != request.user_id:
            raise HTTPException(status_code=403, detail="Không có quyền truy cập session này")
        
        # Get conversation context for better understanding
        conversation_context = ""
        if request.include_history:
            conversation_context = chat_session_service.get_session_context(session_id, request.history_limit)
            print(f"📚 Conversation context loaded: {len(conversation_context)} characters")
        
        # Query RAG system with conversation context
        print(f"🔍 Querying RAG system with Azure OpenAI Chat...")
        rag_response = await rag_service.query(
            question=request.message,
            top_k=5,
            conversation_context=conversation_context
        )
        
        print(f"✅ RAG response received: {rag_response.get('processing_method', 'unknown')} method")
        print(f"📊 Chunks used: {rag_response.get('chunks_used', 0)}")
        
        # Save message to session
        chat_message = chat_session_service.add_message(
            session_id=session_id,
            user_id=request.user_id,
            message=request.message,
            response=rag_response["answer"],
            metadata={
                "sources": rag_response["sources"],
                "chunks_used": rag_response["chunks_used"],
                "total_chunks": rag_response["total_chunks"],
                "processing_method": rag_response.get("processing_method", "unknown"),
                "model_used": rag_response.get("model_used", "unknown")
            }
        )
        
        # Generate context summary
        context_summary = None
        if conversation_context:
            context_summary = f"Dựa trên {len(conversation_context.split('User:')) - 1} câu hỏi trước đó, "
        
        return ChatResponse(
            session_id=session_id,
            user_id=request.user_id,
            message=request.message,
            response=rag_response["answer"],
            timestamp=chat_message.timestamp,
            context_used=conversation_context.split('\n\n') if conversation_context else [],
            history_summary=context_summary,
            metadata={
                "processing_method": rag_response.get("processing_method", "unknown"),
                "model_used": rag_response.get("model_used", "unknown"),
                "chunks_used": rag_response.get("chunks_used", 0),
                "total_chunks": rag_response.get("total_chunks", 0)
            }
        )
        
    except Exception as e:
        print(f"❌ Error in send_message_with_session: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Lỗi khi xử lý tin nhắn: {str(e)}")

@router.post("/chat/summarize")
async def summarize_document(request: dict):
    """
    Tóm tắt tài liệu cụ thể
    """
    try:
        document_name = request.get("document_name")
        if not document_name:
            raise HTTPException(status_code=400, detail="document_name là bắt buộc")
        
        summary_result = await rag_service.summarize_document(document_name)
        return summary_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tóm tắt tài liệu: {str(e)}")

@router.post("/chat/search")
async def search_documents(request: dict):
    """
    Tìm kiếm nâng cao trong tài liệu
    """
    try:
        query = request.get("query")
        top_k = request.get("top_k", 10)
        
        if not query:
            raise HTTPException(status_code=400, detail="Query là bắt buộc")
        
        search_result = await rag_service.search_documents(query, top_k)
        return search_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tìm kiếm: {str(e)}")

@router.get("/chat/list-documents")
async def list_documents():
    """
    Lấy danh sách tất cả tài liệu đã upload
    """
    try:
        documents = rag_service.list_documents()
        return {
            "documents": documents,
            "total_documents": len(documents),
            "message": f"Tìm thấy {len(documents)} tài liệu trong hệ thống"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy danh sách tài liệu: {str(e)}")

@router.get("/chat/project-info")
async def get_project_info():
    """
    Lấy thông tin tổng quan về dự án từ tài liệu
    """
    try:
        # Get project summary from RAG system using available documents
        project_summary = "Thông tin dự án từ tài liệu:\n\n"
        
        # Get unique documents from RAG metadata
        documents = rag_service.list_documents()
        
        if not documents:
            return {
                "project_summary": "Chưa có tài liệu nào được upload vào hệ thống.",
                "total_documents": 0,
                "document_types": []
            }
        
        # Get summary for each document
        for doc in documents:
            try:
                summary_result = await rag_service.summarize_document(doc["filename"])
                project_summary += f"📄 {doc['original_filename']}:\n{summary_result['summary']}\n\n"
            except Exception as e:
                project_summary += f"📄 {doc['original_filename']}:\nKhông thể tóm tắt tài liệu này.\n\n"
        
        return {
            "project_summary": project_summary,
            "total_documents": len(documents),
            "document_types": list(set(doc["file_type"] for doc in documents))
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy thông tin dự án: {str(e)}")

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

# New specific function endpoints
@router.post("/chat/summarize-document")
async def summarize_specific_document(request: dict):
    """
    Tóm tắt một document cụ thể theo tên
    """
    try:
        document_name = request.get("document_name")
        if not document_name:
            raise HTTPException(status_code=400, detail="document_name là bắt buộc")
        
        summary_result = await rag_service.summarize_document(document_name)
        return summary_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tóm tắt tài liệu: {str(e)}")

@router.post("/chat/search-documents")
async def search_in_documents(request: dict):
    """
    Tìm kiếm thông tin trong documents
    """
    try:
        query = request.get("query")
        top_k = request.get("top_k", 5)
        
        if not query or not query.strip():
            raise HTTPException(status_code=400, detail="Từ khóa tìm kiếm không được để trống")
        
        search_result = await rag_service.search_documents(query, top_k)
        return search_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi tìm kiếm: {str(e)}")

@router.get("/chat/documents")
async def get_all_documents():
    """
    Lấy danh sách tất cả tài liệu
    """
    try:
        documents = rag_service.list_documents()
        return {
            "documents": documents,
            "total_documents": len(documents),
            "message": f"Tìm thấy {len(documents)} tài liệu trong hệ thống"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi lấy danh sách tài liệu: {str(e)}")
