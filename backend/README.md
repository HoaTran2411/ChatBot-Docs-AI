# Backend - AI Chatbot RAG

Backend FastAPI cho hệ thống AI Chatbot RAG với tích hợp FAISS, Langchain và Azure OpenAI.

## 🚀 Cài đặt

### 1. Tạo virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 2. Cài đặt dependencies

#### Option 1: Sử dụng script (khuyến nghị)
```bash
python install_deps.py
```

#### Option 2: Cài đặt thủ công
```bash
# Cài đặt từng package để tránh lỗi
pip install numpy fastapi uvicorn[standard] python-dotenv python-multipart
pip install faiss-cpu --no-cache-dir
pip install langchain langchain-openai langchain-community
pip install openai pypdf2 pydantic aiofiles sentence-transformers

# Hoặc cài đặt tất cả (có thể gặp lỗi)
pip install -r requirements.txt
```

### 3. Cấu hình môi trường
```bash
cp env.example .env
# Chỉnh sửa .env với API keys thực tế
```

### 4. Chạy ứng dụng

#### Option 1: Sử dụng script (khuyến nghị)
```bash
python run_backend.py
```

#### Option 2: Sử dụng uvicorn trực tiếp
```bash
# Từ thư mục backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Hoặc từ thư mục gốc project
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📁 Cấu trúc thư mục

```
backend/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── routers/             # API routes
│   ├── services/            # Business logic
│   ├── utils/               # Utility functions
│   └── data/                # Data storage
├── requirements.txt          # Python dependencies
├── env.example              # Environment variables template
└── README.md                # This file
```

## 🔧 API Endpoints

### Chat
- `POST /chat` - Gửi tin nhắn và nhận phản hồi từ RAG system

### Documents
- `POST /documents/upload` - Upload tài liệu mới
- `GET /documents` - Lấy danh sách tài liệu
- `DELETE /documents/{doc_id}` - Xóa tài liệu

## 🧪 Test

### 1. Test Dependencies
```bash
# Test từng package
python test_imports.py

# Test toàn bộ backend
python test_backend.py
```

### 2. Test API Endpoints
```bash
# Test health check
curl http://localhost:8000/health

# Test chat API
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "Tóm tắt tài liệu", "doc_id": "sample_doc"}'
```

## 📊 Environment Variables

### Azure OpenAI Configuration
- `AZURE_OPENAI_API_KEY`: API key cho chat model (GPT-4o-mini)
- `AZURE_OPENAI_EMBEDDING_API_KEY`: API key cho embedding model (text-embedding-3-small)
- `AZURE_OPENAI_ENDPOINT`: Azure OpenAI endpoint URL
- `AZURE_OPENAI_API_VERSION`: API version (2024-07-01-preview)
- `AZURE_OPENAI_DEPLOYMENT_NAME`: Tên deployment cho chat model (optional, default: gpt-4o-mini)
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME`: Tên deployment cho embedding model (optional, default: text-embedding-3-small)

### Model Configuration
- `EMBEDDING_MODEL`: Tên model embedding (text-embedding-3-small)
- `CHAT_MODEL`: Tên model chat (gpt-4o-mini)

### Application Configuration
- `DEBUG`: Debug mode (True/False)
- `HOST`: Host binding (0.0.0.0)
- `PORT`: Port number (8000)

### File Storage
- `UPLOAD_DIR`: Thư mục lưu tài liệu upload
- `FAISS_INDEX_DIR`: Thư mục lưu FAISS index

Xem file `env.example` để biết chi tiết và giá trị mẫu.

## 🔍 Debug

Set `DEBUG=True` trong `.env` để bật debug mode.
