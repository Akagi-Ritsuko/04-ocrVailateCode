# Tasks

- [x] Task 1: 修改 config.py 添加验证码相关配置
  - [x] SubTask 1.1: 添加验证码接口 URL 匹配模式
  - [x] SubTask 1.2: 添加验证码图片元素选择器配置 `.tencent-captcha-dy__verify-bg-img`
  - [x] SubTask 1.3: 添加确认按钮选择器配置 `.tencent-captcha-dy__verify-confirm-btn`

- [x] Task 2: 实现网络请求拦截功能
  - [x] SubTask 2.1: 创建拦截 `cap_union_prehandle` 接口的方法，提取 instruction 字段
  - [x] SubTask 2.2: 创建拦截 `cap_union_new_getcapbysig` 接口的方法，获取 base64 图片

- [x] Task 3: 实现等待验证码元素就绪功能
  - [x] SubTask 3.1: 创建等待 `tcaptcha_transform_dy` 元素 left 为 50% 的方法

- [x] Task 4: 实现验证码点击和确认功能
  - [x] SubTask 4.1: 在 `.tencent-captcha-dy__verify-bg-img` 元素上执行点击
  - [x] SubTask 4.2: 点击确认按钮 `.tencent-captcha-dy__verify-confirm-btn`

- [x] Task 5: 实现循环拦截执行功能
  - [x] SubTask 5.1: 创建循环监听接口的方法
  - [x] SubTask 5.2: 拦截到新请求时重新执行验证流程

- [x] Task 6: 修改 captcha_automation.py 主流程
  - [x] SubTask 6.1: 整合所有功能到 run 方法，使用 base64 数据调用 `solve_from_base64`
  - [x] SubTask 6.2: 实现完整的循环验证流程

- [x] Task 7: 测试验证
  - [x] SubTask 7.1: 测试接口拦截功能
  - [x] SubTask 7.2: 测试完整验证流程

# Task Dependencies
- [Task 2] depends on [Task 1]
- [Task 3] depends on [Task 1]
- [Task 4] depends on [Task 2, Task 3]
- [Task 5] depends on [Task 4]
- [Task 6] depends on [Task 5]
- [Task 7] depends on [Task 6]
