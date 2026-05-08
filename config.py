'''
Author: guotao
Date: 2026-05-01 00:24:28
LastEditors: guotao
LastEditTime: 2026-05-03 10:13:17
FilePath: \04-ocrVailateCode\config.py
Description: 
'''
from dataclasses import dataclass, field


@dataclass
class Config:
    CDP_ENDPOINT: str = "http://localhost:9222"
    SCREENSHOT_PATH: str = "captcha.jpg"
    
    CAPTCHA_PREHANDLE_URL: str = "cap_union_prehandle"
    CAPTCHA_IMAGE_URL: str = "cap_union_new_getcapbysig"
    
    CAPTCHA_IMAGE_SELECTOR: str = ".tencent-captcha-dy__verify-bg-img"
    CONFIRM_BTN_SELECTOR: str = ".tencent-captcha-dy__verify-confirm-btn"
    CAPTCHA_READY_SELECTOR: str = "#tcaptcha_transform_dy"
    
    BUY_BUTTON_SELECTOR: str = ".buy-btn"
    BUY_BUTTON_TEXT_PATTERNS: str = "购买|立即购买|抢购|立即抢购|特惠订阅|继续订阅|buy|subscribe"
    
    CLICK_DELAY: float = 0.01
    WAIT_TIMEOUT: int = 30000

    @classmethod
    def get_config(cls) -> "Config":
        return cls()
