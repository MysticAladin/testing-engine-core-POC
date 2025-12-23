# Quick start script for Backend API
Write-Host "🚀 Starting Backend API..." -ForegroundColor Green

Set-Location services\api
& .\venv\Scripts\Activate.ps1

Write-Host "✅ Backend starting at http://localhost:8000" -ForegroundColor Green
Write-Host "📚 API docs at http://localhost:8000/docs" -ForegroundColor Cyan

uvicorn main:app --reload --host 0.0.0.0 --port 8000
