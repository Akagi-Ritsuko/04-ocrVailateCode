@echo off
chcp 65001 >nul
echo ========================================
echo   Chrome 远程调试模式启动脚本
echo ========================================
echo.

echo [1/2] 正在关闭所有 Chrome 进程...
taskkill /F /IM chrome.exe 2>nul
timeout /t 2 /nobreak >nul

echo [2/2] 正在启动 Chrome 远程调试模式...
echo.
echo 调试端口: 9222
echo 调试地址: http://localhost:9222/json
echo.

start "" "C:\Users\admin\AppData\Local\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222

echo ========================================
echo   Chrome 已启动！
echo ========================================
echo.
echo 使用方法:
echo   1. 在 Chrome 中打开目标网页
echo   2. 运行 captcha_automation.py 脚本
echo.
pause
