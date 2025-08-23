#!/bin/bash

echo "🚀 AI Chatbot RAG Project - One Command Runner"
echo "================================================"
echo

# Kiểm tra Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed or not in PATH"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

# Kiểm tra Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed or not in PATH"
    echo "Please install Node.js 16+ and try again"
    exit 1
fi

echo "✅ Prerequisites checked successfully"
echo

# Chạy project bằng Python script
echo "🐍 Starting project with Python script..."
python3 run_project.py

if [ $? -ne 0 ]; then
    echo
    echo "❌ Project failed to start"
    echo "Please check the error messages above"
    exit 1
fi

echo
echo "👋 Project stopped successfully"
