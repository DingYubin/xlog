#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
XLog解码器 macOS 应用打包脚本
使用 py2app 将 Python 应用打包成 macOS .app 文件
"""

from setuptools import setup
import os
import sys
from pathlib import Path

# 应用信息
APP_NAME = "XLog解码器"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "XLog文件解码工具"
APP_AUTHOR = "XLog Decoder Team"
APP_BUNDLE_ID = "com.xlogdecoder.app"

# 主脚本路径
MAIN_SCRIPT = "xlog_decoder_app.py"

# 需要包含的数据文件
DATA_FILES = [
    # 包含解码脚本目录
    ('xlog', ['xlog']),
]

# py2app 选项
OPTIONS = {
    'py2app': {
        'argv_emulation': False,  # 禁用命令行参数模拟（避免Carbon框架问题）
        'plist': {
            'CFBundleName': APP_NAME,
            'CFBundleDisplayName': APP_NAME,
            'CFBundleGetInfoString': f"{APP_DESCRIPTION} v{APP_VERSION}",
            'CFBundleIdentifier': APP_BUNDLE_ID,
            'CFBundleVersion': APP_VERSION,
            'CFBundleShortVersionString': APP_VERSION,
            'NSHumanReadableCopyright': f"Copyright © 2024 {APP_AUTHOR}. All rights reserved.",
            'NSHighResolutionCapable': True,
            'LSMinimumSystemVersion': '10.13',  # 提高到10.13以提高兼容性
            'CFBundleDocumentTypes': [
                {
                    'CFBundleTypeName': 'ZIP Archive',
                    'CFBundleTypeExtensions': ['zip'],
                    'CFBundleTypeRole': 'Editor',
                    'LSHandlerRank': 'Owner',
                }
            ],
            # 添加更多权限声明
            'NSAppleEventsUsageDescription': '此应用需要访问系统功能来解码XLog文件',
            'NSSystemAdministrationUsageDescription': '此应用需要系统权限来执行解码操作',
        },
        'iconfile': 'app_icon.icns',  # 应用图标
        'resources': ['xlog'],
        'includes': [
            'tkinter',
            'tkinter.ttk',
            'tkinter.filedialog',
            'tkinter.messagebox',
            'tkinter.scrolledtext',
            'threading',
            'subprocess',
            'pathlib',
            're',
            'os',
            'sys',
            'logging',
            'zipfile',
            'tempfile',
            'shutil'
        ],
        'excludes': [
            'matplotlib', 'numpy', 'scipy', 'pandas', 'PIL', 'cv2',  # 排除不需要的大型库
            'test', 'unittest', 'doctest', 'pdb', 'pydoc',  # 排除测试和调试模块
            'email', 'http', 'urllib', 'xml', 'json',  # 排除网络和解析模块
        ],
        'optimize': 2,
        'compressed': True,
        'semi_standalone': False,
        'site_packages': True,
        # 添加框架依赖
        'frameworks': [],
        # 添加库依赖
        'dylib_excludes': [],
        # 设置Python版本兼容性
        'python': 'python3',
        # 添加环境变量
        'environment': {
            'PYTHONPATH': '',
            'GUI_MODE': '1'
        }
    }
}

setup(
    app=[MAIN_SCRIPT],
    data_files=DATA_FILES,
    options=OPTIONS,
    setup_requires=['py2app'],
    name=APP_NAME,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    author=APP_AUTHOR,
)

print(f"\n🎉 {APP_NAME} v{APP_VERSION} 打包配置完成！")
print("\n📦 运行以下命令进行打包:")
print("   python3 setup.py py2app")
print("\n📁 打包后的应用将位于 dist/ 目录中")
print("\n⚠️ 注意事项:")
print("   1. 确保目标系统为macOS 10.13或更高版本")
print("   2. 应用需要访问系统权限来执行解码操作")
print("   3. 首次运行可能需要在安全设置中允许运行")