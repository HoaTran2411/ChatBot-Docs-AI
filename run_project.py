#!/usr/bin/env python3
"""
Script để chạy AI Chatbot RAG project chỉ với 1 dòng lệnh
Chạy cả backend và frontend đồng thời
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ProjectRunner:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = True
        
    def setup_backend(self):
        """Setup và chạy backend"""
        print("🐍 Setting up Backend...")
        
        backend_dir = Path("backend")
        if not backend_dir.exists():
            print("❌ Backend directory not found")
            return False
            
        # Kiểm tra virtual environment
        if os.name == 'nt':  # Windows
            venv_python = backend_dir / "venv" / "Scripts" / "python.exe"
            venv_activate = backend_dir / "venv" / "Scripts" / "activate"
        else:  # macOS/Linux
            venv_python = backend_dir / "venv" / "bin" / "python"
            venv_activate = backend_dir / "venv" / "bin" / "activate"
            
        if not venv_python.exists():
            print("❌ Virtual environment not found. Please run setup first:")
            print("   python setup.py")
            return False
            
        # Kiểm tra .env file
        env_file = backend_dir / ".env"
        if not env_file.exists():
            print("⚠️  .env file not found. Creating from template...")
            env_example = backend_dir / "env.example"
            if env_example.exists():
                if os.name == 'nt':
                    subprocess.run(f"cd {backend_dir} && copy env.example .env", shell=True)
                else:
                    subprocess.run(f"cd {backend_dir} && cp env.example .env", shell=True)
                print("⚠️  Please edit backend/.env with your Azure OpenAI credentials")
            else:
                print("❌ env.example not found")
                return False
                
        # Chạy backend
        print("🚀 Starting Backend server...")
        try:
            if os.name == 'nt':  # Windows
                self.backend_process = subprocess.Popen(
                    [str(venv_python), "run_backend.py"],
                    cwd=backend_dir,
                    shell=True
                )
            else:  # macOS/Linux
                self.backend_process = subprocess.Popen(
                    [str(venv_python), "run_backend.py"],
                    cwd=backend_dir
                )
            print("✅ Backend started successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to start backend: {e}")
            return False
            
    def setup_frontend(self):
        """Setup và chạy frontend"""
        print("⚛️  Setting up Frontend...")
        
        frontend_dir = Path("frontend")
        if not frontend_dir.exists():
            print("❌ Frontend directory not found")
            return False
            
        # Kiểm tra node_modules
        node_modules = frontend_dir / "node_modules"
        if not node_modules.exists():
            print("📦 Installing frontend dependencies...")
            if not subprocess.run("npm install", shell=True, cwd=frontend_dir).returncode == 0:
                print("❌ Failed to install frontend dependencies")
                return False
                
        # Chạy frontend
        print("🚀 Starting Frontend server...")
        try:
            if os.name == 'nt':  # Windows
                self.frontend_process = subprocess.Popen(
                    "npm run dev",
                    cwd=frontend_dir,
                    shell=True
                )
            else:  # macOS/Linux
                self.frontend_process = subprocess.Popen(
                    "npm run dev",
                    cwd=frontend_dir,
                    shell=True
                )
            print("✅ Frontend started successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to start frontend: {e}")
            return False
            
    def wait_for_services(self):
        """Đợi các service khởi động"""
        print("\n⏳ Waiting for services to start...")
        time.sleep(5)
        
        print("\n🎉 Project is running!")
        print("📱 Frontend: http://localhost:3000")
        print("🔧 Backend:  http://localhost:8000")
        print("📚 API Docs: http://localhost:8000/docs")
        print("\n💡 Press Ctrl+C to stop all services")
        
    def cleanup(self):
        """Dọn dẹp khi dừng"""
        print("\n🛑 Stopping services...")
        
        if self.backend_process:
            self.backend_process.terminate()
            print("✅ Backend stopped")
            
        if self.frontend_process:
            self.frontend_process.terminate()
            print("✅ Frontend stopped")
            
    def signal_handler(self, signum, frame):
        """Xử lý signal để dừng gracefully"""
        print("\n🛑 Received stop signal...")
        self.running = False
        self.cleanup()
        sys.exit(0)
        
    def run(self):
        """Chạy project chính"""
        print("🚀 AI Chatbot RAG Project - One Command Runner")
        print("=" * 60)
        
        # Đăng ký signal handler
        signal.signal(signal.SIGINT, self.signal_handler)
        if os.name != 'nt':  # Không phải Windows
            signal.signal(signal.SIGTERM, self.signal_handler)
            
        try:
            # Khởi động backend
            if not self.setup_backend():
                print("❌ Backend setup failed")
                return False
                
            # Đợi backend khởi động
            time.sleep(3)
            
            # Khởi động frontend
            if not self.setup_frontend():
                print("❌ Frontend setup failed")
                return False
                
            # Đợi services khởi động
            self.wait_for_services()
            
            # Giữ script chạy
            while self.running:
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n🛑 Keyboard interrupt received...")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
        finally:
            self.cleanup()
            
        return True

def main():
    """Main function"""
    runner = ProjectRunner()
    success = runner.run()
    
    if success:
        print("👋 Project stopped successfully")
    else:
        print("❌ Project failed to start")
        sys.exit(1)

if __name__ == "__main__":
    main()
