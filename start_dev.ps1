$ErrorActionPreference = "Stop"

Write-Host "Starting Ecomart Development Environment..." -ForegroundColor Green

# 1. Start Backend Server
Write-Host "Launching Backend Server..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& {cd backend; python app.py}"

# 2. Wait a moment for backend to initialize (optional but helpful)
Start-Sleep -Seconds 2

# 3. Start Frontend Server
Write-Host "Launching Frontend Server..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& {cd frontend; npm run dev}"

# 4. Open Browser
Write-Host "Opening Application in Browser..." -ForegroundColor Cyan
# Give frontend a moment to spin up
Start-Sleep -Seconds 3 
Start-Process "http://localhost:5173/login"

Write-Host "Done! Application is running." -ForegroundColor Green
