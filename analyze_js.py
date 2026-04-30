import re
import base64

def decode_rc4_base64(encoded_str, key):
    try:
        decoded_bytes = base64.b64decode(encoded_str)
        S = list(range(256))
        j = 0
        for i in range(256):
            j = (j + S[i] + ord(key[i % len(key)])) % 256
            S[i], S[j] = S[j], S[i]
        
        i = j = 0
        result = []
        for byte in decoded_bytes:
            i = (i + 1) % 256
            j = (j + S[i]) % 256
            S[i], S[j] = S[j], S[i]
            result.append(byte ^ S[(S[i] + S[j]) % 256])
        
        return bytes(result).decode('utf-8', errors='ignore')
    except:
        return None

def analyze_js_structure(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("=" * 60)
    print("JavaScript 反混淆分析报告")
    print("=" * 60)
    
    print("\n【脚本信息】")
    name_match = re.search(r'@name\s+(.+)', content)
    version_match = re.search(r'@version\s+(.+)', content)
    desc_match = re.search(r'@description\s+(.+)', content)
    author_match = re.search(r'@author\s+(.+)', content)
    
    if name_match:
        print(f"  名称: {name_match.group(1).strip()}")
    if version_match:
        print(f"  版本: {version_match.group(1).strip()}")
    if desc_match:
        print(f"  描述: {desc_match.group(1).strip()}")
    if author_match:
        print(f"  作者: {author_match.group(1).strip()}")
    
    print("\n【匹配网址】")
    matches = re.findall(r'@match\s+(.+)', content)
    for m in matches:
        print(f"  - {m.strip()}")
    
    print("\n【代码统计】")
    print(f"  总字符数: {len(content)}")
    print(f"  总行数: {content.count(chr(10)) + 1}")
    
    function_count = len(re.findall(r'function\s+\w+', content))
    print(f"  函数数量: {function_count}")
    
    print("\n【混淆特征】")
    hex_count = len(re.findall(r'0x[0-9a-fA-F]+', content))
    print(f"  十六进制数字: {hex_count} 个")
    
    obf_vars = len(re.findall(r'_\d{4,}', content))
    print(f"  混淆变量名: {obf_vars} 个")
    
    print("\n【主要功能推测】")
    keywords = {
        '验证码': ['captcha', '验证', 'click', '点选'],
        '请求': ['fetch', 'xhr', 'ajax', 'request', 'XMLHttpRequest'],
        '定时器': ['setTimeout', 'setInterval', '定时'],
        'DOM操作': ['querySelector', 'getElement', 'click()', 'dispatchEvent'],
        '存储': ['localStorage', 'sessionStorage', 'cookie'],
    }
    
    for category, words in keywords.items():
        found = []
        for word in words:
            if word.lower() in content.lower():
                found.append(word)
        if found:
            print(f"  {category}: {', '.join(found)}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    analyze_js_structure(r"d:\workSpace\program\02-PuppeteerTools\04-ocrVailateCode\bigmodal_deobfuscated.js")
