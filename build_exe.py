# -*- coding: utf-8 -*-
"""
验证码自动化工具 - EXE打包脚本
使用 PyInstaller 将项目打包成可执行文件
"""
import PyInstaller.__main__
import os
import shutil

project_dir = os.path.dirname(os.path.abspath(__file__))

AntiCAP_dir = os.path.join(project_dir, "AntiCAP", "AntiCAP")
models_dir = os.path.join(AntiCAP_dir, "AntiCAP-Models")

datas = [
    (os.path.join(models_dir, "[AntiCAP]-CRNN_Math.onnx"), "AntiCAP/AntiCAP-Models"),
    (os.path.join(models_dir, "[AntiCAP]-Detection_Icon-YOLO.pt"), "AntiCAP/AntiCAP-Models"),
    (os.path.join(models_dir, "[AntiCAP]-Detection_Text-YOLO.pt"), "AntiCAP/AntiCAP-Models"),
    (os.path.join(models_dir, "[AntiCAP]-Rotation-RotNetR.onnx"), "AntiCAP/AntiCAP-Models"),
    (os.path.join(models_dir, "[AntiCAP]-Siamese-ResNet18.onnx"), "AntiCAP/AntiCAP-Models"),
    (os.path.join(models_dir, "[Dddd]-CharSets.txt"), "AntiCAP/AntiCAP-Models"),
    (os.path.join(models_dir, "[Dddd]-OCR.onnx"), "AntiCAP/AntiCAP-Models"),
]

hidden_imports = [
    "AntiCAP",
    "AntiCAP.core",
    "AntiCAP.modules.click",
    "AntiCAP.modules.detection",
    "AntiCAP.modules.math_solver",
    "AntiCAP.modules.ocr",
    "AntiCAP.modules.rotation",
    "AntiCAP.modules.similarity",
    "AntiCAP.modules.slider",
    "AntiCAP.utils.common",
    "AntiCAP.utils.exceptions",
    "AntiCAP.utils.manager",
    "pypinyin",
    "pypinyin.style",
    "requests",
    "playwright",
    "playwright.async_api",
    "greenlet",
    "cv2",
    "onnxruntime",
    "ultralytics",
    "torch",
    "torch.nn",
    "torch.nn.functional",
    "torchvision",
    "numpy",
    "numpy.fft",
    "scipy",
    "scipy.optimize",
    "scipy.linalg",
    "scipy._lib",
    "scipy._lib.array_api_compat",
    "scipy._lib.array_api_compat.numpy",
    "scipy._lib.array_api_compat.numpy.fft",
    "PIL",
    "PIL.Image",
    "tqdm",
]

excludes = [
]

args = [
    os.path.join(project_dir, "captcha_automation.py"),
    "--name=CaptchaAutomation",
    "--onedir",
    "--console",
    "--clean",
    "--noconfirm",
]

for src, dst in datas:
    args.append(f"--add-data={src}{os.pathsep}{dst}")

for module in hidden_imports:
    args.append(f"--hidden-import={module}")

for module in excludes:
    args.append(f"--exclude-module={module}")

print("=" * 60)
print("开始打包验证码自动化工具...")
print("=" * 60)
print(f"项目目录: {project_dir}")
print(f"模型目录: {models_dir}")
print("注意: 使用目录模式打包，启动更快")
print("=" * 60)

PyInstaller.__main__.run(args)

dist_dir = os.path.join(project_dir, "dist", "CaptchaAutomation")
exe_path = os.path.join(dist_dir, "CaptchaAutomation.exe")

if os.path.exists(exe_path):
    print("\n" + "=" * 60)
    print("✓ 打包成功!")
    print(f"EXE 文件位置: {exe_path}")
    print(f"程序目录: {dist_dir}")
    print("=" * 60)
else:
    print("\n" + "=" * 60)
    print("✗ 打包失败，请检查错误信息")
    print("=" * 60)
