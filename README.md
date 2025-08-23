# AI Chatbot RAG System

Hệ thống AI Chatbot với khả năng tìm kiếm và trả lời dựa trên tài liệu (RAG - Retrieval-Augmented Generation).

> **⚡ Quick Start**: Xem [QUICK_START.md](QUICK_START.md) để chạy project chỉ với 1 dòng lệnh!

## 🚀 Tính năng

- **Upload và quản lý tài liệu**: Hỗ trợ file TXT và PDF với validation
- **Tìm kiếm thông minh**: Sử dụng FAISS vector database với semantic search
- **Chat với AI**: Tương tác với tài liệu dự án thông qua chatbot RAG
- **🤖 Azure OpenAI Chat Integration**: Tự động xử lý kết quả RAG search thông qua Azure OpenAI Chat để tạo câu trả lời chất lượng cao
- **Tóm tắt tự động**: Tự động tóm tắt nội dung tài liệu
- **Tìm kiếm nâng cao**: Tìm kiếm theo relevance score và group theo document
- **Giao diện web**: React frontend với Tailwind CSS giống ChatGPT
- **Statistics Dashboard**: Thống kê real-time về tài liệu và hệ thống
- **Recent Documents**: Click để xem tài liệu trực tiếp từ sidebar
- **API RESTful**: FastAPI backend với function calling
- **Project-focused**: Chuyên biệt cho tài liệu dự án, không sử dụng kiến thức chung

## 🤖 Azure OpenAI Chat Integration

Hệ thống RAG đã được nâng cấp để tích hợp hoàn toàn với Azure OpenAI Chat:

### 🔄 **Luồng xử lý mới:**

1. **RAG Search**: Tìm kiếm semantic trong tài liệu sử dụng FAISS vector database
2. **Context Preparation**: Chuẩn bị context từ kết quả search với metadata đầy đủ
3. **Azure OpenAI Chat**: Gửi context và câu hỏi đến Azure OpenAI để xử lý
4. **Response Generation**: Azure OpenAI tạo câu trả lời chất lượng cao dựa trên context
5. **Frontend Display**: Hiển thị kết quả với thông tin về processing method và model

### 🎯 **Lợi ích:**

- **Chất lượng cao hơn**: Câu trả lời được tạo bởi Azure OpenAI thay vì chỉ context đơn giản
- **Context-aware**: Sử dụng lịch sử hội thoại để hiểu rõ hơn về câu hỏi
- **Project-focused**: Chỉ trả lời dựa trên tài liệu dự án, không sử dụng kiến thức chung
- **Fallback support**: Tự động chuyển về fallback mode nếu Azure OpenAI không khả dụng
- **Real-time monitoring**: Hiển thị processing method và model được sử dụng

### 🔧 **Cấu hình cần thiết:**

```env
# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_EMBEDDING_API_KEY=your_embedding_key
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-06-01

# Model Configuration
EMBEDDING_MODEL=text-embedding-3-small
CHAT_MODEL=GPT-4o-mini
```

### 📊 **Processing Methods:**

- **`azure_openai_chat`**: Xử lý thành công qua Azure OpenAI Chat
- **`fallback`**: Fallback mode khi Azure OpenAI không khả dụng
- **`document_summary`**: Tóm tắt tài liệu cụ thể
- **`file_list`**: Liệt kê danh sách tài liệu
- **`no_search_results`**: Không tìm thấy kết quả search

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

- **Python 3.8+** (Khuyến nghị Python 3.12)
- **Node.js 16+** (Khuyến nghị Node.js 18+)
- **Git**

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
cp env.example .env  # macOS/Linux
# Hoặc Windows:
copy env.example .env

# ⚠️ QUAN TRỌNG: Chỉnh sửa file .env với thông tin Azure OpenAI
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

### 4. Cài đặt script chạy tự động

**Windows:**
```bash
# Script đã sẵn sàng, không cần cài đặt gì thêm
# Nếu dùng PowerShell và bị chặn execution policy:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**macOS/Linux:**
```bash
# Cấp quyền thực thi cho script
chmod +x run_project.sh
```

### 5. 🔧 Xử lý lỗi dependencies (nếu cần)

Nếu gặp lỗi khi cài đặt dependencies, hãy thử:

```bash
cd backend
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Cài đặt lại các package có vấn đề
pip uninstall pydantic pydantic-core -y
pip install pydantic==2.7.4

