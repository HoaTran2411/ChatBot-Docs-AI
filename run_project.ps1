# AI Chatbot RAG Project - One Command Runner
# PowerShell Script

Write-Host "🚀 AI Chatbot RAG Project - One Command Runner" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""

# Kiểm tra Python
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python detected: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ and try again" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Kiểm tra Node.js
try {
    $nodeVersion = node --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Node.js detected: $nodeVersion" -ForegroundColor Green
    } else {
        throw "Node.js not found"
    }
} catch {
    Write-Host "❌ Node.js is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Node.js 16+ and try again" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✅ Prerequisites checked successfully" -ForegroundColor Green
Write-Host ""

# Chạy project bằng Python script
Write-Host "🐍 Starting project with Python script..." -ForegroundColor Cyan
try {
    python run_project.py
    if ($LASTEXITCODE -ne 0) {
        throw "Python script failed"
    }
} catch {
    Write-Host ""
    Write-Host "❌ Project failed to start" -ForegroundColor Red
    Write-Host "Please check the error messages above" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "👋 Project stopped successfully" -ForegroundColor Green
Write-Host ""
Read-Host "Press Enter to exit"
