#!/usr/bin/env python3
"""
Setup script để khởi tạo AI Chatbot RAG project
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Chạy command và hiển thị kết quả"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def check_python_version():
    """Kiểm tra Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_node_version():
    """Kiểm tra Node.js version"""
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True, check=True)
        version = result.stdout.strip()
        print(f"✅ Node.js {version} detected")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Node.js is not installed or not in PATH")
        return False

def setup_backend():
    """Setup backend Python environment"""
    print("\n🐍 Setting up Backend...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    # Create virtual environment
    if not run_command(
        f"cd {backend_dir} && python -m venv venv",
        "Creating Python virtual environment"
    ):
        return False
    
    # Upgrade pip, setuptools, and wheel first to fix compatibility issues
    print("🔧 Upgrading pip, setuptools, and wheel...")
    if os.name == 'nt':
        pip_path = backend_dir / "venv" / "Scripts" / "pip.exe"
        upgrade_cmd = f"cd {backend_dir} && {pip_path} install --upgrade pip setuptools wheel"
    else:
        pip_path = backend_dir / "venv" / "bin" / "pip"
        upgrade_cmd = f"cd {backend_dir} && {pip_path} install --upgrade pip setuptools wheel"
    
    run_command(upgrade_cmd, "Upgrading pip and setuptools")
    
    # Install requirements with better error handling
    print("📦 Installing Python dependencies...")
    if os.name == 'nt':
        install_cmd = f"cd {backend_dir} && {pip_path} install -r requirements.txt"
    else:
        install_cmd = f"cd {backend_dir} && {pip_path} install -r requirements.txt"
    
    if not run_command(install_cmd, "Installing Python dependencies"):
        print("⚠️  Trying alternative installation method...")
        # Try installing packages individually
        packages = [
            "fastapi", "uvicorn", "python-dotenv",
            "langchain", "langchain-openai", "langchain-community",
            "faiss-cpu", "openai", "pypdf2",
            "pydantic", "aiofiles", "numpy", "sentence-transformers"
        ]
        
        for package in packages:
            if not run_command(f"cd {backend_dir} && {pip_path} install {package}", f"Installing {package}"):
                print(f"⚠️  Failed to install {package}, continuing...")
    
    # Create .env from example
    env_example = backend_dir / "env.example"
    env_file = backend_dir / ".env"
    
    if env_example.exists() and not env_file.exists():
        if os.name == 'nt':
            run_command(f"cd {backend_dir} && copy env.example .env", "Creating .env file")
        else:
            run_command(f"cd {backend_dir} && cp env.example .env", "Creating .env file")
        print("⚠️  Please edit backend/.env with your Azure OpenAI credentials")
    
    return True

def setup_frontend():
    """Setup frontend Node.js environment"""
    print("\n⚛️  Setting up Frontend...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return False
    
    # Install dependencies
    if not run_command(
        f"cd {frontend_dir} && npm install",
        "Installing Node.js dependencies"
    ):
        return False
    
    return True

def create_directories():
    """Tạo các thư mục cần thiết"""
    print("\n📁 Creating necessary directories...")
    
    directories = [
        "backend/app/data/docs",
        "backend/app/data/faiss_index",
        "backend/app/data/uploads"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}")

def run_backend_test():
    """Chạy backend test"""
    print("\n🧪 Testing Backend...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    # Run test using the virtual environment python directly
    if os.name == 'nt':
        python_path = backend_dir / "venv" / "Scripts" / "python.exe"
        command = f"cd {backend_dir} && {python_path} test_simple.py"
    else:
        python_path = backend_dir / "venv" / "bin" / "python"
        command = f"cd {backend_dir} && {python_path} test_simple.py"
    
    return run_command(command, "Running backend tests")

def main():
    """Main setup function"""
    print("🚀 AI Chatbot RAG Project Setup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_node_version():
        print("⚠️  Please install Node.js to continue with frontend setup")
    
    # Create directories
    create_directories()
    
    # Setup backend
    if not setup_backend():
        print("❌ Backend setup failed")
        sys.exit(1)
    
    # Setup frontend
    if not setup_frontend():
        print("❌ Frontend setup failed")
        sys.exit(1)
    
    # Test backend
    if not run_backend_test():
        print("❌ Backend test failed")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit backend/.env with your Azure OpenAI credentials")
    print("2. 🚀 Run project with ONE command:")
    print("   - Windows: run_project.bat")
    print("   - macOS/Linux: ./run_project.sh")
    print("   - Or: python run_project.py")
    print("3. Open http://localhost:3000 in your browser")
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()
