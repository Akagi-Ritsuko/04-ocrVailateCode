# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\captcha_automation.py'],
    pathex=[],
    binaries=[],
    datas=[('D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\AntiCAP\\AntiCAP\\AntiCAP-Models\\[AntiCAP]-CRNN_Math.onnx', 'AntiCAP/AntiCAP-Models'), ('D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\AntiCAP\\AntiCAP\\AntiCAP-Models\\[AntiCAP]-Detection_Icon-YOLO.pt', 'AntiCAP/AntiCAP-Models'), ('D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\AntiCAP\\AntiCAP\\AntiCAP-Models\\[AntiCAP]-Detection_Text-YOLO.pt', 'AntiCAP/AntiCAP-Models'), ('D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\AntiCAP\\AntiCAP\\AntiCAP-Models\\[AntiCAP]-Rotation-RotNetR.onnx', 'AntiCAP/AntiCAP-Models'), ('D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\AntiCAP\\AntiCAP\\AntiCAP-Models\\[AntiCAP]-Siamese-ResNet18.onnx', 'AntiCAP/AntiCAP-Models'), ('D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\AntiCAP\\AntiCAP\\AntiCAP-Models\\[Dddd]-CharSets.txt', 'AntiCAP/AntiCAP-Models'), ('D:\\workSpace\\program\\02-PuppeteerTools\\04-ocrVailateCode\\AntiCAP\\AntiCAP\\AntiCAP-Models\\[Dddd]-OCR.onnx', 'AntiCAP/AntiCAP-Models')],
    hiddenimports=['AntiCAP', 'AntiCAP.core', 'AntiCAP.modules.click', 'AntiCAP.modules.detection', 'AntiCAP.modules.math_solver', 'AntiCAP.modules.ocr', 'AntiCAP.modules.rotation', 'AntiCAP.modules.similarity', 'AntiCAP.modules.slider', 'AntiCAP.utils.common', 'AntiCAP.utils.exceptions', 'AntiCAP.utils.manager', 'pypinyin', 'pypinyin.style', 'requests', 'playwright', 'playwright.async_api', 'greenlet', 'cv2', 'onnxruntime', 'ultralytics', 'torch', 'torch.nn', 'torch.nn.functional', 'torchvision', 'numpy', 'scipy', 'PIL', 'PIL.Image', 'tqdm'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CaptchaAutomation',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CaptchaAutomation',
)
