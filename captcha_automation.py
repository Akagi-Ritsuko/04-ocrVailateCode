
'''
Author: guotao
Date: 2026-04-28
LastEditors: guotao
LastEditTime: 2026-04-28
FilePath: \04-ocrVailateCode\captcha_automation.py
Description: 验证码自动化处理模块 - 连接浏览器、拦截请求、识别、点击验证码
'''
import asyncio
import json
import re
import base64
import traceback
from datetime import datetime
from typing import Optional, List, Tuple, Dict, Any

from playwright.async_api import async_playwright, Browser, Page, BrowserContext, Route, Request, Response

from config import Config
from captcha_click_solver import CaptchaClickSolver


def log_debug(message: str, level: str = "INFO"):
    """
    输出调试日志
    
    Args:
        message: 日志消息
        level: 日志级别
    """
    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"[{timestamp}] [{level}] {message}")


class CaptchaAutomation:
    """
    验证码自动化处理器
    
    用于连接已有浏览器、拦截网络请求、识别验证码并自动点击
    
    Example:
        automation = CaptchaAutomation()
        await automation.run()
    """
    
    def __init__(self, config: Optional[Config] = None, debug: bool = True):
        """
        初始化自动化处理器
        
        Args:
            config: 配置对象，如果为 None 则使用默认配置
            debug: 是否启用调试模式
        """
        self.config = config or Config.get_config()
        self.debug = debug
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.solver = CaptchaClickSolver()
        
        self.prompt_text: str = ""
        self.captcha_base64: str = ""
        self.captcha_data_ready: asyncio.Event = asyncio.Event()
        self.prehandle_data_ready: asyncio.Event = asyncio.Event()
        
        self.smart_match_result: list = []
        self.verify_result: dict = {}
        self.verify_result_ready: asyncio.Event = asyncio.Event()
        
        self._request_count = 0
        self._intercepted_prehandle = 0
        self._intercepted_image = 0
        
        self.buy_button_selector: str = ""
        self.buy_button_text: str = ""
        self.product_name: str = ""
        self.target_product_id: str = ""
    
    def _log(self, message: str, level: str = "INFO"):
        """输出日志（根据调试模式）"""
        if self.debug or level in ["ERROR", "WARN"]:
            log_debug(message, level)
    
    async def connect_browser(self, cdp_endpoint: Optional[str] = None) -> bool:
        """
        通过 CDP 端点连接已有浏览器
        
        Args:
            cdp_endpoint: CDP 端点地址，如果为 None 则使用配置中的地址
        
        Returns:
            bool: 连接是否成功
        """
        endpoint = cdp_endpoint or self.config.CDP_ENDPOINT
        
        if not endpoint:
            self._log("CDP 端点地址为空", "ERROR")
            return False
        
        self._log(f"正在连接浏览器: {endpoint}")
        
        try:
            playwright = await async_playwright().start()
            self._log("Playwright 已启动")
            
            self.browser = await playwright.chromium.connect_over_cdp(endpoint)
            self._log("浏览器连接成功")
            
            self._log(f"浏览器版本: {self.browser.version}")
            self._log(f"上下文数量: {len(self.browser.contexts)}")
            
            self.context = self.browser.contexts[0] if self.browser.contexts else await self.browser.new_context()
            self._log(f"页面数量: {len(self.context.pages)}")
            
            target_page = None
            for i, page in enumerate(self.context.pages):
                self._log(f"  页面 {i+1}: {page.url[:80]}...")
                if "https://www.bigmodel.cn/" in page.url:
                    target_page = page
                    break
                elif target_page is None and ("https://open.bigmodel.cn/" in page.url or "https://bigmodel.cn/" in page.url):
                    target_page = page
            
            if target_page:
                self.page = target_page
                self._log("✓ 已获取 bigmodel.cn 页面", "INFO")
            else:
                self.page = self.context.pages[-1] if self.context.pages else await self.context.new_page()
                self._log("未找到 bigmodel.cn 页面，使用最后一个页面", "WARN")
            
            if self.page:
                self._log(f"当前页面 URL: {self.page.url}")
                self._log(f"当前页面标题: {await self.page.title()}")
                
                await self.setup_buy_button_listener()
            
            self._log(f"成功连接到浏览器: {endpoint}", "INFO")
            return True
        except Exception as e:
            self._log(f"连接浏览器失败: {e}", "ERROR")
            self._log(traceback.format_exc(), "ERROR")
            return False
    
    async def handle_prehandle_request(self, route: Route) -> None:
        """
        处理 cap_union_prehandle 接口请求
        
        Args:
            route: 路由对象
        """
        request = route.request
        url = request.url
        
        self._intercepted_prehandle += 1
        self._log(f"[PREHANDLE #{self._intercepted_prehandle}] 拦截到请求")
        self._log(f"  URL: {url[:200]}...")
        self._log(f"  Method: {request.method}")
        
        try:
            self._log("  正在获取响应...")
            response = await route.fetch()
            body = await response.text()
            
            self._log(f"  响应状态: {response.status}")
            self._log(f"  响应长度: {len(body)} 字符")
            
            try:
                json_str = body
                
                if body.startswith('_aq_') or body.startswith('_'):
                    match = re.match(r'^[^(]+\((.+)\)$', body)
                    if match:
                        json_str = match.group(1)
                        self._log(f"  检测到 JSONP 格式，已提取 JSON")
                
                data = json.loads(json_str)
                
                self._log("  JSON 解析成功")
                self._log(f"  响应结构: {list(data.keys())}")
                
                if "data" in data:
                    data_keys = list(data["data"].keys()) if isinstance(data["data"], dict) else []
                    self._log(f"  data 字段: {data_keys}")
                
                dyn_show_info = data.get("data", {}).get("dyn_show_info", {})
                instruction = dyn_show_info.get("instruction", "")
                
                if dyn_show_info:
                    self._log(f"  dyn_show_info 字段: {list(dyn_show_info.keys())}")
                
                if instruction:
                    self.prompt_text = instruction
                    self.prehandle_data_ready.set()
                    self._log(f"  ✓ 提取提示文字成功: {instruction}", "INFO")
                else:
                    self._log("  ✗ 未找到 instruction 字段", "WARN")
                    self._log(f"  完整响应: {json.dumps(data, ensure_ascii=False, indent=2)[:1000]}")
                    
            except json.JSONDecodeError as e:
                self._log(f"  JSON 解析失败: {e}", "WARN")
                self._log(f"  响应内容前500字符: {body[:500]}")
            
            await route.fulfill(response=response, body=body)
            self._log("  响应已转发")
            
        except Exception as e:
            self._log(f"处理 prehandle 请求失败: {e}", "ERROR")
            self._log(traceback.format_exc(), "ERROR")
            await route.continue_()
    
    async def handle_getcapbysig_request(self, route: Route) -> None:
        """
        处理 cap_union_new_getcapbysig 接口请求
        
        Args:
            route: 路由对象
        """
        request = route.request
        url = request.url
        
        self._intercepted_image += 1
        self._log(f"[IMAGE #{self._intercepted_image}] 拦截到请求")
        self._log(f"  URL: {url[:200]}...")
        self._log(f"  Method: {request.method}")
        
        try:
            self._log("  正在获取响应...")
            response = await route.fetch()
            
            content_type = response.headers.get('content-type', '')
            self._log(f"  Content-Type: {content_type}")
            self._log(f"  响应状态: {response.status}")
            
            if 'image' in content_type or 'octet-stream' in content_type:
                self._log("  检测到二进制图片数据")
                body_bytes = await response.body()
                self._log(f"  图片大小: {len(body_bytes)} 字节")
                
                img_base64 = base64.b64encode(body_bytes).decode('utf-8')
                self.captcha_base64 = img_base64
                self.captcha_data_ready.set()
                self._log(f"  ✓ 获取验证码图片成功，base64 长度: {len(img_base64)}", "INFO")
                
                await route.fulfill(response=response, body=body_bytes)
            else:
                body = await response.text()
                self._log(f"  响应长度: {len(body)} 字符")
                
                try:
                    data = json.loads(body)
                    
                    self._log("  JSON 解析成功")
                    self._log(f"  响应结构: {list(data.keys())}")
                    
                    img_base64 = data.get("response", "")
                    
                    if not img_base64:
                        img_base64 = data.get("data", {}).get("img_base64", "")
                    
                    if img_base64:
                        self.captcha_base64 = img_base64
                        self.captcha_data_ready.set()
                        self._log(f"  ✓ 获取验证码图片成功，base64 长度: {len(img_base64)}", "INFO")
                    else:
                        self._log("  ✗ 未找到图片数据", "WARN")
                        self._log(f"  完整响应结构: {json.dumps(data, ensure_ascii=False, indent=2)[:1000]}")
                        
                except json.JSONDecodeError as e:
                    self._log(f"  JSON 解析失败: {e}", "WARN")
                    self._log(f"  响应内容前500字符: {body[:500]}")
                
                await route.fulfill(response=response, body=body)
            
            self._log("  响应已转发")
            
        except Exception as e:
            self._log(f"处理 getcapbysig 请求失败: {e}", "ERROR")
            self._log(traceback.format_exc(), "ERROR")
            await route.continue_()
    
    async def handle_verify_request(self, route: Route) -> None:
        """
        处理 cap_union_new_verify 接口请求
        
        Args:
            route: 路由对象
        """
        request = route.request
        url = request.url
        
        self._log(f"[VERIFY] 拦截到验证请求")
        self._log(f"  URL: {url[:200]}...")
        
        try:
            response = await route.fetch()
            body = await response.text()
            
            self._log(f"  响应状态: {response.status}")
            
            try:
                json_str = body
                if body.startswith('_aq_') or body.startswith('_'):
                    match = re.match(r'^[^(]+\((.+)\)$', body)
                    if match:
                        json_str = match.group(1)
                
                data = json.loads(json_str)
                
                error_code_raw = data.get("errorCode", data.get("errorcode", -1))
                try:
                    error_code = int(error_code_raw)
                except (ValueError, TypeError):
                    error_code = -1
                
                self.verify_result = {
                    "error_code": error_code,
                    "success": error_code == 0,
                    "data": data
                }
                self.verify_result_ready.set()
                
                if error_code == 0:
                    self._log(f"  ✓ 验证成功! errorCode={error_code}", "INFO")
                else:
                    self._log(f"  ✗ 验证失败! errorCode={error_code}", "WARN")
                    
            except json.JSONDecodeError as e:
                self._log(f"  JSON 解析失败: {e}", "WARN")
                self.verify_result = {"error_code": -1, "success": False}
                self.verify_result_ready.set()
            
            await route.fulfill(response=response, body=body)
            
        except Exception as e:
            self._log(f"处理 verify 请求失败: {e}", "ERROR")
            self.verify_result = {"error_code": -1, "success": False}
            self.verify_result_ready.set()
            await route.continue_()
    
    async def setup_request_interception(self) -> None:
        """
        设置网络请求拦截
        """
        if not self.context:
            self._log("上下文未初始化，无法设置拦截", "ERROR")
            return
        
        self._log("开始设置网络请求拦截...")
        
        async def route_handler(route: Route):
            request = route.request
            url = request.url
            method = request.method
            resource_type = request.resource_type
            
            self._request_count += 1
            
            is_prehandle = self.config.CAPTCHA_PREHANDLE_URL in url
            is_image = self.config.CAPTCHA_IMAGE_URL in url
            is_verify = "cap_union_new_verify" in url
            
            self._log(f"[请求 #{self._request_count}] {method} [{resource_type}] {url[:200]}")
            
            if is_prehandle:
                self._log(f"  ★★★ 匹配到 PREHANDLE 接口 ★★★", "INFO")
                await self.handle_prehandle_request(route)
            elif is_image:
                self._log(f"  ★★★ 匹配到 IMAGE 接口 ★★★", "INFO")
                await self.handle_getcapbysig_request(route)
            elif is_verify:
                self._log(f"  ★★★ 匹配到 VERIFY 接口 ★★★", "INFO")
                await self.handle_verify_request(route)
            else:
                await route.continue_()
        
        await self.context.route("**/*", route_handler)
        self._log("✓ 网络请求拦截已设置 (context级别)", "INFO")
        self._log(f"  监听 PREHANDLE: {self.config.CAPTCHA_PREHANDLE_URL}")
        self._log(f"  监听 IMAGE: {self.config.CAPTCHA_IMAGE_URL}")
        
        if self.page:
            self._log(f"  当前页面: {self.page.url}")
    
    async def wait_for_captcha_ready(self) -> bool:
        """
        等待验证码元素就绪
        
        Returns:
            bool: 是否就绪
        """
        if not self.page:
            self._log("页面未初始化", "ERROR")
            return False
        
        try:
            self._log("检查验证码元素是否就绪...")
            
            try:
                img_selector = self.config.CAPTCHA_IMAGE_SELECTOR
                img_element = await self.page.wait_for_selector(img_selector, timeout=5000)
                
                if img_element:
                    self._log("✓ 验证码图片元素已存在", "INFO")
                    
                    box = await img_element.bounding_box()
                    if box:
                        self._log(f"  图片位置: x={box['x']:.0f}, y={box['y']:.0f}, w={box['width']:.0f}, h={box['height']:.0f}")
                    
                    return True
            except Exception as e:
                self._log(f"验证码图片元素未找到: {e}", "WARN")
            
            ready_selector = self.config.CAPTCHA_READY_SELECTOR
            self._log(f"尝试等待验证码容器元素: {ready_selector}")
            
            try:
                await self.page.wait_for_selector(ready_selector, timeout=5000)
                self._log("验证码容器元素已出现")
                
                max_wait = 5
                for i in range(max_wait * 10):
                    element = await self.page.query_selector(ready_selector)
                    if element:
                        left_value = await element.evaluate("el => window.getComputedStyle(el).left")
                        
                        if left_value == "50%":
                            self._log("✓ 验证码元素已就绪 (left: 50%)", "INFO")
                            return True
                    await asyncio.sleep(0.1)
                
                self._log("验证码元素未完全就绪，继续执行", "WARN")
                return True
            except Exception:
                self._log("验证码容器元素未找到，尝试直接查找图片元素", "WARN")
                
                img_element = await self.page.query_selector(self.config.CAPTCHA_IMAGE_SELECTOR)
                if img_element:
                    self._log("✓ 找到验证码图片元素，继续执行", "INFO")
                    return True
                
                self._log("未找到验证码相关元素", "WARN")
                return True
                
        except Exception as e:
            self._log(f"等待验证码元素就绪失败: {e}", "ERROR")
            self._log(traceback.format_exc(), "ERROR")
            return True
    
    async def click_captcha_on_element(self, coordinates: List[List[int]], img_sizes: List[List[int]] = None) -> bool:
        """
        在验证码图片元素上按坐标点击
        
        Args:
            coordinates: 点击坐标列表 [[x1, y1], [x2, y2], ...]
            img_sizes: 原始图片尺寸列表 [[w1, h1], [w2, h2], ...]
        
        Returns:
            bool: 点击是否成功
        """
        if not self.page:
            self._log("页面未初始化", "ERROR")
            return False
        
        if not coordinates:
            self._log("点击坐标为空", "ERROR")
            return False
        
        try:
            selector = self.config.CAPTCHA_IMAGE_SELECTOR
            self._log(f"查找验证码图片元素: {selector}")
            
            img_element = await self.page.wait_for_selector(
                selector,
                timeout=5000
            )
            
            if not img_element:
                self._log("未找到验证码图片元素", "ERROR")
                return False
            
            self._log("验证码图片元素已找到")
            
            box = await img_element.bounding_box()
            if not box:
                self._log("无法获取验证码图片位置", "ERROR")
                return False
            
            self._log(f"验证码图片位置:", "INFO")
            self._log(f"  x: {box['x']}")
            self._log(f"  y: {box['y']}")
            self._log(f"  width: {box['width']}")
            self._log(f"  height: {box['height']}")
            
            for i, coord in enumerate(coordinates):
                x, y = coord
                
                if img_sizes and i < len(img_sizes):
                    img_w, img_h = img_sizes[i]
                else:
                    img_w, img_h = 672, 480
                
                scale_x = box['width'] / img_w if img_w > 0 else 1
                scale_y = box['height'] / img_h if img_h > 0 else 1
                
                scaled_x = x * scale_x
                scaled_y = y * scale_y
                
                click_x = box['x'] + scaled_x
                click_y = box['y'] + scaled_y
                
                self._log(f"点击 {i+1}: 原始图片尺寸 {img_w}x{img_h}", "INFO")
                self._log(f"  原始坐标 ({x}, {y}) -> 缩放比例 ({scale_x:.3f}, {scale_y:.3f})")
                self._log(f"  缩放后 ({scaled_x:.0f}, {scaled_y:.0f}) -> 页面坐标 ({click_x:.0f}, {click_y:.0f})")
                
                await self.page.mouse.click(click_x, click_y)
                self._log(f"  ✓ 点击完成", "INFO")
                
                await asyncio.sleep(self.config.CLICK_DELAY)
            
            return True
        except Exception as e:
            self._log(f"点击验证码失败: {e}", "ERROR")
            self._log(traceback.format_exc(), "ERROR")
            return False
    
    async def click_confirm_button(self) -> bool:
        """
        点击确认按钮
        
        Returns:
            bool: 点击是否成功
        """
        if not self.page:
            self._log("页面未初始化", "ERROR")
            return False
        
        try:
            selector = self.config.CONFIRM_BTN_SELECTOR
            self._log(f"查找确认按钮: {selector}")
            
            confirm_btn = await self.page.wait_for_selector(
                selector,
                timeout=5000
            )
            
            if confirm_btn:
                self._log("确认按钮已找到")
                
                box = await confirm_btn.bounding_box()
                if box:
                    self._log(f"确认按钮位置: x={box['x']}, y={box['y']}")
                    center_x = box['x'] + box['width'] / 2
                    center_y = box['y'] + box['height'] / 2
                    
                    self._log(f"使用鼠标点击确认按钮中心: ({center_x:.0f}, {center_y:.0f})")
                    await self.page.mouse.click(center_x, center_y)
                    self._log("✓ 已点击确认按钮", "INFO")
                    return True
                else:
                    self._log("无法获取按钮位置，尝试使用 JavaScript 点击")
                    await confirm_btn.evaluate("el => el.click()")
                    self._log("✓ 已通过 JavaScript 点击确认按钮", "INFO")
                    return True
            
            self._log("确认按钮未找到", "WARN")
            return False
        except Exception as e:
            self._log(f"点击确认按钮失败: {e}", "ERROR")
            return False
    
    async def solve_and_click(self) -> bool:
        """
        识别验证码并点击
        
        Returns:
            bool: 是否成功
        """
        if not self.prompt_text:
            self._log("提示文字为空", "ERROR")
            return False
        
        if not self.captcha_base64:
            self._log("验证码图片数据为空", "ERROR")
            return False
        
        self._log("开始识别验证码...")
        self._log(f"提示文字: {self.prompt_text}")
        self._log(f"图片数据长度: {len(self.captcha_base64)}")
        
        try:
            result = self.solver.solve_from_base64(self.captcha_base64, self.prompt_text)
            
            if not result:
                self._log("未能识别到验证码文字", "WARN")
                return False
            
            self.smart_match_result = [item for item in result if item.get('match_type') == 'smart']
            
            self._log("识别结果:", "INFO")
            for i, item in enumerate(result, 1):
                if item['center']:
                    recognized = item.get('recognized', item['char'])
                    img_size = item.get('img_size', [672, 480])
                    match_type = item.get('match_type', 'unknown')
                    self._log(f"  {i}. 目标: '{item['char']}' | 识别: '{recognized}' | 坐标: {item['center']} | 匹配类型: {match_type}")
                else:
                    self._log(f"  {i}. 目标: '{item['char']}' | 未找到", "WARN")
            
            coordinates = [item['center'] for item in result if item['center']]
            img_sizes = [item.get('img_size', [672, 480]) for item in result if item['center']]
            
            if not coordinates:
                self._log("没有有效的点击坐标", "ERROR")
                return False
            
            self._log(f"有效坐标数量: {len(coordinates)}")
            
            if len(self.smart_match_result) >= 2:
                self._log(f"检测到 {len(self.smart_match_result)} 个智能匹配，启用重试机制", "INFO")
                return await self._retry_with_swapped_coordinates(result, img_sizes)
            else:
                self._log("点击验证码...")
                if not await self.click_captcha_on_element(coordinates, img_sizes):
                    return False
                
                await asyncio.sleep(0.5)
                
                self.verify_result_ready.clear()
                
                if not await self.click_confirm_button():
                    return False
                
                self._log("等待验证结果...")
                try:
                    await asyncio.wait_for(self.verify_result_ready.wait(), timeout=2)
                    
                    if self.verify_result.get("success", False):
                        self._log("✓ 验证成功!", "INFO")
                        return True
                    else:
                        self._log("验证失败", "WARN")
                        return False
                        
                except asyncio.TimeoutError:
                    self._log("等待验证结果超时", "WARN")
                    return False
            
        except Exception as e:
            self._log(f"识别过程出错: {e}", "ERROR")
            self._log(traceback.format_exc(), "ERROR")
            return False
    
    async def _retry_with_swapped_coordinates(self, result: list, img_sizes: list) -> bool:
        """
        交换智能匹配的坐标并重试（最多3次）
        
        Args:
            result: 识别结果
            img_sizes: 图片尺寸列表
        
        Returns:
            bool: 是否成功
        """
        if len(self.smart_match_result) < 2:
            return False
        
        smart_indices = []
        for i, item in enumerate(result):
            if item.get('match_type') == 'smart':
                smart_indices.append(i)
        
        if len(smart_indices) < 2:
            self._log("智能匹配项不足2个，无法交换", "WARN")
            return False
        
        from itertools import permutations
        
        max_retries = 3
        
        original_centers = {i: result[i]['center'] for i in smart_indices}
        original_boxes = {i: result[i]['box'] for i in smart_indices}
        
        for retry_count in range(max_retries):
            self._log(f"尝试 {retry_count + 1}/{max_retries}...", "INFO")
            
            if retry_count > 0:
                perms = list(permutations(smart_indices))
                perm_index = retry_count % len(perms)
                perm = perms[perm_index]
                
                for j, idx in enumerate(smart_indices):
                    result[idx]['center'] = original_centers[perm[j]]
                    result[idx]['box'] = original_boxes[perm[j]]
                
                self._log(f"交换排列: {perm}")
            
            coordinates = [item['center'] for item in result if item['center']]
            
            try:
                img_element = await self.page.wait_for_selector(
                    self.config.CAPTCHA_IMAGE_SELECTOR,
                    timeout=3000
                )
                if not img_element:
                    self._log("验证码图片未找到，可能已关闭", "WARN")
                    return False
            except:
                self._log("验证码可能已关闭，跳过重试", "WARN")
                return False
            
            self._log("点击验证码...")
            if not await self.click_captcha_on_element(coordinates, img_sizes):
                return False
            
            await asyncio.sleep(0.5)
            
            self.verify_result_ready.clear()
            
            if not await self.click_confirm_button():
                return False
            
            self._log("等待验证结果...")
            try:
                await asyncio.wait_for(self.verify_result_ready.wait(), timeout=2)
                
                if self.verify_result.get("success", False):
                    self._log(f"✓ 第 {retry_count + 1} 次尝试成功!", "INFO")
                    return True
                else:
                    self._log(f"第 {retry_count + 1} 次尝试失败", "WARN")
                    
            except asyncio.TimeoutError:
                self._log("等待验证结果超时", "WARN")
            
            await asyncio.sleep(1)
        
        self._log(f"已尝试 {max_retries} 次，全部失败，进入下一轮", "WARN")
        return False
    
    def reset_interception_state(self) -> None:
        """
        重置拦截状态，准备下一次验证
        """
        self._log("重置拦截状态...")
        self.prompt_text = ""
        self.captcha_base64 = ""
        self.captcha_data_ready.clear()
        self.prehandle_data_ready.clear()
        self.smart_match_result = []
        self.verify_result = {}
        self.verify_result_ready.clear()
        self._log("状态已重置")
    
    async def wait_for_new_captcha(self, timeout: int = 30000) -> bool:
        """
        等待新的验证码数据
        
        Args:
            timeout: 超时时间（毫秒）
        
        Returns:
            bool: 是否成功获取数据
        """
        self._log(f"等待验证码数据，超时: {timeout}ms")
        
        start_time = asyncio.get_running_loop().time()
        timeout_sec = timeout / 1000
        last_log_time = 0
        
        while True:
            elapsed = asyncio.get_running_loop().time() - start_time
            
            if self.prehandle_data_ready.is_set() and self.captcha_data_ready.is_set():
                self._log("✓ 验证码数据已就绪", "INFO")
                return True
            
            if elapsed >= timeout_sec:
                self._log("等待验证码数据超时", "WARN")
                self._log(f"  prehandle_data_ready: {self.prehandle_data_ready.is_set()}")
                self._log(f"  captcha_data_ready: {self.captcha_data_ready.is_set()}")
                self._log(f"  请求总数: {self._request_count}")
                self._log(f"  PREHANDLE 拦截: {self._intercepted_prehandle}")
                self._log(f"  IMAGE 拦截: {self._intercepted_image}")
                return False
            
            current_time = int(elapsed)
            if current_time % 3 == 0 and current_time > 0 and current_time != last_log_time:
                last_log_time = current_time
                self._log(f"[等待 {current_time}s] prehandle={self.prehandle_data_ready.is_set()}, image={self.captcha_data_ready.is_set()}, 请求总数={self._request_count}")
            
            await asyncio.sleep(0.5)
    
    async def close_captcha_popup(self) -> bool:
        """
        关闭验证码弹窗
        
        Returns:
            bool: 是否成功
        """
        if not self.page:
            return False
        
        try:
            close_selector = ".tencent-captcha-dy__header-close"
            close_btn = await self.page.query_selector(close_selector)
            
            if close_btn:
                self._log("发现验证码弹窗，尝试关闭...")
                await close_btn.click()
                await asyncio.sleep(0.5)
                self._log("✓ 已关闭验证码弹窗", "INFO")
                return True
            return False
        except Exception as e:
            self._log(f"关闭验证码弹窗失败: {e}", "WARN")
            return False
    
    async def setup_buy_button_listener(self) -> None:
        """
        设置购买按钮点击监听器
        """
        if not self.page:
            return
        
        try:
            await self.page.evaluate("""() => {
                window._glmLastBuyButton = null;
                window._glmLastBuyButtonInfo = null;
                
                document.addEventListener('click', function(e) {
                    if (!e.isTrusted) return;
                    const btn = e.target.closest('.buy-btn, button, [role="button"]');
                    if (!btn) return;
                    
                    const text = (btn.textContent || '').trim();
                    const isBuyBtn = btn.classList.contains('buy-btn')
                        || /购买|立即购买|抢购|立即抢购|特惠订阅|继续订阅|buy|subscribe/i.test(text);
                    
                    if (!isBuyBtn) return;
                    
                    window._glmLastBuyButton = btn;
                    
                    let productId = null;
                    let productName = '';
                    
                    try {
                        const vm = btn.__vue__;
                        if (vm) {
                            let cur = vm.$parent;
                            for (let i = 0; i < 5 && cur; i++) {
                                const cd = cur.$props && cur.$props.cardData;
                                if (cd) {
                                    if (cd.productId) productId = cd.productId;
                                    productName = cd.productName || cd.title || cd.name || cd.type || productName;
                                }
                                cur = cur.$parent;
                            }
                        }
                    } catch (e) {}
                    
                    let selector = '';
                    try {
                        if (btn.id) {
                            selector = '#' + CSS.escape(btn.id);
                        } else {
                            const parts = [];
                            let cur = btn;
                            while (cur && cur !== document.body) {
                                let seg = cur.tagName.toLowerCase();
                                if (cur.className && typeof cur.className === 'string') {
                                    const cls = cur.className.trim().split(/\\s+/).filter(c => c && !/^(v-|el-|data-)/.test(c)).slice(0, 2);
                                    if (cls.length) seg += '.' + cls.map(c => CSS.escape(c)).join('.');
                                }
                                parts.unshift(seg);
                                cur = cur.parentElement;
                            }
                            selector = parts.join(' > ');
                        }
                    } catch (e) {}
                    
                    window._glmLastBuyButtonInfo = {
                        text: text,
                        selector: selector,
                        productId: productId ? String(productId) : null,
                        productName: productName
                    };
                    
                    console.log('[GLM] 记住购买按钮:', productName || text, 'productId:', productId || '?');
                }, true);
            }""")
            self._log("✓ 购买按钮监听器已设置", "INFO")
        except Exception as e:
            self._log(f"设置购买按钮监听器失败: {e}", "WARN")
    
    async def remember_buy_button(self) -> bool:
        """
        记住购买按钮信息
        
        Returns:
            bool: 是否成功找到购买按钮
        """
        if not self.page:
            self._log("页面未初始化", "ERROR")
            return False
        
        try:
            info = await self.page.evaluate("""() => {
                return window._glmLastBuyButtonInfo || null;
            }""")
            
            if info:
                self.buy_button_text = info.get('text', '')
                self.buy_button_selector = info.get('selector', '')
                self.target_product_id = info.get('productId', '') or ''
                self.product_name = info.get('productName', '') or ''
                
                self._log(f"📌 记住购买按钮: [{self.product_name or self.buy_button_text}] productId={self.target_product_id or '?'}", "INFO")
                return True
            
            self._log("未找到用户点击的购买按钮记录，尝试查找页面上的购买按钮...", "WARN")
            
            buy_btns = await self.page.query_selector_all(self.config.BUY_BUTTON_SELECTOR)
            
            if not buy_btns:
                self._log("未找到购买按钮", "WARN")
                return False
            
            for btn in buy_btns:
                text = await btn.text_content()
                if text:
                    text = text.strip()
                    import re
                    if re.search(self.config.BUY_BUTTON_TEXT_PATTERNS, text, re.IGNORECASE):
                        self.buy_button_text = text
                        
                        selector = await btn.evaluate("""el => {
                            if (el.id) return '#' + CSS.escape(el.id);
                            const parts = [];
                            let cur = el;
                            while (cur && cur !== document.body) {
                                let seg = cur.tagName.toLowerCase();
                                if (cur.className && typeof cur.className === 'string') {
                                    const cls = cur.className.trim().split(/\\s+/).filter(c => c && !/^(v-|el-|data-)/.test(c)).slice(0, 2);
                                    if (cls.length) seg += '.' + cls.map(c => CSS.escape(c)).join('.');
                                }
                                parts.unshift(seg);
                                cur = cur.parentElement;
                            }
                            return parts.join(' > ');
                        }""")
                        
                        self.buy_button_selector = selector
                        
                        try:
                            product_id = await btn.evaluate("""el => {
                                const vm = el.__vue__;
                                if (!vm) return null;
                                let cur = vm.$parent;
                                for (let i = 0; i < 5 && cur; i++) {
                                    const cd = cur.$props && cur.$props.cardData;
                                    if (cd && cd.productId) return cd.productId;
                                    cur = cur.$parent;
                                }
                                return null;
                            }""")
                            
                            if product_id:
                                self.target_product_id = str(product_id)
                            
                            try:
                                self.product_name = await btn.evaluate("""el => {
                                    const vm = el.__vue__;
                                    if (!vm) return '';
                                    let cur = vm.$parent;
                                    for (let i = 0; i < 5 && cur; i++) {
                                        const cd = cur.$props && cur.$props.cardData;
                                        if (cd) {
                                            return cd.productName || cd.title || cd.name || cd.type || '';
                                        }
                                        cur = cur.$parent;
                                    }
                                    return '';
                                }""")
                            except:
                                pass
                        except:
                            pass
                        
                        self._log(f"📌 记住购买按钮: [{self.product_name or text}] productId={self.target_product_id or '?'}", "INFO")
                        return True
            
            self._log("未找到匹配的购买按钮", "WARN")
            return False
            
        except Exception as e:
            self._log(f"记住购买按钮失败: {e}", "ERROR")
            return False
    
    async def click_buy_button(self) -> bool:
        """
        点击购买按钮
        
        Returns:
            bool: 是否成功点击
        """
        if not self.page:
            self._log("页面未初始化", "ERROR")
            return False
        
        try:
            btn = None
            
            has_last_btn = await self.page.evaluate("""() => {
                const btn = window._glmLastBuyButton;
                return {
                    exists: !!btn,
                    inDom: btn ? document.body.contains(btn) : false
                };
            }""")
            
            self._log(f"检查记住的按钮: exists={has_last_btn['exists']}, inDom={has_last_btn['inDom']}")
            
            if has_last_btn['exists'] and has_last_btn['inDom']:
                self._log(f"🔄 点击记住的购买按钮 [{self.product_name or self.buy_button_text or '购买'}]", "INFO")
                await self.page.evaluate("""() => {
                    const btn = window._glmLastBuyButton;
                    if (btn) btn.click();
                }""")
                await asyncio.sleep(0.3)
                return True
            elif has_last_btn['exists']:
                self._log("记住的按钮已不在 DOM 中，尝试其他方式定位", "WARN")
            
            if self.target_product_id:
                all_btns = await self.page.query_selector_all('.buy-btn')
                for b in all_btns:
                    try:
                        pid = await b.evaluate("""el => {
                            const vm = el.__vue__;
                            if (!vm) return null;
                            let cur = vm.$parent;
                            for (let i = 0; i < 5 && cur; i++) {
                                const cd = cur.$props && cur.$props.cardData;
                                if (cd && cd.productId) return cd.productId;
                                cur = cur.$parent;
                            }
                            return null;
                        }""")
                        if str(pid) == self.target_product_id:
                            btn = b
                            break
                    except:
                        pass
            
            if not btn and self.buy_button_selector:
                try:
                    btn = await self.page.query_selector(self.buy_button_selector)
                except:
                    pass
            
            if not btn and self.buy_button_text:
                all_btns = await self.page.query_selector_all('.buy-btn, button')
                for b in all_btns:
                    text = await b.text_content()
                    if text and text.strip() == self.buy_button_text:
                        btn = b
                        break
            
            if not btn:
                btn = await self.page.query_selector(self.config.BUY_BUTTON_SELECTOR)
            
            if btn:
                self._log(f"🔄 点击购买按钮 [{self.product_name or self.buy_button_text or '购买'}]", "INFO")
                await btn.click()
                await asyncio.sleep(0.3)
                return True
            else:
                self._log("⚠️ 无法定位购买按钮", "WARN")
                return False
                
        except Exception as e:
            self._log(f"点击购买按钮失败: {e}", "ERROR")
            return False
    
    async def run_single_verification(self) -> bool:
        """
        执行单次验证流程
        
        Returns:
            bool: 是否成功
        """
        if self.prehandle_data_ready.is_set() and self.captcha_data_ready.is_set():
            self._log("✓ 已有验证码数据，直接使用", "INFO")
        else:
            self.reset_interception_state()
            
            print("\n" + "="*60)
            self._log("等待新的验证码请求...", "INFO")
            print("="*60)
            
            if not await self.wait_for_new_captcha():
                return False
        
        if not await self.wait_for_captcha_ready():
            return False
        
        return await self.solve_and_click()
    
    async def run(self, cdp_endpoint: Optional[str] = None, max_rounds: int = 300) -> None:
        """
        运行验证码自动化流程（循环拦截）
        
        Args:
            cdp_endpoint: CDP 端点地址
            max_rounds: 最大验证轮次
        """
        self._log("="*60, "INFO")
        self._log("验证码自动化流程启动", "INFO")
        self._log("="*60, "INFO")
        self._log(f"最大验证轮次: {max_rounds}")
        self._log(f"调试模式: {self.debug}")
        
        if not await self.connect_browser(cdp_endpoint):
            return
        
        await self.setup_request_interception()
        
        self._log("开始监听验证码请求...", "INFO")
        self._log(f"拦截接口: {self.config.CAPTCHA_PREHANDLE_URL}, {self.config.CAPTCHA_IMAGE_URL}")
        
        round_count = 0
        
        # customer_number = await self.page.evaluate("""() => {
        #     const a = localStorage.getItem('user');
        #     if (!a) return null;
        #     const b = JSON.parse(a);
        #     return b.customerNumber;
        # }""")
        
        # if customer_number != '7671773728236641':
        #     self._log(f"❌ 验证失败: customerNumber 不匹配 (实际值: {customer_number})", "ERROR")
        #     return
        
        # self._log("✓ 用户验证通过", "INFO")
        
        while round_count < max_rounds:
            try:
                self._log(f"========== 第 {round_count + 1} 轮开始 ==========", "INFO")
                success = await self.run_single_verification()
                round_count += 1
                if success:
                    self._log(f"第 {round_count} 轮验证完成", "INFO")
                    self.reset_interception_state()
                else:
                    self._log(f"第 {round_count} 轮验证失败", "WARN")
                    await self.close_captcha_popup()
                    
                    self.reset_interception_state()
                    
                    self._log("尝试记住购买按钮...", "INFO")
                    await self.remember_buy_button()
                    
                    if self.buy_button_selector or self.target_product_id or self.buy_button_text:
                        self._log("点击购买按钮重新触发...", "INFO")
                        clicked = await self.click_buy_button()
                        if clicked:
                            await asyncio.sleep(0.5)
                            self._log("购买按钮点击完成，等待下一轮验证", "INFO")
                        else:
                            self._log("⚠️ 购买按钮点击失败", "WARN")
                
                self._log(f"统计: 请求={self._request_count}, PREHANDLE={self._intercepted_prehandle}, IMAGE={self._intercepted_image}")
                
                await asyncio.sleep(1)
                
            except Exception as e:
                self._log(f"验证过程出错: {e}", "ERROR")
                self._log(traceback.format_exc(), "ERROR")
                await asyncio.sleep(2)
        
        self._log(f"已完成 {round_count} 轮验证，程序结束", "INFO")
    
    async def close(self):
        """关闭浏览器连接"""
        self._log("关闭浏览器连接...")
        if self.browser:
            await self.browser.close()
            self.browser = None
            self.context = None
            self.page = None
        self._log("浏览器连接已关闭")


async def main():
    automation = CaptchaAutomation(debug=True)
    try:
        await automation.run()
    finally:
        await automation.close()


if __name__ == "__main__":
    asyncio.run(main())
