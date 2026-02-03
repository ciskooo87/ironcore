# Script para iniciar o dashboard

Write-Host "🚀 Iniciando IronCore Dashboard..." -ForegroundColor Cyan

# Verificar se a API está rodando
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 2
    Write-Host "✓ API está rodando" -ForegroundColor Green
} catch {
    Write-Host "⚠️  API não está rodando!" -ForegroundColor Yellow
    Write-Host "Inicie a API primeiro:" -ForegroundColor White
    Write-Host "  python -m uvicorn api.main:app --reload" -ForegroundColor Cyan
    exit 1
}

Write-Host "
📊 Abrindo dashboard..." -ForegroundColor Green
streamlit run dashboard/app.py
