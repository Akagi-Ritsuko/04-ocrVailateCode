import jsbeautifier
import re
import os

def deobfuscate_js(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        code = f.read()
    
    options = jsbeautifier.default_options()
    options.indent_size = 2
    options.space_in_empty_paren = True
    
    beautified = jsbeautifier.beautify(code, options)
    
    def decode_hex_strings(match):
        hex_str = match.group(1)
        try:
            decoded = bytes.fromhex(hex_str).decode('utf-8')
            return f'"{decoded}"'
        except:
            return match.group(0)
    
    beautified = re.sub(r'0x([0-9a-fA-F]+)', lambda m: str(int(m.group(0), 16)), beautified)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(beautified)
    
    print(f"反混淆完成: {output_file}")
    print(f"原文件大小: {len(code)} 字符")
    print(f"新文件大小: {len(beautified)} 字符")

if __name__ == "__main__":
    input_path = r"d:\workSpace\program\02-PuppeteerTools\04-ocrVailateCode\bigmodal.js"
    output_path = r"d:\workSpace\program\02-PuppeteerTools\04-ocrVailateCode\bigmodal_deobfuscated.js"
    
    deobfuscate_js(input_path, output_path)