pip uninstall numpy -y
pip install numpy

pip uninstall faiss-cpu -y
pip install faiss-cpu

pip uninstall langchain langchain-openai langchain-community langchain-core -y
pip install -r requirements.txt

# Kiểm tra import
python -c "import app.main; print('Import successful')"
```

## 🚀 Chạy ứng dụng (Chỉ 1 dòng lệnh!)

### ⚡ Cách chạy nhanh nhất:

**Windows:**
```bash
# Command Prompt:
run_project.bat

# PowerShell:
.\run_project.ps1

# Nếu bị chặn execution policy:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\run_project.ps1
```

**macOS/Linux:**
```bash
# Cấp quyền thực thi (chỉ cần làm 1 lần)
chmod +x run_project.sh

# Chạy project
./run_project.sh
```

**Hoặc sử dụng Python trực tiếp:**
```bash
python run_project.py
```

### 🎯 **Kết quả mong đợi:**
- ✅ Backend tự động khởi động tại: **http://localhost:8000**
- ✅ Frontend tự động khởi động tại: **http://localhost:3000**
- ✅ API Documentation tại: **http://localhost:8000/docs**
- ✅ Tự động dừng tất cả services khi nhấn **Ctrl+C**

---

### 🔧 Cách chạy thủ công (nếu cần):

#### Backend

```bash
cd backend

# Kích hoạt virtual environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Chạy server
python run_backend.py
```

Backend sẽ chạy tại: http://localhost:8000

#### Frontend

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
- `GET /api/documents/{filename}/view` - Xem tài liệu (PDF viewer hoặc text viewer)
- `GET /api/documents/{filename}/download` - Download tài liệu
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

### 🚀 **Kiểm tra project đã chạy thành công:**

1. **Backend**: Mở http://localhost:8000/docs - phải thấy Swagger UI
2. **Frontend**: Mở http://localhost:3000 - phải thấy giao diện web
3. **API Test**: Thử gọi API tại http://localhost:8000/api/documents

### 📖 **Sử dụng ứng dụng:**

1. **Upload tài liệu**: Sử dụng giao diện web để upload file TXT hoặc PDF
2. **Chat với AI**: Tương tác với tài liệu thông qua chatbot
3. **Quản lý tài liệu**: 
   - **👁️ Xem tài liệu**: Click vào icon mắt để xem PDF hoặc text
   - **⬇️ Download**: Click vào icon download để tải về máy
   - **🗑️ Xóa**: Click vào icon thùng rác để xóa tài liệu
4. **Tính năng xem nâng cao**:
   - **PDF Viewer**: Zoom, xoay, download trực tiếp
   - **Text Viewer**: Tìm kiếm, copy nội dung, download

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Test Azure OpenAI Chat integration
python test_azure_openai_integration.py

# Demo Azure OpenAI Chat features
python demo_azure_openai_chat.py

# Test RAG service
python test_chat_search.py

# Test upload functionality
python test_upload.py

# Test backend endpoints
python test_final.py

# Test document features (NEW!)
python test_document_features.py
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

### 🔧 Lỗi dependencies thường gặp

#### Lỗi pydantic/numpy/faiss
```bash
cd backend
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Cài đặt lại các package có vấn đề
pip uninstall pydantic pydantic-core -y
pip install pydantic==2.7.4

pip uninstall numpy -y
pip install numpy

pip uninstall faiss-cpu -y
pip install faiss-cpu
```

#### Lỗi langchain
```bash
pip uninstall langchain langchain-openai langchain-community langchain-core -y
pip install -r requirements.txt
```

#### Kiểm tra import thành công
```bash
python -c "import app.main; print('Import successful')"
```

### 🚨 Lỗi ECONNREFUSED
Nếu frontend gặp lỗi `ECONNREFUSED`:
1. **Kiểm tra backend có đang chạy không:**
   ```bash
   netstat -ano | findstr :8000  # Windows
   netstat -tulpn | grep :8000   # macOS/Linux
   ```

2. **Kiểm tra virtual environment:**
   ```bash
   cd backend
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # macOS/Linux
   ```

3. **Khởi động backend thủ công:**
   ```bash
   python run_backend.py
   ```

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
