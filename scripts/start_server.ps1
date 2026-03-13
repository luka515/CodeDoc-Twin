
$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$serverDir = Join-Path $projectRoot "server"

Write-Host "=== CodeDoc Twin 服务端启动 ===" -ForegroundColor Green

Write-Host "`n[1/3] 检查 Python 环境..." -ForegroundColor Cyan
try {
    python --version
} catch {
    Write-Host "错误: 未找到 Python，请先安装 Python 3.8+" -ForegroundColor Red
    exit 1
}

Write-Host "`n[2/3] 安装依赖..." -ForegroundColor Cyan
Set-Location $serverDir
pip install -r requirements.txt

Write-Host "`n[3/3] 启动服务..." -ForegroundColor Cyan

Write-Host "`n==================================" -ForegroundColor Green
Write-Host "服务启动中..." -ForegroundColor Yellow
Write-Host "- Flask API: http://127.0.0.1:8765" -ForegroundColor White
Write-Host "- MkDocs 文档站: http://127.0.0.1:8766" -ForegroundColor White
Write-Host "`n按 Ctrl+C 停止服务`n" -ForegroundColor Gray

$apiJob = Start-Job -ScriptBlock {
    param($serverDir)
    Set-Location $serverDir
    $env:PYTHONPATH = $serverDir
    python -m api
} -ArgumentList $serverDir

$mkdocsJob = Start-Job -ScriptBlock {
    param($docsDir)
    Set-Location $docsDir
    mkdocs serve --dev-addr 127.0.0.1:8766
} -ArgumentList (Join-Path $serverDir "docs")

try {
    Wait-Job $apiJob, $mkdocsJob
} finally {
    Stop-Job $apiJob, $mkdocsJob
    Remove-Job $apiJob, $mkdocsJob
}
