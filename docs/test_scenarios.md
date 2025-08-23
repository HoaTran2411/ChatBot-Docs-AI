# Test Scenarios - AI Chatbot RAG

## 🧪 Hướng dẫn test hệ thống

### 1. Test Upload và Quản lý Tài liệu

#### 1.1 Upload tài liệu
- [ ] Upload file TXT (test_upload_simple.txt)
- [ ] Upload file PDF (nếu có)
- [ ] Kiểm tra validation file type
- [ ] Kiểm tra progress indicator
- [ ] Kiểm tra thông báo thành công

#### 1.2 Xem danh sách tài liệu
- [ ] Kiểm tra hiển thị tên file gốc
- [ ] Kiểm tra thông tin file size, type
- [ ] Kiểm tra số chunks trong RAG system
- [ ] Kiểm tra Statistics Dashboard

#### 1.3 Xem tài liệu
- [ ] Click vào biểu tượng mắt để xem PDF
- [ ] Click vào biểu tượng mắt để xem TXT
- [ ] Kiểm tra tên file hiển thị đúng
- [ ] Kiểm tra nội dung hiển thị đúng

### 2. Test Chatbot RAG

#### 2.1 Câu hỏi cơ bản
- [ ] "Dự án này làm gì?"
- [ ] "Công nghệ nào được sử dụng?"
- [ ] "Các tính năng chính là gì?"

#### 2.2 Tìm kiếm thông tin
- [ ] "Tìm kiếm về FastAPI"
- [ ] "Thông tin về FAISS"
- [ ] "Mục tiêu dự án là gì?"

#### 2.3 Danh sách tài liệu
- [ ] "Danh sách tài liệu"
- [ ] "Có bao nhiêu file?"
- [ ] "File nào là PDF?"

### 3. Test Recent Documents (Sidebar)

#### 3.1 Click vào tài liệu
- [ ] Click vào tài liệu trong Recent Documents
- [ ] Kiểm tra PDF viewer mở đúng
- [ ] Kiểm tra tên file hiển thị đúng
- [ ] Kiểm tra nội dung load đúng

### 4. Test Function Calling

#### 4.1 Tóm tắt tài liệu
- [ ] Gọi API `/chat/summarize`
- [ ] Kiểm tra response có summary
- [ ] Kiểm tra độ dài summary phù hợp

#### 4.2 Tìm kiếm nâng cao
- [ ] Gọi API `/chat/search`
- [ ] Kiểm tra kết quả được group theo document
- [ ] Kiểm tra score relevance

#### 4.3 Thông tin dự án
- [ ] Gọi API `/chat/project-info`
- [ ] Kiểm tra project summary
- [ ] Kiểm tra total documents

### 5. Test Error Handling

#### 5.1 File không tồn tại
- [ ] Truy cập file không có
- [ ] Kiểm tra error message

#### 5.2 File type không hỗ trợ
- [ ] Upload file không phải PDF/TXT
- [ ] Kiểm tra validation error

#### 5.3 Network errors
- [ ] Kiểm tra offline behavior
- [ ] Kiểm tra retry mechanism

## 📊 Expected Results

### Chatbot Responses
- ✅ Trả lời dựa trên tài liệu thực tế
- ✅ Hiển thị sources tham khảo
- ✅ Không sử dụng kiến thức chung
- ✅ Tên file hiển thị đúng (không phải hash)

### Document Management
- ✅ Upload thành công với progress
- ✅ Hiển thị metadata chính xác
- ✅ PDF/TXT viewer hoạt động đúng
- ✅ Statistics dashboard cập nhật real-time

### User Experience
- ✅ Giao diện responsive
- ✅ Loading states rõ ràng
- ✅ Error messages thân thiện
- ✅ Navigation intuitive

## 🚀 Performance Tests

### Load Testing
- [ ] Upload file lớn (>10MB)
- [ ] Nhiều file cùng lúc
- [ ] Chat với nhiều câu hỏi liên tiếp

### Memory Usage
- [ ] Kiểm tra memory leak
- [ ] Cleanup resources
- [ ] FAISS index size

## 🔧 Debug Commands

### Console Logs
```javascript
// Frontend
console.log('PDFViewer: Found original filename:', filename)

// Backend
print(f"DEBUG: Original content from file {filename}")
```

### API Testing
```bash
# Test summarize
curl -X POST "http://localhost:8000/api/chat/summarize" \
  -H "Content-Type: application/json" \
  -d '{"filename": "test_file.txt"}'

# Test search
curl -X POST "http://localhost:8000/api/chat/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "FastAPI", "top_k": 5}'
```

## 📝 Test Checklist

- [ ] Tất cả test scenarios đã chạy
- [ ] Không có lỗi console
- [ ] UI responsive trên các kích thước màn hình
- [ ] Error handling hoạt động đúng
- [ ] Performance đáp ứng yêu cầu
- [ ] Documentation đầy đủ
