@echo off
chcp 65001 >nul
echo 🚀 AI Chatbot RAG Project - One Command Runner
echo ================================================
echo.

REM Kiểm tra Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    echo.
    echo Press any key to exit...
    pause >nul
    exit /b 1
)

REM Kiểm tra Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed or not in PATH
    echo Please install Node.js 16+ and try again
    echo.
    echo Press any key to exit...
    pause >nul
    exit /b 1
)

echo ✅ Prerequisites checked successfully
echo.

REM Chạy project bằng Python script
echo 🐍 Starting project with Python script...
python run_project.py

if errorlevel 1 (
    echo.
    echo ❌ Project failed to start
    echo Please check the error messages above
    echo.
    echo Press any key to exit...
    pause >nul
    exit /b 1
)

echo.
echo 👋 Project stopped successfully
echo.
echo Press any key to exit...
pause >nul
