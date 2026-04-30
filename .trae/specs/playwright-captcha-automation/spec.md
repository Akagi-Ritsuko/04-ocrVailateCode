# Playwright 验证码自动点击功能 Spec

## Why
需要使用 Playwright 连接到已打开的浏览器来处理网页上的文字点选验证码，通过截图识别验证码图片中的文字位置，并根据提示文字顺序自动点击完成验证。

## What Changes
- 新增 Playwright 自动化模块，用于连接已有浏览器并执行操作
- 新增验证码处理流程：连接浏览器 → 截图 → 识别 → 点击
- 新增接口调用功能，获取 prompt_text（接口地址暂时置空）
- 新增配置文件，存储 CDP 端点地址、接口地址等（暂时置空）

## Impact
- 新增文件：
  - `captcha_automation.py` - Playwright 自动化主模块
  - `config.py` - 配置文件
- 依赖现有模块：`captcha_click_solver.py`

## ADDED Requirements

### Requirement: Playwright 连接已有浏览器
系统 SHALL 使用 Playwright 连接到已打开的浏览器实例进行验证码处理。

#### Scenario: 连接浏览器
- **GIVEN** 浏览器已通过 CDP 端点启动
- **WHEN** 程序启动
- **THEN** 通过 CDP 端点地址连接到已有浏览器

#### Scenario: 截图验证码区域
- **WHEN** 连接到浏览器后
- **THEN** 对当前页面截图保存为 captcha_path

#### Scenario: 获取提示文字
- **WHEN** 需要识别验证码提示
- **THEN** 从接口获取 prompt_text（接口地址可配置，默认为空）

#### Scenario: 自动点击验证
- **WHEN** 识别出点击坐标
- **THEN** 系统按顺序点击对应位置完成验证

### Requirement: 配置管理
系统 SHALL 提供可配置的参数管理。

#### Scenario: 配置项
- **GIVEN** 配置文件存在
- **WHEN** 程序启动
- **THEN** 加载 CDP 端点地址、接口地址等配置项（默认为空字符串）

### Requirement: 验证码处理流程
系统 SHALL 实现完整的验证码处理流程。

#### Scenario: 完整流程
- **GIVEN** 浏览器已打开目标网页
- **WHEN** 执行验证码处理
- **THEN** 依次完成：连接浏览器 → 截图 → 获取提示 → 识别 → 点击 → 验证

## MODIFIED Requirements
无

## REMOVED Requirements
无
