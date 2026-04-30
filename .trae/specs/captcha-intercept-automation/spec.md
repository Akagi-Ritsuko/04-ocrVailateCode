# 验证码接口拦截与自动点击 Spec

## Why
需要通过拦截腾讯验证码接口自动获取提示文字和验证码图片，替代手动配置 API_URL 的方式，实现全自动验证码识别流程。

## What Changes
- 新增网络请求拦截功能，监听两个接口：
  - `cap_union_prehandle` 接口获取提示文字
  - `cap_union_new_getcapbysig` 接口获取验证码图片（base64）
- 直接使用 base64 数据传递给识别模块，无需下载图片
- 新增等待验证码元素就绪功能
- 新增循环拦截和执行功能
- 修改 `captcha_automation.py` 的执行流程

## Impact
- 修改文件：
  - `captcha_automation.py` - 核心自动化模块
  - `config.py` - 新增验证码相关配置
- 依赖现有模块：`captcha_click_solver.py`（支持 `solve_from_base64` 方法）

## ADDED Requirements

### Requirement: 网络请求拦截
系统 SHALL 拦截腾讯验证码相关接口请求。

#### Scenario: 拦截提示文字接口
- **GIVEN** 浏览器已连接
- **WHEN** 发起 `cap_union_prehandle` 请求
- **THEN** 拦截响应并提取 `instruction` 字段作为提示文字

#### Scenario: 拦截验证码图片接口
- **GIVEN** 浏览器已连接
- **WHEN** 发起 `cap_union_new_getcapbysig` 请求
- **THEN** 拦截响应获取 base64 图片数据

### Requirement: 验证码图片处理
系统 SHALL 直接使用 base64 数据传递给识别模块。

#### Scenario: 使用 base64 识别
- **GIVEN** 已获取 base64 图片数据
- **WHEN** 调用识别模块
- **THEN** 使用 `solve_from_base64` 方法进行识别

### Requirement: 等待验证码就绪
系统 SHALL 等待验证码元素完全加载后再执行点击。

#### Scenario: 等待元素就绪
- **GIVEN** 已获取提示文字和验证码图片
- **WHEN** id 为 `tcaptcha_transform_dy` 的元素的 left 属性为 50%
- **THEN** 开始执行验证码识别和点击

### Requirement: 执行验证码点击
系统 SHALL 在验证码图片元素上执行点击操作。

#### Scenario: 点击验证码
- **GIVEN** 验证码图片元素 `.tencent-captcha-dy__verify-bg-img` 已加载
- **WHEN** 获取识别坐标
- **THEN** 按顺序在图片元素上执行点击操作

#### Scenario: 点击确认按钮
- **GIVEN** 验证码点击操作完成
- **WHEN** 确认按钮 `.tencent-captcha-dy__verify-confirm-btn` 可见
- **THEN** 点击确认按钮

### Requirement: 循环拦截执行
系统 SHALL 循环拦截接口并执行验证流程。

#### Scenario: 循环执行
- **GIVEN** 验证流程完成
- **WHEN** 继续监听接口
- **THEN** 拦截到新的验证码请求时重新执行验证流程

### Requirement: 自动验证流程
系统 SHALL 实现完整的自动验证流程。

#### Scenario: 完整流程
- **GIVEN** 浏览器已连接并打开目标网页
- **WHEN** 执行验证码处理
- **THEN** 依次完成：拦截接口 → 获取提示 → 获取图片(base64) → 等待就绪 → 识别 → 点击 → 确认 → 循环

## MODIFIED Requirements
无

## REMOVED Requirements
无
