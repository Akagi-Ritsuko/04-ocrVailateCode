# 验证码文字点选识别工具

基于 AntiCAP 和 Playwright 的验证码文字点选自动化识别工具。

## 功能特性

- 🔍 **文字识别**：使用 OCR 技术识别验证码图片中的文字
- 🎯 **坐标定位**：精确定位文字位置，返回点击坐标
- 🔊 **拼音匹配**：支持拼音模糊匹配，提高识别准确率
- 🌐 **浏览器自动化**：通过 Playwright 连接已有浏览器，自动完成验证码点击

## 项目结构

```
04-ocrVailateCode/
├── captcha_click_solver.py  # 验证码文字点选识别模块
├── captcha_automation.py    # Playwright 自动化模块
├── config.py                # 配置文件
├── requirements.txt         # 项目依赖
└── AntiCAP/                 # AntiCAP 库
```

## 安装

### 1. 安装 Python 3.10

确保已安装 Python 3.10

### 2. 安装依赖

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 使用方法

### 浏览器自动化

#### 1. 启动浏览器（CDP 模式）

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

#### 2. 运行自动化脚本

```python
import asyncio
from captcha_automation import CaptchaAutomation
from config import Config

async def main():
    # 配置
    config = Config(
        CDP_ENDPOINT="http://localhost:9222",
        API_URL="",  # 接口地址（可选）
        SCREENSHOT_PATH="captcha.jpg"
    )
    
    automation = CaptchaAutomation(config)
    try:
        await automation.run()
    finally:
        await automation.close()

asyncio.run(main())
```

## 配置说明

| 配置项           | 说明       | 默认值 |
| ------------- | -------- | --- |
| CDP\_ENDPOINT | CDP 端点地址 | ""  |
| API\_URL      | 提示文字接口地址 | ""  |

## 依赖

- AntiCAP - 验证码识别核心库
- pypinyin - 拼音转换
- playwright - 浏览器自动化
- requests - HTTP 请求

## License

Copyright (c) 2026 by gt, All Rights Reserved.
