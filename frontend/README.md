# Frontend - AI Chatbot RAG

React frontend cho hệ thống AI Chatbot RAG với giao diện giống ChatGPT.

## 🚀 Cài đặt

### 1. Cài đặt dependencies
```bash
npm install
```

### 2. Chạy development server
```bash
npm run dev
```

Ứng dụng sẽ chạy tại `http://localhost:3000`

### 3. Build production
```bash
npm run build
```

## 📁 Cấu trúc thư mục

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── Sidebar.jsx      # Sidebar navigation
│   │   ├── ChatMessage.jsx  # Chat message component
│   ├── pages/               # Page components
│   │   ├── ChatPage.jsx     # Main chat interface
│   │   ├── ManageDocsPage.jsx # Document management
│   ├── contexts/            # React contexts
│   │   ├── ChatContext.jsx  # Chat state management
│   ├── services/            # API services
│   │   ├── api.js           # API calls
│   ├── App.jsx              # Main app component
│   ├── main.jsx             # App entry point
│   └── index.css            # Global styles
├── public/                  # Static assets
├── package.json             # Dependencies
├── tailwind.config.js       # TailwindCSS config
├── vite.config.js           # Vite config
└── README.md                # This file
```

## 🎨 Tính năng UI

### Chat Interface
- Giao diện chat giống ChatGPT
- Hiển thị tin nhắn với avatars
- Loading indicators
- Error handling
- Auto-scroll to bottom

### Document Management
- Upload file (PDF/TXT)
- Danh sách tài liệu
- Xóa tài liệu
- Thống kê hệ thống
- Reindex functionality

### Sidebar Navigation
- New Chat
- Search Chats
- Manage Documents
- Recent Documents
- Settings & Help

## 🔧 Công nghệ sử dụng

- **React 18** - UI framework
- **React Router** - Client-side routing
- **TailwindCSS** - Utility-first CSS
- **Lucide React** - Icon library
- **Axios** - HTTP client
- **Vite** - Build tool

## 🌐 API Integration

Frontend tích hợp với backend thông qua:
- Chat API (`/api/chat/*`)
- Documents API (`/api/documents/*`)
- Health check (`/api/health`)

## 🎯 Tính năng chính

1. **Chat với RAG System**
   - Gửi câu hỏi
   - Nhận câu trả lời từ AI
   - Hiển thị sources tham khảo
   - Chat history

2. **Quản lý tài liệu**
   - Upload PDF/TXT
   - Xem danh sách
   - Xóa tài liệu
   - Thống kê

3. **Responsive Design**
   - Mobile-friendly
   - Collapsible sidebar
   - Modern UI/UX

## 🚀 Development

### Hot Reload
Vite cung cấp hot reload cho development.

### Proxy Configuration
API calls được proxy đến backend qua Vite config:
```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
  },
}
```

### Environment Variables
Có thể tạo file `.env.local` để override config:
```bash
VITE_API_BASE_URL=http://localhost:8000
```

## 🧪 Testing

```bash
# Run linter
npm run lint

# Preview production build
npm run preview
```

## 📱 Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 🔍 Troubleshooting

### Common Issues
1. **CORS errors**: Đảm bảo backend đang chạy và CORS được cấu hình
2. **API connection**: Kiểm tra backend URL trong Vite config
3. **Build errors**: Xóa `node_modules` và `npm install` lại

### Debug Mode
Sử dụng React DevTools và browser DevTools để debug.

## 📚 Tài liệu tham khảo

- [React Documentation](https://react.dev/)
- [TailwindCSS Documentation](https://tailwindcss.com/)
- [Vite Documentation](https://vitejs.dev/)
- [Lucide Icons](https://lucide.dev/)
