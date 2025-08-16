# Workshop AI Chatbot RAG - Yêu cầu chi tiết

## 🎯 Mục tiêu workshop

Xây dựng hệ thống **AI Chatbot quản lý và tương tác với tài liệu dự án** sử dụng kỹ thuật RAG (Retrieval-Augmented Generation).

## 🚀 Yêu cầu chức năng

### 1. Chatbot RAG
- **Retrieval System**: Sử dụng FAISS hoặc Pinecone để lưu trữ vector embeddings
- **Generation**: Sử dụng Azure OpenAI GPT-4o-mini để sinh câu trả lời
- **Langchain Integration**: Xây dựng retrieval chain và quản lý hội thoại
- **Chức năng chính**:
  - Hỏi đáp liên quan đến tài liệu
  - Tóm tắt tài liệu
  - Tìm kiếm đoạn nội dung trong tài liệu
  - Hiển thị sources tham khảo

### 2. Quản lý tài liệu
- **Upload**: Hỗ trợ file txt, pdf
- **Delete**: Xóa tài liệu khỏi hệ thống
- **View**: Xem danh sách tài liệu đã upload
- **Processing**: Tự động xử lý và index tài liệu

## 🎨 Yêu cầu giao diện

### Giao diện chính (Chatbot UI)
- **Chat Interface**: Giống giao diện ChatGPT
  - Khung chat với lịch sử hội thoại
  - Input field để nhập tin nhắn
  - Hiển thị tin nhắn với avatars
  - Loading indicators
  - Error handling

- **Sidebar Navigation**:
  - "New Chat" - Tạo cuộc hội thoại mới
  - "Manage Documents" - Chuyển sang trang quản lý tài liệu
  - Recent documents
  - Settings & Help

### Giao diện quản lý tài liệu
- **Upload Section**:
  - File picker (txt, pdf)
  - Progress indicator
  - Validation (file type, size)
  
- **Documents List**:
  - Danh sách tài liệu với metadata
  - File size, type, upload date
  - Chunks count trong RAG system
  - Delete functionality
  
- **Statistics Dashboard**:
  - Tổng số tài liệu
  - Tổng dung lượng
  - Tổng chunks
  - LLM availability

## 🛠️ Công nghệ yêu cầu

### Backend
- **Framework**: Python FastAPI
- **Vector DB**: FAISS (ưu tiên), có thể tùy chọn Pinecone
- **AI Integration**: 
  - Langchain framework
  - Azure OpenAI GPT-4o-mini
  - Sentence Transformers cho embeddings
- **File Processing**: PyPDF2, text processing
- **Storage**: Local file system + FAISS index

### Frontend
- **Framework**: React 18
- **Styling**: TailwindCSS
- **UI Components**: Custom components giống ChatGPT
- **State Management**: React Context + useReducer
- **HTTP Client**: Axios
- **Build Tool**: Vite

### Function Calling
- Sử dụng Langchain/Azure OpenAI function calling
- Các hành động: tóm tắt tài liệu, tìm kiếm tài liệu
- Structured output cho responses

## 📁 Cấu trúc dự án

```
project-root/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py         # Entry point
│   │   ├── routers/        # API routes
│   │   │   ├── chat.py     # Chat endpoints
│   │   │   └── documents.py # Document management
│   │   ├── services/       # Business logic
│   │   │   ├── rag_service.py # RAG system
│   │   │   └── embedding_service.py # Embeddings
│   │   ├── utils/          # Utility functions
│   │   │   └── file_utils.py # File processing
│   │   └── data/           # Data storage
│   │       ├── docs/       # Uploaded files
│   │       └── faiss_index/ # FAISS index
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example        # Environment template
│   └── README.md           # Backend documentation
├── frontend/                # React frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/          # Page components
│   │   ├── contexts/       # React contexts
│   │   ├── services/       # API services
│   │   └── App.jsx         # Main app
│   ├── package.json        # Node dependencies
│   ├── tailwind.config.js  # TailwindCSS config
│   └── README.md           # Frontend documentation
├── docs/                    # Project documentation
├── docker-compose.yml       # Docker setup
└── README.md                # Project overview
```

## 🔑 Cấu hình môi trường

### Backend Environment Variables
```bash
# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your_azure_openai_api_key
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-07-01-preview
AZURE_OPENAI_DEPLOYMENT_NAME=your-deployment-name

# Model Configuration
EMBEDDING_MODEL=text-embedding-3-large
CHAT_MODEL=gpt-4o-mini

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000

# File Storage
UPLOAD_DIR=app/data/docs
FAISS_INDEX_DIR=app/data/faiss_index
```

## 🧪 Mock Data

### Sample Documents
- **sample_document.txt**: Tài liệu về RAG system
- **workshop_guide.txt**: Hướng dẫn workshop AI
- Các file PDF mẫu (nếu cần)

### Test Scenarios
1. Upload tài liệu mẫu
2. Test RAG functionality với câu hỏi
3. Test document management
4. Test chat interface
5. Test error handling

## 📊 Output mong muốn

### Functional Requirements
- ✅ Chatbot có thể trả lời câu hỏi về tài liệu
- ✅ Hệ thống có thể tóm tắt tài liệu
- ✅ Tìm kiếm thông tin liên quan trong tài liệu
- ✅ Upload/delete tài liệu (txt, pdf)
- ✅ Giao diện giống ChatGPT
- ✅ Sidebar navigation với Manage Documents

### Technical Requirements
- ✅ Code project đầy đủ, cấu trúc thư mục như yêu cầu
- ✅ README.md có hướng dẫn setup và chạy
- ✅ .env.example trong backend
- ✅ Backend code đọc config từ .env
- ✅ Mock data sẵn sàng để test
- ✅ Docker setup (tùy chọn)

### Quality Requirements
- ✅ Code clean, well-structured
- ✅ Error handling đầy đủ
- ✅ Responsive design
- ✅ Modern UI/UX
- ✅ Proper documentation

## 🚀 Hướng dẫn triển khai

### 1. Setup Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Chỉnh sửa .env với API keys
uvicorn app.main:app --reload
```

### 2. Setup Frontend
```bash
cd frontend
npm install
npm run dev
```

### 3. Test System
1. Upload tài liệu mẫu
2. Test chat functionality
3. Test document management
4. Verify RAG responses

## 📝 Notes

- Workshop tập trung vào việc xây dựng hệ thống hoàn chỉnh
- Ưu tiên functionality hơn performance optimization
- Code phải có thể chạy được ngay sau khi setup
- Documentation phải rõ ràng và đầy đủ
