# 🚀 Quick Start - AI Chatbot RAG Project

## ⚡ Chạy project chỉ với 1 dòng lệnh!

### Windows
```bash
# Command Prompt:
run_project.bat

# PowerShell:
.\run_project.ps1

# Hoặc nếu bị chặn execution policy:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\run_project.ps1
```

### macOS/Linux
```bash
./run_project.sh
```

### Hoặc dùng Python
```bash
python run_project.py
```

---

## 🎯 Kết quả sau khi chạy:

- ✅ **Backend**: http://localhost:8000
- ✅ **Frontend**: http://localhost:3000  
- ✅ **API Docs**: http://localhost:8000/docs
- ✅ **Tự động dừng**: Nhấn `Ctrl+C`

---

## 📋 Yêu cầu trước khi chạy:

1. **Python 3.8+** đã cài đặt (Khuyến nghị Python 3.12)
2. **Node.js 16+** đã cài đặt (Khuyến nghị Node.js 18+)
3. **Đã chạy setup**: `python setup.py`
4. **Cấu hình Azure OpenAI** trong `backend/.env`
5. **Virtual environment** đã được tạo và kích hoạt

---

## 🔧 Nếu gặp lỗi:

1. **Kiểm tra setup**: `python setup.py`
2. **Kiểm tra .env**: `backend/.env` có đúng thông tin Azure OpenAI
3. **Kiểm tra ports**: 8000 và 3000 không bị chiếm
4. **Xem logs**: Kiểm tra terminal để đọc thông báo lỗi
5. **Kiểm tra virtual environment**: Đảm bảo đã kích hoạt `venv`
6. **Kiểm tra dependencies**: Chạy `pip install -r requirements.txt`

### 🚨 Lỗi ECONNREFUSED (Frontend không kết nối được Backend):
```bash
# Kiểm tra backend có đang chạy không
netstat -ano | findstr :8000  # Windows
netstat -tulpn | grep :8000   # macOS/Linux

# Khởi động backend thủ công
cd backend
venv\Scripts\activate  # Windows
python run_backend.py
```

---

## 📚 Chi tiết đầy đủ:

Xem file `README.md` để biết thêm thông tin chi tiết về cài đặt và sử dụng.
