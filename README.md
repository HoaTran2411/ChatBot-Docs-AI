# AI Chatbot RAG System

Hệ thống AI Chatbot với khả năng tìm kiếm và trả lời dựa trên tài liệu (RAG - Retrieval-Augmented Generation).

## 🚀 Tính năng

- **Upload và quản lý tài liệu**: Hỗ trợ file TXT và PDF
- **Tìm kiếm thông minh**: Sử dụng FAISS vector database
- **Chat với AI**: Tương tác với tài liệu thông qua chatbot
- **Giao diện web**: React frontend với Tailwind CSS
- **API RESTful**: FastAPI backend

## 📁 Cấu trúc dự án

```
Workshop_05/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── data/           # Dữ liệu và file upload
│   │   ├── models/         # Pydantic models
│   │   ├── routers/        # API endpoints
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utility functions
│   ├── requirements.txt    # Python dependencies
│   └── .env               # Environment variables
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   └── services/       # API services
│   └── package.json        # Node.js dependencies
└── README.md              # This file
```

## 🛠️ Cài đặt

### Yêu cầu hệ thống

- Python 3.8+
- Node.js 16+
- Git

### 1. Clone repository

```bash
git clone <repository-url>
cd Workshop_05
```

### 2. Setup Backend

```bash
cd backend

# Tạo virtual environment
python -m venv venv

# Kích hoạt virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt

# Tạo file .env từ template
cp env.example .env

# Chỉnh sửa file .env với thông tin Azure OpenAI
# AZURE_OPENAI_API_KEY=your_api_key
# AZURE_OPENAI_EMBEDDING_API_KEY=your_embedding_key
# AZURE_OPENAI_ENDPOINT=your_endpoint
```

### 3. Setup Frontend

```bash
cd frontend

# Cài đặt dependencies
npm install

# Hoặc sử dụng yarn
yarn install
```

## 🚀 Chạy ứng dụng

### Backend

```bash
cd backend

# Kích hoạt virtual environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Chạy server
python run_backend.py
```

Backend sẽ chạy tại: http://localhost:8000

### Frontend

```bash
cd frontend

# Chạy development server
npm run dev
# hoặc
yarn dev
```

Frontend sẽ chạy tại: http://localhost:3000

## 📝 Cấu hình

### Environment Variables (Backend)

Tạo file `.env` trong thư mục `backend/`:

```env
# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_EMBEDDING_API_KEY=your_embedding_key
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-06-01

# Model Configuration
EMBEDDING_MODEL=text-embedding-3-small
CHAT_MODEL=GPT-4o-mini

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000

# File Storage
UPLOAD_DIR=app/data/docs
FAISS_INDEX_DIR=app/data/faiss_index
```

## 🔧 API Endpoints

### Documents
- `POST /api/documents/upload` - Upload tài liệu
- `GET /api/documents` - Lấy danh sách tài liệu
- `GET /api/documents/{filename}` - Lấy nội dung tài liệu
- `DELETE /api/documents/{filename}` - Xóa tài liệu

### Chat
- `POST /api/chat` - Gửi tin nhắn chat
- `GET /api/chat/history` - Lấy lịch sử chat
- `DELETE /api/chat/history` - Xóa lịch sử chat

### Sessions
- `POST /api/chat/sessions` - Tạo session mới
- `GET /api/chat/sessions/{user_id}` - Lấy sessions của user
- `POST /api/chat/sessions/{session_id}/message` - Gửi tin nhắn trong session

## 📚 Sử dụng

1. **Upload tài liệu**: Sử dụng giao diện web để upload file TXT hoặc PDF
2. **Chat với AI**: Gửi câu hỏi về nội dung tài liệu
3. **Quản lý tài liệu**: Xem, tải xuống hoặc xóa tài liệu

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Test RAG service
python test_chat_search.py

# Test upload functionality
python test_upload.py

# Test backend endpoints
python test_final.py
```

### Frontend Tests

```bash
cd frontend

# Run tests
npm test
```

## 🔒 Bảo mật

- File `.env` chứa thông tin nhạy cảm và không được commit lên Git
- API keys được lưu trữ an toàn trong environment variables
- File upload được validate về type và size

## 🐛 Troubleshooting

### Lỗi 500 khi upload file
- Kiểm tra file `.env` có đúng cấu hình không
- Đảm bảo thư mục `app/data/` tồn tại
- Kiểm tra quyền ghi file

### Chatbot không trả lời đúng
- Kiểm tra Azure OpenAI API key và endpoint
- Đảm bảo tài liệu đã được upload thành công
- Kiểm tra FAISS index đã được tạo

### Frontend không kết nối được backend
- Đảm bảo backend đang chạy tại port 8000
- Kiểm tra CORS configuration
- Kiểm tra network connectivity

## 📄 License

MIT License

## 🤝 Contributing

1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Tạo Pull Request

## 📞 Support

Nếu gặp vấn đề, vui lòng tạo issue trên GitHub repository.
