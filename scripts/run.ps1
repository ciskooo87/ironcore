# IronCore - Scripts de Execução

param(
    [Parameter(Position=0)]
    [string]$Command = "help"
)

function Show-Help {
    Write-Host "IronCore - Comandos Disponíveis" -ForegroundColor Cyan
    Write-Host "================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Uso: .\scripts\run.ps1 [comando]" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Comandos:" -ForegroundColor Green
    Write-Host "  init-db     - Inicializa o banco de dados"
    Write-Host "  api         - Inicia a API"
    Write-Host "  dashboard   - Inicia o dashboard (em desenvolvimento)"
    Write-Host "  test        - Executa testes da API"
    Write-Host "  clean       - Limpa arquivos temporários"
    Write-Host "  help        - Mostra esta ajuda"
    Write-Host ""
}

function Initialize-Database {
    Write-Host "Inicializando banco de dados..." -ForegroundColor Cyan
    python scripts/init_db.py
}

function Start-API {
    Write-Host "Iniciando IronCore API..." -ForegroundColor Cyan
    python -m uvicorn api.main:app --reload
}

function Start-Dashboard {
    Write-Host "Dashboard em desenvolvimento..." -ForegroundColor Yellow
    # streamlit run dashboard/app.py
}

function Run-Tests {
    Write-Host "Executando testes..." -ForegroundColor Cyan
    Write-Host "Certifique-se de que a API está rodando!" -ForegroundColor Yellow
    Start-Sleep -Seconds 2
    python scripts/test_api.py
}

function Clean-Temp {
    Write-Host "Limpando arquivos temporários..." -ForegroundColor Cyan
    
    # Limpar __pycache__
    Get-ChildItem -Path . -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force
    
    # Limpar .pyc
    Get-ChildItem -Path . -Recurse -Filter "*.pyc" | Remove-Item -Force
    
    Write-Host "✓ Limpeza concluída!" -ForegroundColor Green
}

# Executar comando
switch ($Command.ToLower()) {
    "init-db" { Initialize-Database }
    "api" { Start-API }
    "dashboard" { Start-Dashboard }
    "test" { Run-Tests }
    "clean" { Clean-Temp }
    "help" { Show-Help }
    default { 
        Write-Host "Comando desconhecido: $Command" -ForegroundColor Red
        Show-Help 
    }
}
