'''
Author: guotao
Date: 2026-04-28 10:42:04
LastEditors: guotao
LastEditTime: 2026-04-29 09:52:57
FilePath: \04-ocrVailateCode\captcha_click_solver.py
Description: 验证码文字点选识别模块 - 根据提示文字识别验证码图片中的文字位置

Copyright (c) 2026 by lzlj, All Rights Reserved. 
'''
import base64
import io
import re
import AntiCAP
from PIL import Image
from pypinyin import pinyin, Style


def get_pinyin_str(text: str) -> str:
    try:
        py_list = pinyin(text, style=Style.NORMAL)
        return ''.join([py[0] for py in py_list])
    except:
        return ''


def get_pinyin(char: str) -> str:
    try:
        return pinyin(char, style=Style.NORMAL)[0][0]
    except:
        return None


class CaptchaClickSolver:
    """
    验证码文字点选识别器
    
    用于识别验证码图片中的文字位置，并根据提示文字顺序返回点击坐标
    
    Example:
        solver = CaptchaClickSolver()
        result = solver.solve("captcha.jpg", "请依次点击：保，按，尺")
        # result: [{'char': '保', 'center': [172, 124], 'box': [...]}, ...]
    """
    
    def __init__(self, show_banner: bool = False):
        """
        初始化识别器
        
        Args:
            show_banner: 是否显示 AntiCAP banner
        """
        self.show_banner = show_banner
        self._handler = None
    
    @property
    def handler(self):
        if self._handler is None:
            self._handler = AntiCAP.Handler(show_banner=self.show_banner)
        return self._handler
    
    def _extract_target_chars(self, prompt_text: str) -> list:
        if '：' in prompt_text:
            chars = re.findall(r'[\u4e00-\u9fff]', prompt_text.split('：')[1])
        elif ':' in prompt_text:
            chars = re.findall(r'[\u4e00-\u9fff]', prompt_text.split(':')[1])
        else:
            chars = re.findall(r'[\u4e00-\u9fff]', prompt_text)
        
        if not chars:
            chars = list(prompt_text.replace('，', ',').replace('、', ',').replace(' ', '').replace(',', ''))
            chars = [c for c in chars if c.strip()]
        
        return chars
    
    def _recognize_text_regions(self, img_base64: str) -> list:
        text_regions = self.handler.Detection_Text(img_base64=img_base64)
        
        image_data = base64.b64decode(img_base64)
        pil_image = Image.open(io.BytesIO(image_data))
        
        img_width, img_height = pil_image.size
        
        recognized_texts = []
        for region in text_regions:
            box = region['box']
            x1, y1, x2, y2 = map(int, box)
            
            cropped = pil_image.crop((x1, y1, x2, y2))
            
            buffer = io.BytesIO()
            cropped.save(buffer, format='PNG')
            crop_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            recognized_text = self.handler.OCR(img_base64=crop_base64)
            
            recognized_texts.append({
                'text': recognized_text,
                'pinyin': get_pinyin_str(recognized_text),
                'box': box,
                'center': [(x1 + x2) // 2, (y1 + y2) // 2],
                'img_size': [img_width, img_height]
            })
        
        return recognized_texts
    
    def _match_chars(self, chars_to_find: list, recognized_texts: list) -> list:
        result = []
        used_indices = set()
        unmatched_chars = []
        
        img_size = recognized_texts[0]['img_size'] if recognized_texts else [672, 480]
        
        # 第一轮：精确匹配
        for target_char in chars_to_find:
            found = False
            
            for idx, item in enumerate(recognized_texts):
                if idx in used_indices:
                    continue
                
                if target_char == item['text']:
                    result.append({
                        'char': target_char,
                        'recognized': item['text'],
                        'box': item['box'],
                        'center': item['center'],
                        'img_size': item.get('img_size', img_size),
                        'match_type': 'exact'
                    })
                    used_indices.add(idx)
                    found = True
                    break
            
            if not found:
                unmatched_chars.append(target_char)
        
        # 第二轮：拼音模糊匹配（只对未匹配的字符）
        still_unmatched = []
        for target_char in unmatched_chars:
            found = False
            target_pinyin = get_pinyin(target_char)
            
            for idx, item in enumerate(recognized_texts):
                if idx in used_indices:
                    continue
                
                if target_pinyin and target_pinyin == item['pinyin']:
                    result.append({
                        'char': target_char,
                        'recognized': item['text'],
                        'box': item['box'],
                        'center': item['center'],
                        'img_size': item.get('img_size', img_size),
                        'match_type': 'pinyin'
                    })
                    used_indices.add(idx)
                    found = True
                    break
            
            if not found:
                still_unmatched.append(target_char)
        
        # 第三轮：智能匹配（剩余未匹配数量等于剩余识别结果数量时，直接关联）
        remaining_indices = [i for i in range(len(recognized_texts)) if i not in used_indices]
        
        if len(still_unmatched) == len(remaining_indices) and len(still_unmatched) > 0:
            for i, target_char in enumerate(still_unmatched):
                idx = remaining_indices[i]
                item = recognized_texts[idx]
                result.append({
                    'char': target_char,
                    'recognized': item['text'],
                    'box': item['box'],
                    'center': item['center'],
                    'img_size': item.get('img_size', img_size),
                    'match_type': 'smart'
                })
                used_indices.add(idx)
            still_unmatched = []
        
        # 处理最终未匹配的字符
        for target_char in still_unmatched:
            result.append({
                'char': target_char,
                'recognized': None,
                'box': None,
                'center': None,
                'img_size': img_size,
                'match_type': 'none'
            })
        
        # 按原始顺序排列结果
        final_result = []
        for target_char in chars_to_find:
            for item in result:
                if item['char'] == target_char and item not in final_result:
                    final_result.append(item)
                    break
        
        return final_result
    
    def solve(self, captcha_path: str, prompt_text: str) -> list:
        """
        识别验证码图片中的文字位置
        
        Args:
            captcha_path: 验证码图片路径
            prompt_text: 提示文字，如 "请依次点击：保，按，尺" 或 "保，按，尺"
        
        Returns:
            list: 按顺序排列的点击坐标列表
            每个元素格式: {'char': 目标文字, 'recognized': 识别到的文字, 'box': [x1,y1,x2,y2], 'center': [cx,cy]}
            如果未找到，box 和 center 为 None
        """
        with open(captcha_path, "rb") as img_file:
            img_base64 = base64.b64encode(img_file.read()).decode('utf-8')
        
        chars_to_find = self._extract_target_chars(prompt_text)
        if not chars_to_find:
            return []
        
        recognized_texts = self._recognize_text_regions(img_base64)
        
        return self._match_chars(chars_to_find, recognized_texts)
    
    def solve_from_base64(self, img_base64: str, prompt_text: str) -> list:
        """
        从 base64 编码识别验证码图片中的文字位置
        
        Args:
            img_base64: 验证码图片的 base64 编码
            prompt_text: 提示文字
        
        Returns:
            list: 按顺序排列的点击坐标列表
        """
        chars_to_find = self._extract_target_chars(prompt_text)
        if not chars_to_find:
            return []
        
        recognized_texts = self._recognize_text_regions(img_base64)
        
        return self._match_chars(chars_to_find, recognized_texts)
    
    def get_click_centers(self, captcha_path: str, prompt_text: str) -> list:
        """
        获取点击坐标列表（简化接口）
        
        Args:
            captcha_path: 验证码图片路径
            prompt_text: 提示文字
        
        Returns:
            list: 点击坐标列表 [[x1,y1], [x2,y2], ...]
        """
        result = self.solve(captcha_path, prompt_text)
        return [item['center'] for item in result if item['center'] is not None]


def solve_captcha_click(captcha_path: str, prompt_text: str, show_banner: bool = False) -> list:
    """
    快捷函数：识别验证码文字点选
    
    Args:
        captcha_path: 验证码图片路径
        prompt_text: 提示文字，如 "请依次点击：保，按，尺"
        show_banner: 是否显示 AntiCAP banner
    
    Returns:
        list: 按顺序排列的点击坐标列表
    """
    solver = CaptchaClickSolver(show_banner=show_banner)
    return solver.solve(captcha_path, prompt_text)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) >= 3:
        captcha_path = sys.argv[1]
        prompt_text = sys.argv[2]
    else:
        captcha_path = "captcha.jpg"
        prompt_text = "请依次点击：班，部，骋"
    
    solver = CaptchaClickSolver(show_banner=True)
    result = solver.solve(captcha_path, prompt_text)
    
    print("\n" + "="*50)
    print("点击顺序结果:")
    print("="*50)
    for i, item in enumerate(result, 1):
        if item['center']:
            recognized_info = f" (识别为: '{item['recognized']}')" if item['recognized'] != item['char'] else ""
            print(f"{i}. 文字 '{item['char']}'{recognized_info} -> 点击坐标: {item['center']}, 区域: {item['box']}")
        else:
            print(f"{i}. 文字 '{item['char']}' -> 未找到")
    
    centers = solver.get_click_centers(captcha_path, prompt_text)
    print(f"\n点击坐标列表: {centers}")
