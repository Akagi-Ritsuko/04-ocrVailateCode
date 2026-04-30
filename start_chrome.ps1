# Chrome 远程调试模式启动脚本 (PowerShell)
# 使用方法: 右键 -> 使用 PowerShell 运行

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Chrome 远程调试模式启动脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/2] 正在关闭所有 Chrome 进程..." -ForegroundColor Yellow
Get-Process -Name "chrome" -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

Write-Host "[2/2] 正在启动 Chrome 远程调试模式..." -ForegroundColor Yellow
Write-Host ""
Write-Host "调试端口: 9222" -ForegroundColor Green
Write-Host "调试地址: http://localhost:9222/json" -ForegroundColor Green
Write-Host ""

$chromePath = "C:\Users\admin\AppData\Local\Google\Chrome\Application\chrome.exe"
Start-Process $chromePath -ArgumentList "--remote-debugging-port=9222"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Chrome 已启动！" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "使用方法:" -ForegroundColor White
Write-Host "  1. 在 Chrome 中打开目标网页" -ForegroundColor White
Write-Host "  2. 运行 captcha_automation.py 脚本" -ForegroundColor White
Write-Host ""
Read-Host "按回车键退出"
