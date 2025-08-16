# AI Chatbot RAG - Kiến trúc thiết kế

## 🏗️ Tổng quan kiến trúc

Hệ thống AI Chatbot RAG được thiết kế theo kiến trúc microservices với frontend và backend tách biệt, sử dụng REST API để giao tiếp.

```
┌─────────────────┐    HTTP/HTTPS    ┌─────────────────┐
│   Frontend      │ ◄──────────────► │    Backend      │
│   (React)       │                  │   (FastAPI)     │
└─────────────────┘                  └─────────────────┘
                                              │
                                              ▼
                                    ┌─────────────────┐
                                    │   RAG System    │
                                    └─────────────────┘
                                              │
                                              ▼
                                    ┌─────────────────┐
                                    │  Vector Store   │
                                    │    (FAISS)      │
                                    └─────────────────┘
                                              │
                                              ▼
                                    ┌─────────────────┐
                                    │  Azure OpenAI   │
                                    │   (GPT-4o)     │
                                    └─────────────────┘
```

## 🔧 Backend Architecture

### 1. FastAPI Application Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── routers/             # API route handlers
│   │   ├── chat.py          # Chat endpoints
│   │   └── documents.py     # Document management
│   ├── services/            # Business logic layer
│   │   ├── rag_service.py   # RAG system core
│   │   └── embedding_service.py # Embedding generation
│   ├── utils/               # Utility functions
│   │   └── file_utils.py    # File processing
│   └── data/                # Data storage
│       ├── docs/            # Uploaded documents
│       └── faiss_index/     # FAISS vector index
```

### 2. API Endpoints

#### Chat API (`/api/chat`)
- `POST /chat` - Gửi tin nhắn và nhận phản hồi
- `GET /chat/history` - Lấy lịch sử chat
- `DELETE /chat/history` - Xóa lịch sử chat
- `GET /chat/stats` - Thống kê chat
- `POST /chat/summarize` - Tóm tắt tài liệu
- `POST /chat/search` - Tìm kiếm trong tài liệu

#### Documents API (`/api/documents`)
- `POST /documents/upload` - Upload tài liệu mới
- `GET /documents` - Lấy danh sách tài liệu
- `GET /documents/{filename}` - Lấy nội dung tài liệu
- `DELETE /documents/{filename}` - Xóa tài liệu
- `GET /documents/stats` - Thống kê tài liệu
- `POST /documents/reindex` - Reindex tất cả tài liệu

### 3. RAG System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Document      │───►│  Text Chunking  │───►│   Embedding     │
│   Upload        │    │                 │    │   Generation    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │  FAISS Index    │◄───│  Vector Store   │
                       │                 │    │                 │
                       └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  Query Search   │
                       │                 │
                       └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │  Context        │───►│  LLM Response   │
                       │  Retrieval      │    │  Generation     │
                       └─────────────────┘    └─────────────────┘
```

### 4. Data Flow

#### Document Processing Flow
1. **Upload**: User upload file (PDF/TXT)
2. **Text Extraction**: Extract text content từ file
3. **Chunking**: Chia text thành chunks nhỏ (1000 chars, overlap 200)
4. **Embedding**: Tạo vector embeddings cho từng chunk
5. **Indexing**: Lưu embeddings vào FAISS index
6. **Metadata**: Lưu thông tin chunks và metadata

#### Query Processing Flow
1. **User Query**: User gửi câu hỏi
2. **Query Embedding**: Tạo embedding cho câu hỏi
3. **Vector Search**: Tìm kiếm chunks tương tự trong FAISS
4. **Context Retrieval**: Lấy top-k chunks liên quan
5. **LLM Generation**: Sinh câu trả lời dựa trên context
6. **Response**: Trả về câu trả lời + sources

## 🎨 Frontend Architecture

### 1. React Component Structure

```
frontend/src/
├── App.jsx                 # Main application component
├── main.jsx                # Application entry point
├── index.css               # Global styles
├── components/             # Reusable UI components
│   ├── Sidebar.jsx         # Navigation sidebar
│   └── ChatMessage.jsx     # Individual chat message
├── pages/                  # Page components
│   ├── ChatPage.jsx        # Main chat interface
│   └── ManageDocsPage.jsx  # Document management
├── contexts/               # React contexts
│   └── ChatContext.jsx     # Chat state management
└── services/               # API services
    └── api.js              # HTTP client & API calls
```

### 2. State Management

#### ChatContext State
```javascript
const initialState = {
  messages: [],           // Chat messages
  isLoading: false,       // Loading state
  error: null,           // Error messages
  documents: [],         // Available documents
  currentDocument: null   // Currently selected document
}
```

#### State Actions
- `ADD_MESSAGE` - Thêm tin nhắn mới
- `SET_LOADING` - Set loading state
- `SET_ERROR` - Set error message
- `SET_DOCUMENTS` - Update documents list
- `CLEAR_MESSAGES` - Xóa lịch sử chat

