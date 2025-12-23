# Script to run Event Enrollment System without Docker
# Requires: Python 3.11+, Node.js 20+

Write-Host "🚀 Starting Event Enrollment System (No Docker Mode)" -ForegroundColor Green
Write-Host ""

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Check if Node.js is available
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found. Please install Node.js 20+" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Note: RabbitMQ is optional. The app will work without it (notifications won't be sent)." -ForegroundColor Yellow
Write-Host ""

# Setup Backend API
Write-Host "Setting up Backend API..." -ForegroundColor Cyan
Push-Location services\api

if (-not (Test-Path "venv")) {
    Write-Host "  Creating Python virtual environment..."
    python -m venv venv
}

Write-Host "  Activating virtual environment..."
& .\venv\Scripts\Activate.ps1

Write-Host "  Installing Python dependencies..."
pip install -r requirements.txt -q

Write-Host "  Initializing SQLite database..."
python init_db.py

Pop-Location

# Setup Frontend
Write-Host ""
Write-Host "Setting up Frontend..." -ForegroundColor Cyan
Push-Location frontend

if (-not (Test-Path "node_modules")) {
    Write-Host "  Installing Node.js dependencies..."
    npm install
}

Pop-Location

# Start services
Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To start the services, run these commands in separate terminals:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Backend API:" -ForegroundColor Cyan
Write-Host "   cd services\api" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   uvicorn main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Frontend:" -ForegroundColor Cyan
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Worker (optional - only if RabbitMQ installed):" -ForegroundColor Cyan
Write-Host "   cd services\notification-worker" -ForegroundColor Gray
Write-Host "   python -m venv venv" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   pip install -r requirements.txt" -ForegroundColor Gray
Write-Host "   python main.py" -ForegroundColor Gray
Write-Host ""
Write-Host "Access the app at: http://localhost:5173" -ForegroundColor Green
Write-Host "API docs at: http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "Default credentials:" -ForegroundColor Yellow
Write-Host "  Admin: admin@example.com / admin123"
Write-Host "  User:  user@example.com / user123"
