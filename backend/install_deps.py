#!/usr/bin/env python3
"""
Simple script to install dependencies with better error handling
"""

import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and return success status"""
    try:
        print(f"🔄 {description}...")
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error during {description}: {e}")
        return False

def main():
    print("🚀 Installing Backend Dependencies...")
    
    # Upgrade pip first
    if not run_command("python -m pip install --upgrade pip", "Upgrading pip"):
        print("⚠️ Failed to upgrade pip, continuing...")
    
    # Install core packages first
    core_packages = [
        "numpy",
        "fastapi",
        "uvicorn[standard]",
        "python-dotenv",
        "python-multipart"
    ]
    
    for package in core_packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"⚠️ Failed to install {package}, continuing...")
    
    # Install FAISS separately (often problematic)
    print("🔄 Installing FAISS (this might take a while)...")
    if not run_command("pip install faiss-cpu", "Installing FAISS"):
        print("⚠️ Failed to install faiss-cpu, trying alternative...")
        if not run_command("pip install faiss-cpu --no-cache-dir", "Installing FAISS (no cache)"):
            print("❌ FAISS installation failed. This is critical for the RAG system.")
            print("💡 Try: pip install faiss-cpu --no-cache-dir --force-reinstall")
            return False
    
    # Install remaining packages
    remaining_packages = [
        "langchain",
        "langchain-openai", 
        "langchain-community",
        "langchain-core",
        "langchain-text-splitters",
        "openai",
        "pypdf2",
        "pydantic",
        "aiofiles",
        "sentence-transformers"
    ]
    
    for package in remaining_packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"⚠️ Failed to install {package}, continuing...")
    
    print("\n🎉 Dependency installation completed!")
    print("\n📋 Next steps:")
    print("1. Copy env.example to .env")
    print("2. Edit .env with your Azure OpenAI credentials")
    print("3. Run: python test_backend.py")
    print("4. If tests pass, run: python run_backend.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
