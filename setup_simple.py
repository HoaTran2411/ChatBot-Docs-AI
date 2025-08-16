#!/usr/bin/env python3
"""
Simple setup script for AI Chatbot RAG project
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description, shell=False):
    """Run command and display result"""
    print(f"\n🔄 {description}...")
    try:
        if shell:
            result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        else:
            result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def setup_backend_simple():
    """Setup backend using direct Python execution"""
    print("\n🐍 Setting up Backend (Simple Method)...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    # Create virtual environment
    print("Creating virtual environment...")
    subprocess.run([sys.executable, "-m", "venv", str(backend_dir / "venv")], check=True)
    
    # Determine paths
    if os.name == "nt":  # Windows
        pip_path = backend_dir / "venv" / "Scripts" / "pip.exe"
        python_path = backend_dir / "venv" / "Scripts" / "python.exe"
    else:  # Unix/Linux/Mac
        pip_path = backend_dir / "venv" / "bin" / "pip"
        python_path = backend_dir / "venv" / "bin" / "python"
    
    # Upgrade pip, setuptools, and wheel first
    print("🔧 Upgrading pip, setuptools, and wheel...")
    try:
        subprocess.run([str(pip_path), "install", "--upgrade", "pip", "setuptools", "wheel"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Warning: Could not upgrade pip/setuptools: {e}")
        print("Continuing with installation...")
    
    # Install requirements
    print("📦 Installing Python dependencies...")
    try:
        # Try requirements.txt first
        subprocess.run([str(pip_path), "install", "-r", str(backend_dir / "requirements.txt")], check=True)
        print("✅ All dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Requirements.txt installation failed: {e}")
        print("Trying individual package installation...")
        
        # Install packages individually
        packages = [
            "fastapi", "uvicorn", "python-dotenv",
            "langchain", "langchain-openai", "langchain-community",
            "faiss-cpu", "openai", "pypdf2",
            "pydantic", "aiofiles", "numpy", "sentence-transformers"
        ]
        
        failed_packages = []
        for package in packages:
            try:
                print(f"Installing {package}...")
                subprocess.run([str(pip_path), "install", package], check=True)
                print(f"✅ {package} installed")
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to install {package}: {e}")
                failed_packages.append(package)
        
        if failed_packages:
            print(f"⚠️  Failed packages: {failed_packages}")
            print("You may need to install these manually")
    
    # Create .env file
    env_example = backend_dir / "env.example"
    env_file = backend_dir / ".env"
    
    if env_example.exists() and not env_file.exists():
        print("Creating .env file...")
        import shutil
        shutil.copy(str(env_example), str(env_file))
        print("⚠️  Please edit backend/.env with your Azure OpenAI credentials")
    
    return True

def setup_frontend_simple():
    """Setup frontend"""
    print("\n⚛️  Setting up Frontend...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return False
    
    # Install dependencies
    if not run_command(
        f"cd {frontend_dir} && npm install",
        "Installing Node.js dependencies",
        shell=True
    ):
        return False
    
    return True

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating necessary directories...")
    
    directories = [
        "backend/app/data/docs",
        "backend/app/data/faiss_index",
        "backend/app/data/uploads"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}")

def test_backend_simple():
    """Test backend"""
    print("\n🧪 Testing Backend...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    # Run test using the virtual environment python
    if os.name == "nt":
        python_path = backend_dir / "venv" / "Scripts" / "python.exe"
    else:
        python_path = backend_dir / "venv" / "bin" / "python"
    
    try:
        subprocess.run([str(python_path), str(backend_dir / "test_simple.py")], check=True)
        print("✅ Backend test completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 AI Chatbot RAG Project Setup (Simple Method)")
    print("=" * 50)
    
    # Check Python version
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    
    # Create directories
    create_directories()
    
    # Setup backend
    if not setup_backend_simple():
        print("❌ Backend setup failed")
        sys.exit(1)
    
    # Setup frontend
    if not setup_frontend_simple():
        print("❌ Frontend setup failed")
        sys.exit(1)
    
    # Test backend
    if not test_backend_simple():
        print("❌ Backend test failed")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit backend/.env with your Azure OpenAI credentials")
    print("2. Start backend: cd backend && venv\\Scripts\\python.exe -m uvicorn app.main:app --reload")
    print("3. Start frontend: cd frontend && npm run dev")
    print("4. Open http://localhost:3000 in your browser")
    print("\n📚 For more information, see README.md files in each directory")

if __name__ == "__main__":
    main()
