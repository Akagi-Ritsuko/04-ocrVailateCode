# 启动 Chrome 远程调试模式

Write-Host "正在关闭 Chrome 进程..."
Get-Process -Name "chrome" -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

Write-Host "正在启动 Chrome..."
$chromePath = "C:\Users\admin\AppData\Local\Google\Chrome\Application\chrome.exe"

# 使用新窗口启动，指定远程调试端口
Start-Process -FilePath $chromePath -ArgumentList @(
    "--remote-debugging-port=9222",
    "--user-data-dir=./chrome_temp",
    "--no-first-run"
)

Write-Host "等待 Chrome 启动..."
Start-Sleep -Seconds 5

# 检查端口是否监听
$port = Get-NetTCPConnection -LocalPort 9222 -ErrorAction SilentlyContinue

if ($port) {
    Write-Host "✓ Chrome 已成功启动，端口 9222 正在监听"
    Write-Host "✓ 调试地址: http://localhost:9222/json"
} else {
    Write-Host "✗ 端口 9222 未启动，请检查"
}

Read-Host "按回车键退出"
