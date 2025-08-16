#!/usr/bin/env python3
"""
Script kiểm tra các services
"""

import requests
import time
import subprocess
import sys

def check_backend():
    """Kiểm tra backend"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend đang chạy trên port 8000")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Không thể kết nối backend: {e}")
        return False

def check_frontend():
    """Kiểm tra frontend"""
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend đang chạy trên port 3000")
            return True
        else:
            print(f"❌ Frontend check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Không thể kết nối frontend: {e}")
        return False

def test_chat_api():
    """Test chat API"""
    try:
        response = requests.post("http://localhost:8000/api/chat", json={
            "message": "danh sách tất cả các tài liệu",
            "top_k": 5
        }, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Chat API hoạt động bình thường")
            print(f"📝 Trả lời: {data['answer'][:100]}...")
            return True
        else:
            print(f"❌ Chat API failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Chat API error: {e}")
        return False

def start_backend():
    """Khởi động backend"""
    print("🚀 Khởi động backend...")
    try:
        subprocess.Popen([
            sys.executable, "backend/run_backend.py"
        ], cwd=".")
        print("✅ Backend đã được khởi động")
        time.sleep(3)  # Đợi backend khởi động
    except Exception as e:
        print(f"❌ Không thể khởi động backend: {e}")

def start_frontend():
    """Khởi động frontend"""
    print("🚀 Khởi động frontend...")
    try:
        subprocess.Popen([
            "npm", "run", "dev"
        ], cwd="frontend")
        print("✅ Frontend đã được khởi động")
        time.sleep(5)  # Đợi frontend khởi động
    except Exception as e:
        print(f"❌ Không thể khởi động frontend: {e}")

def main():
    print("🔍 Kiểm tra các services...")
    print("=" * 50)
    
    # Kiểm tra backend
    backend_ok = check_backend()
    if not backend_ok:
        print("\n🔄 Thử khởi động backend...")
        start_backend()
        time.sleep(3)
        backend_ok = check_backend()
    
    # Kiểm tra frontend
    frontend_ok = check_frontend()
    if not frontend_ok:
        print("\n🔄 Thử khởi động frontend...")
        start_frontend()
        time.sleep(5)
        frontend_ok = check_frontend()
    
    print("\n" + "=" * 50)
    
    if backend_ok and frontend_ok:
        print("🎉 Tất cả services đang hoạt động!")
        print("\n🧪 Testing Chat API...")
        test_chat_api()
        
        print("\n📋 Hướng dẫn:")
        print("1. Frontend: http://localhost:3000")
        print("2. Backend API: http://localhost:8000")
        print("3. API Docs: http://localhost:8000/docs")
    else:
        print("❌ Có vấn đề với services:")
        if not backend_ok:
            print("- Backend không hoạt động")
        if not frontend_ok:
            print("- Frontend không hoạt động")

if __name__ == "__main__":
    main()
