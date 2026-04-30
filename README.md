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

### 方式一：验证码图片识别

 `py -3.10 "d:\workSpace\program\02-PuppeteerTools\04-ocrVailateCode\captcha_click_solver.py" `

```python
from captcha_click_solver import CaptchaClickSolver

solver = CaptchaClickSolver()
result = solver.solve("captcha.jpg", "请依次点击：保，按，尺")

for item in result:
    print(f"文字: {item['char']}, 坐标: {item['center']}")
```

### 方式二：浏览器自动化

#### 1. 启动浏览器（CDP 模式）

```bash
# Chrome
taskkill /F /IM chrome.exe
"C:\Users\admin\AppData\Local\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\temp\chrome_debug"

chrome.exe --remote-debugging-port=9222

py -3.10 "d:\workSpace\program\02-PuppeteerTools\04-ocrVailateCode\captcha_automation.py"

# Edge
msedge.exe --remote-debugging-port=9222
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

| 配置项              | 说明       | 默认值           |
| ---------------- | -------- | ------------- |
| CDP\_ENDPOINT    | CDP 端点地址 | ""            |
| API\_URL         | 提示文字接口地址 | ""            |
| SCREENSHOT\_PATH | 截图保存路径   | "captcha.jpg" |

## API 接口格式

如果配置了 `API_URL`，接口应返回 JSON 格式：

```json
{
    "prompt_text": "请依次点击：保，按，尺"
}
```

支持的字段名：`prompt_text`、`text`、`prompt`

## 模块说明

### captcha\_click\_solver.py

验证码文字点选识别核心模块。

```python
class CaptchaClickSolver:
    def solve(captcha_path: str, prompt_text: str) -> list
    def solve_from_base64(img_base64: str, prompt_text: str) -> list
    def get_click_centers(captcha_path: str, prompt_text: str) -> list

# 快捷函数
def solve_captcha_click(captcha_path: str, prompt_text: str) -> list
```

### captcha\_automation.py

Playwright 浏览器自动化模块。

```python
class CaptchaAutomation:
    async def connect_browser(cdp_endpoint: str) -> bool
    async def take_screenshot(save_path: str) -> bool
    async def get_prompt_text(api_url: str) -> str
    async def click_captcha(coordinates: list) -> bool
    async def run() -> bool
    async def close()
```

## 依赖

- AntiCAP - 验证码识别核心库
- pypinyin - 拼音转换
- playwright - 浏览器自动化
- requests - HTTP 请求

## License

Copyright (c) 2026 by lzlj, All Rights Reserved.
