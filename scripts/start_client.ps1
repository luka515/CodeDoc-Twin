
$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$clientDir = Join-Path $projectRoot "client"

Write-Host "=== CodeDoc Twin 客户端启动 ===" -ForegroundColor Green

Write-Host "`n[1/2] 检查 Python 环境..." -ForegroundColor Cyan
try {
    python --version
} catch {
    Write-Host "错误: 未找到 Python，请先安装 Python 3.8+" -ForegroundColor Red
    exit 1
}

Write-Host "`n[2/2] 安装依赖..." -ForegroundColor Cyan
Set-Location $clientDir
pip install -r requirements.txt

Write-Host "`n==================================" -ForegroundColor Green
Write-Host "客户端启动中..." -ForegroundColor Yellow
Write-Host "监听目录: $((Get-Location).Path)" -ForegroundColor White
Write-Host "`n按 Ctrl+C 停止服务`n" -ForegroundColor Gray

Set-Location $clientDir
python main.py
