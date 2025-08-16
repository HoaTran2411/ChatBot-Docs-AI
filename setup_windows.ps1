# AI Chatbot RAG Project Setup for Windows (PowerShell)
Write-Host "🚀 AI Chatbot RAG Project Setup for Windows" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python detected: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ and try again" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if Node.js is installed
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✅ Node.js detected: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Node.js and try again" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Create necessary directories
Write-Host "`n📁 Creating necessary directories..." -ForegroundColor Cyan
$directories = @(
    "backend\app\data\docs",
    "backend\app\data\faiss_index",
    "backend\app\data\uploads"
)

foreach ($dir in $directories) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "✅ Created: $dir" -ForegroundColor Green
    }
}

# Setup Backend
Write-Host "`n🐍 Setting up Backend..." -ForegroundColor Cyan
Set-Location backend

# Create virtual environment
if (!(Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment and upgrade pip
Write-Host "Activating virtual environment and upgrading pip..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip setuptools wheel

# Install requirements
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    Write-Host "✅ All dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Requirements.txt installation failed, trying individual packages..." -ForegroundColor Yellow
    
    # Install packages individually
    $packages = @(
        "fastapi", "uvicorn", "python-dotenv",
        "langchain", "langchain-openai", "langchain-community",
        "faiss-cpu", "openai", "pypdf2",
        "pydantic", "aiofiles", "numpy", "sentence-transformers"
    )
    
    $failedPackages = @()
    foreach ($package in $packages) {
        try {
            Write-Host "Installing $package..." -ForegroundColor Yellow
            pip install $package
            Write-Host "✅ $package installed" -ForegroundColor Green
        } catch {
            Write-Host "❌ Failed to install $package" -ForegroundColor Red
            $failedPackages += $package
        }
    }
    
    if ($failedPackages.Count -gt 0) {
        Write-Host "⚠️  Failed packages: $($failedPackages -join ', ')" -ForegroundColor Yellow
        Write-Host "You may need to install these manually" -ForegroundColor Yellow
    }
}

# Create .env file if it doesn't exist
if (!(Test-Path ".env")) {
    if (Test-Path "env.example") {
        Write-Host "Creating .env file..." -ForegroundColor Yellow
        Copy-Item "env.example" ".env"
        Write-Host "⚠️  Please edit backend\.env with your Azure OpenAI credentials" -ForegroundColor Yellow
    }
}

Set-Location ..
Write-Host "✅ Backend setup complete" -ForegroundColor Green

# Setup Frontend
Write-Host "`n⚛️  Setting up Frontend..." -ForegroundColor Cyan
Set-Location frontend

# Install dependencies
Write-Host "Installing Node.js dependencies..." -ForegroundColor Yellow
npm install

Set-Location ..
Write-Host "✅ Frontend setup complete" -ForegroundColor Green

# Test Backend
Write-Host "`n🧪 Testing Backend..." -ForegroundColor Cyan
Set-Location backend
& "venv\Scripts\Activate.ps1"
python test_simple.py
Set-Location ..

Write-Host "`n🎉 Setup completed successfully!" -ForegroundColor Green
Write-Host "`n📋 Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit backend\.env with your Azure OpenAI credentials" -ForegroundColor White
Write-Host "2. Start backend: cd backend && venv\Scripts\Activate.ps1 && python -m uvicorn app.main:app --reload" -ForegroundColor White
Write-Host "3. Start frontend: cd frontend && npm run dev" -ForegroundColor White
Write-Host "4. Open http://localhost:3000 in your browser" -ForegroundColor White
Write-Host "`n📚 For more information, see README.md files in each directory" -ForegroundColor Cyan

Read-Host "`nPress Enter to exit"
