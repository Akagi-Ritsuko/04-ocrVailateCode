```bash

# Chrome
taskkill /F /IM chrome.exe

# edge
taskkill /F /IM msedge.exe

# Windows需要先在终端执行上面的代码关闭浏览器进程,否则脚本执行会报错

# 然后执行下面的代码打开调试模式
"C:\Users\admin\AppData\Local\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\temp\chrome_debug"
# 找到chrome或者edge的文件路径执行这个调试代码

chrome.exe --remote-debugging-port=9222
# Edge
msedge.exe --remote-debugging-port=9222

# 然后运行脚本文件
# 是可执行文件就直接执行就可以了

# 然后打开浏览器，输入http://127.0.0.1:9222/json，可以看到有返回就是成功了

# 运行脚本 ,是执行文件就直接执行exe文件
py -3.10 ".\captcha_automation.py"
```

