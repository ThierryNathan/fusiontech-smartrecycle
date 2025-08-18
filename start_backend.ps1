Write-Host "🚀 Iniciando SmartRecycle Backend..." -ForegroundColor Green
Write-Host ""

Set-Location backend
Write-Host "📁 Diretório: $(Get-Location)" -ForegroundColor Cyan
Write-Host ""

Write-Host "🔧 Ativando ambiente virtual..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1
Write-Host ""

Write-Host "🐍 Iniciando servidor..." -ForegroundColor Green
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Read-Host "Pressione Enter para sair"
