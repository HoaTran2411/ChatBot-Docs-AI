@echo off
echo 🚀 AI Chatbot RAG Project Setup for Windows
echo ================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed or not in PATH
    echo Please install Node.js and try again
    pause
    exit /b 1
)

echo ✅ Python and Node.js detected

REM Create necessary directories
echo.
echo 📁 Creating necessary directories...
if not exist "backend\app\data\docs" mkdir "backend\app\data\docs"
if not exist "backend\app\data\faiss_index" mkdir "backend\app\data\faiss_index"
if not exist "backend\app\data\uploads" mkdir "backend\app\data\uploads"
echo ✅ Directories created

REM Setup Backend
echo.
echo 🐍 Setting up Backend...
cd backend

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment and upgrade pip
echo Activating virtual environment and upgrading pip...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip setuptools wheel

REM Install requirements
echo Installing Python dependencies...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist ".env" (
    if exist "env.example" (
        echo Creating .env file...
        copy "env.example" ".env"
        echo ⚠️  Please edit backend\.env with your Azure OpenAI credentials
    )
)

cd ..
echo ✅ Backend setup complete

REM Setup Frontend
echo.
echo ⚛️  Setting up Frontend...
cd frontend

REM Install dependencies
echo Installing Node.js dependencies...
npm install

cd ..
echo ✅ Frontend setup complete

REM Test Backend
echo.
echo 🧪 Testing Backend...
cd backend
call venv\Scripts\activate.bat
python test_simple.py
cd ..

echo.
echo 🎉 Setup completed successfully!
echo.
echo 📋 Next steps:
echo 1. Edit backend\.env with your Azure OpenAI credentials
echo 2. Start backend: cd backend ^&^& venv\Scripts\activate.bat ^&^& python -m uvicorn app.main:app --reload
echo 3. Start frontend: cd frontend ^&^& npm run dev
echo 4. Open http://localhost:3000 in your browser
echo.
echo 📚 For more information, see README.md files in each directory
echo.
pause