### 3. Component Communication

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   ChatPage      │───►│  ChatContext    │───►│   API Service   │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ ChatMessage     │    │ ManageDocsPage  │    │   Backend API   │
│ Component       │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🔐 Security & Configuration

### 1. Environment Configuration
- **Backend**: Sử dụng `python-dotenv` để load `.env`
- **Frontend**: Sử dụng Vite environment variables
- **Sensitive Data**: API keys, endpoints trong `.env`

### 2. CORS Configuration
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. File Upload Security
- File type validation (.txt, .pdf only)
- File size limits (10MB max)
- Unique filename generation
- Path traversal protection

## 📊 Data Models

### 1. Chat Message Model
```python
class ChatMessage(BaseModel):
    message: str
    doc_id: Optional[str] = None
    top_k: Optional[int] = 5

class ChatResponse(BaseModel):
    answer: str
    sources: List[dict]
    chunks_used: int
    total_chunks: int
    timestamp: str
```

### 2. Document Model
```python
class DocumentInfo(BaseModel):
    filename: str
    file_path: str
    size_mb: float
    file_type: str
    created_time: float
    chunks_in_rag: int = 0
```

### 3. RAG Response Model
```python
class RAGResponse(BaseModel):
    answer: str
    sources: List[Dict]
    chunks_used: int
    total_chunks: int
```

## 🚀 Performance Considerations

### 1. Backend Optimization
- **Async Processing**: Sử dụng FastAPI async/await
- **Batch Operations**: Batch embedding generation
- **Caching**: Cache FAISS index trong memory
- **Chunking Strategy**: Optimal chunk size và overlap

### 2. Frontend Optimization
- **Lazy Loading**: Load components khi cần
- **Virtual Scrolling**: Cho chat history dài
- **Debouncing**: Debounce search inputs
- **Memoization**: React.memo cho components

### 3. Vector Search Optimization
- **FAISS Index Type**: IndexFlatIP cho cosine similarity
- **Top-K Search**: Configurable top-k results
- **Similarity Threshold**: Filter low-similarity results

## 🔄 Error Handling

### 1. Backend Error Handling
```python
try:
    # Operation
    result = await some_operation()
    return result
except Exception as e:
    logger.error(f"Error: {str(e)}")
    raise HTTPException(status_code=500, detail=str(e))
```

### 2. Frontend Error Handling
```javascript
try {
    const response = await api.sendMessage(message)
    // Handle success
} catch (error) {
    setError(error.message)
    // Show error UI
}
```

### 3. Graceful Degradation
- Fallback to local embedding nếu Azure OpenAI unavailable
- Simple text search nếu LLM unavailable
- File upload validation với user feedback

## 📈 Scalability Considerations

### 1. Horizontal Scaling
- **Stateless Backend**: Có thể scale multiple instances
- **Shared Storage**: FAISS index có thể share qua network
- **Load Balancer**: Route requests đến multiple backends

### 2. Vertical Scaling
- **Memory**: Tăng memory cho large FAISS index
- **CPU**: Tăng CPU cho embedding generation
- **Storage**: Tăng storage cho documents

### 3. Future Enhancements
- **Database**: Migrate từ file system sang database
- **Redis Cache**: Cache frequent queries
- **CDN**: Serve static files qua CDN
- **Microservices**: Split thành multiple services

## 🧪 Testing Strategy

### 1. Backend Testing
- **Unit Tests**: Test individual functions
- **Integration Tests**: Test API endpoints
- **Mock Data**: Test với sample documents
- **Error Scenarios**: Test error handling

### 2. Frontend Testing
- **Component Tests**: Test React components
- **Integration Tests**: Test API integration
- **User Flow Tests**: Test complete user journeys
- **Responsive Tests**: Test mobile/desktop views

### 3. End-to-End Testing
- **Document Upload**: Complete upload flow
- **Chat Interaction**: Complete chat flow
- **Error Handling**: Test error scenarios
- **Performance**: Test với large documents

## 📚 Documentation

### 1. API Documentation
- **FastAPI Auto-docs**: `/docs` endpoint
- **OpenAPI Schema**: Machine-readable API spec
- **Example Requests**: Sample API calls
- **Error Codes**: Complete error documentation

### 2. Code Documentation
- **Docstrings**: Python function documentation
- **JSDoc**: JavaScript function documentation
- **README Files**: Setup và usage instructions
- **Architecture Diagrams**: System design documentation

## 🔮 Future Roadmap

### 1. Short Term (1-3 months)
- User authentication
- Document versioning
- Advanced search filters
- Export functionality

### 2. Medium Term (3-6 months)
- Multi-language support
- Real-time collaboration
- Mobile app
- Advanced analytics

### 3. Long Term (6+ months)
- Enterprise features
- Advanced AI models
- Integration APIs
- Cloud deployment
