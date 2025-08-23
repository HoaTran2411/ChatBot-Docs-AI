# RAG System - Updated Features

## 🎯 Tổng quan

Hệ thống RAG đã được cập nhật với các chức năng mới theo yêu cầu:

1. **Chatbot chỉ thao tác với tài liệu dự án** - Không trả lời câu hỏi ngoài tài liệu
2. **Các chức năng chính**: `summarize_document`, `search_documents`, `list_documents`
3. **Lưu lịch sử hội thoại** để sử dụng làm context cho các câu hỏi tiếp theo
4. **Context-aware responses** - Bot hiểu "tài liệu đó" từ cuộc hội thoại trước

## 🚀 Các chức năng mới

### 1. `list_documents()` → Danh sách tất cả tài liệu

**Endpoint:** `GET /api/chat/documents`

**Mô tả:** Trả về danh sách tất cả tài liệu đã upload với thông tin chi tiết.

**Response:**
```json
{
  "documents": [
    {
      "filename": "abc123.txt",
      "original_filename": "API_Design.txt",
      "chunk_count": 15,
      "file_type": "TXT"
    }
  ],
  "total_documents": 1,
  "message": "Tìm thấy 1 tài liệu trong hệ thống"
}
```

### 2. `summarize_document(document_name)` → Tóm tắt nội dung tài liệu

**Endpoint:** `POST /api/chat/summarize`

**Mô tả:** Tóm tắt nội dung của một tài liệu cụ thể.

**Request:**
```json
{
  "document_name": "API_Design.txt"
}
```

**Response:**
```json
{
  "summary": "Tài liệu API_Design.txt mô tả...",
  "chunks_used": 15,
  "document_name": "API_Design.txt"
}
```

### 3. `search_documents(query)` → Tìm kiếm tài liệu

**Endpoint:** `POST /api/chat/search-documents`

**Mô tả:** Tìm kiếm và trả về danh sách tài liệu có nội dung liên quan đến query.

**Request:**
```json
{
  "query": "API design",
  "top_k": 5
}
```

**Response:**
```json
{
  "results": [
    {
      "filename": "abc123.txt",
      "original_filename": "API_Design.txt",
      "chunks": [...],
      "total_score": 0.85,
      "chunk_count": 3
    }
  ],
  "total_found": 1,
  "query": "API design",
  "message": "Tìm thấy 1 tài liệu liên quan đến 'API design'"
}
```

## 💬 Conversation Context

### Context-Aware Chat

Bot giờ đây có thể hiểu context từ cuộc hội thoại trước:

**Ví dụ:**
```
User: "Tài liệu nào nói về API?"
Bot: "Có tài liệu API_Design.pdf"

User: "Tóm tắt tài liệu đó"
Bot: "Tài liệu API_Design.pdf mô tả..."  # Bot hiểu "tài liệu đó" = API_Design.pdf
```

### Session-based Chat

**Tạo session mới:**
```bash
POST /api/chat/sessions
{
  "user_id": "user123",
  "title": "API Discussion"
}
```

**Gửi tin nhắn với context:**
```bash
POST /api/chat/sessions/{session_id}/message
{
  "session_id": "session_id",
  "user_id": "user123",
  "message": "Tóm tắt tài liệu đó",
  "include_history": true,
  "history_limit": 5
}
```

## 🚫 Project-Only Responses

Bot chỉ trả lời dựa trên tài liệu dự án:

**Câu hỏi về tài liệu dự án:**
```
User: "Tài liệu nào nói về API?"
Bot: "Có tài liệu API_Design.pdf..." ✅
```

**Câu hỏi ngoài tài liệu:**
```
User: "Làm thế nào để nấu cơm?"
Bot: "Xin lỗi, tôi chỉ có thể trả lời dựa trên tài liệu dự án đã được tải lên." ✅
```

## 🔧 API Endpoints

### New Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/chat/documents` | Lấy danh sách tài liệu |
| `POST` | `/api/chat/summarize` | Tóm tắt tài liệu |
| `POST` | `/api/chat/search-documents` | Tìm kiếm tài liệu |
| `POST` | `/api/chat/sessions` | Tạo session mới |
| `POST` | `/api/chat/sessions/{id}/message` | Gửi tin nhắn với context |

### Legacy Endpoints (Backward Compatible)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/chat` | Chat cũ (vẫn hoạt động) |
| `GET` | `/api/chat/history` | Lịch sử chat cũ |

## 🧪 Testing

### Test Scripts

1. **`test_new_features.py`** - Test các chức năng mới
2. **`demo_api_usage.py`** - Demo API endpoints

### Chạy Test

```bash
cd backend

# Test chức năng mới
python test_new_features.py

# Demo API (cần backend đang chạy)
python demo_api_usage.py
```

## 📝 Ví dụ sử dụng

### 1. Lấy danh sách tài liệu
```bash
curl -X GET "http://localhost:8000/api/chat/documents"
```

### 2. Tóm tắt tài liệu
```bash
curl -X POST "http://localhost:8000/api/chat/summarize" \
  -H "Content-Type: application/json" \
  -d '{"document_name": "API_Design.txt"}'
```

### 3. Tìm kiếm tài liệu
```bash
curl -X POST "http://localhost:8000/api/chat/search-documents" \
  -H "Content-Type: application/json" \
  -d '{"query": "API design", "top_k": 5}'
```

### 4. Chat với context
```bash
# Tạo session
curl -X POST "http://localhost:8000/api/chat/sessions" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123", "title": "Test"}'

# Gửi tin nhắn với context
curl -X POST "http://localhost:8000/api/chat/sessions/{session_id}/message" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "{session_id}",
    "user_id": "user123",
    "message": "Tóm tắt tài liệu đó",
    "include_history": true,
    "history_limit": 5
  }'
```

## 🔄 Migration từ phiên bản cũ

### Thay đổi trong code

1. **RAG Service:**
   - Thêm `conversation_context` parameter trong `query()`
   - Cải thiện `list_documents()` để trả về thông tin chi tiết
   - Thêm logic project-only responses

2. **Chat Router:**
   - Thêm endpoints mới cho các chức năng cụ thể
   - Cải thiện session-based chat với context
   - Giữ backward compatibility

3. **Models:**
   - Không thay đổi (backward compatible)

### Backward Compatibility

- Tất cả endpoints cũ vẫn hoạt động
- Chat cũ vẫn hoạt động bình thường
- Không cần thay đổi frontend code

## 🚨 Lưu ý quan trọng

1. **Project-only responses:** Bot chỉ trả lời dựa trên tài liệu dự án
2. **Context handling:** Sử dụng `include_history: true` để có context
3. **Session management:** Mỗi session lưu trữ lịch sử riêng biệt
4. **Error handling:** Tất cả endpoints đều có error handling đầy đủ

## 📚 Tham khảo

- [Workshop Requirements](docs/workshop_requirements.md)
- [API Documentation](http://localhost:8000/docs) (khi backend đang chạy)
- [Test Scenarios](docs/test_scenarios.md)
