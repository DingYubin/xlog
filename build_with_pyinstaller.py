#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
XLog解码器 PyInstaller 打包脚本
使用 PyInstaller 将 Python 应用打包成 macOS .app 文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import json

# 应用信息
APP_NAME = "XLog解码器"
APP_VERSION = "1.1.0"
APP_DESCRIPTION = "XLog文件解码工具"
APP_AUTHOR = "XLog Decoder Team"
APP_BUNDLE_ID = "com.xlogdecoder.app"

# 主脚本路径
MAIN_SCRIPT = "xlog_decoder_app.py"

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

def check_dependencies():
    """检查必要的依赖"""
    print("🔍 检查依赖...")
    
    # 检查PyInstaller
    try:
        import PyInstaller
        print(f"✅ PyInstaller: {PyInstaller.__version__}")
    except ImportError:
        print("❌ 未找到PyInstaller，正在安装...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
    
    # 检查其他依赖
    required_packages = ['tkinter', 'pathlib', 'logging']
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}: 已安装")
        except ImportError:
            print(f"❌ {package}: 未安装")

def create_spec_file():
    """创建PyInstaller spec文件"""
    print("📝 创建PyInstaller spec文件...")
    
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# 数据文件
datas = [
    ('xlog', 'xlog'),  # 包含整个xlog目录
    ('app_icon.icns', '.'),  # 应用图标
]

# 隐藏导入
hiddenimports = [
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
]

# 排除的模块
excludes = [
    'matplotlib', 'numpy', 'scipy', 'pandas', 'PIL', 'cv2',
    'test', 'unittest', 'doctest', 'pdb', 'pydoc',
    'email', 'http', 'urllib', 'xml', 'json',
]

a = Analysis(
    ['{MAIN_SCRIPT}'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='{APP_NAME}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='{APP_NAME}',
)

# macOS应用包配置
app = BUNDLE(
    coll,
    name='{APP_NAME}.app',
    icon='app_icon.icns',
    bundle_identifier='{APP_BUNDLE_ID}',
    version='{APP_VERSION}',
    info_plist={{
        'CFBundleName': '{APP_NAME}',
        'CFBundleDisplayName': '{APP_NAME}',
        'CFBundleGetInfoString': '{APP_DESCRIPTION} v{APP_VERSION}',
        'CFBundleIdentifier': '{APP_BUNDLE_ID}',
        'CFBundleVersion': '{APP_VERSION}',
        'CFBundleShortVersionString': '{APP_VERSION}',
        'NSHumanReadableCopyright': 'Copyright © 2024 {APP_AUTHOR}. All rights reserved.',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.13',
        'CFBundleDocumentTypes': [
            {{
                'CFBundleTypeName': 'ZIP Archive',
                'CFBundleTypeExtensions': ['zip'],
                'CFBundleTypeRole': 'Editor',
                'LSHandlerRank': 'Owner',
            }}
        ],
        'NSAppleEventsUsageDescription': '此应用需要访问系统功能来解码XLog文件',
        'NSSystemAdministrationUsageDescription': '此应用需要系统权限来执行解码操作',
    }},
)
'''
    
    spec_file = PROJECT_ROOT / f"{APP_NAME}.spec"
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print(f"✅ spec文件已创建: {spec_file}")
    return spec_file

def build_app():
    """使用PyInstaller构建应用"""
    print("🔨 开始构建应用...")
    
    # 清理之前的构建
    build_dirs = ['build', 'dist']
    for dir_name in build_dirs:
        if os.path.exists(dir_name):
            print(f"🗑️ 清理目录: {dir_name}")
            shutil.rmtree(dir_name)
    
    # 创建spec文件
    spec_file = create_spec_file()
    
    # 运行PyInstaller
    print("🚀 运行PyInstaller...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",  # 清理临时文件
        "--noconfirm",  # 不询问确认
        spec_file.name
    ]
    
    result = subprocess.run(cmd, cwd=PROJECT_ROOT, check=True)
    
    if result.returncode == 0:
        print("✅ 应用构建成功！")
        return True
    else:
        print("❌ 应用构建失败")
        return False

def verify_app():
    """验证构建的应用"""
    print("🔍 验证应用...")
    
    app_path = PROJECT_ROOT / "dist" / f"{APP_NAME}.app"
    if not app_path.exists():
        print(f"❌ 应用不存在: {app_path}")
        return False
    
    # 检查应用结构
    required_files = [
        "Contents/Info.plist",
        "Contents/MacOS",
        "Contents/Resources"
    ]
    
    for file_path in required_files:
        full_path = app_path / file_path
        if not full_path.exists():
            print(f"❌ 缺少必要文件: {file_path}")
            return False
    
    # 检查资源文件
    resources_path = app_path / "Contents" / "Resources"
    if not (resources_path / "xlog").exists():
        print("❌ 缺少xlog资源目录")
        return False
    
    print("✅ 应用验证通过")
    return True

def create_dmg():
    """创建DMG安装包"""
    print("📦 创建DMG安装包...")
    
    # 检查create-dmg是否安装
    try:
        subprocess.run(["create-dmg", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ 未找到create-dmg，正在安装...")
        subprocess.run(["brew", "install", "create-dmg"], check=True)
    
    # 设置应用权限
    app_path = PROJECT_ROOT / "dist" / f"{APP_NAME}.app"
    print("🔐 设置应用权限...")
    
    # 设置可执行权限
    for root, dirs, files in os.walk(app_path):
        for file in files:
            if file.endswith(('.sh', '.py')):
                file_path = Path(root) / file
                os.chmod(file_path, 0o755)
    
    # 创建DMG
    dmg_name = f"{APP_NAME}_v{APP_VERSION}.dmg"
    dmg_path = PROJECT_ROOT / dmg_name
    
    # 删除已存在的DMG
    if dmg_path.exists():
        dmg_path.unlink()
    
    print("🎨 创建DMG...")
    cmd = [
        "create-dmg",
        "--volname", APP_NAME,
        "--volicon", "app_icon.icns",
        "--window-pos", "200", "120",
        "--window-size", "800", "400",
        "--icon-size", "100",
        "--icon", f"{APP_NAME}.app", "200", "190",
        "--hide-extension", f"{APP_NAME}.app",
        "--app-drop-link", "600", "185",
        "--format", "UDZO",
        str(dmg_path),
        "dist/"
    ]
    
    try:
        subprocess.run(cmd, cwd=PROJECT_ROOT, check=True)
        print(f"✅ DMG创建成功: {dmg_path}")
        
        # 验证DMG
        print("🔍 验证DMG文件...")
        subprocess.run(["hdiutil", "verify", str(dmg_path)], check=True)
        print("✅ DMG文件验证通过")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ DMG创建失败: {e}")
        return False

def main():
    """主函数"""
    print(f"🚀 开始构建 {APP_NAME} v{APP_VERSION}")
    print("=" * 50)
    
    try:
        # 检查依赖
        check_dependencies()
        
        # 构建应用
        if not build_app():
            return False
        
        # 验证应用
        if not verify_app():
            return False
        
        # 创建DMG
        if not create_dmg():
            return False
        
        print("=" * 50)
        print("🎉 构建完成！")
        print(f"📱 应用位置: dist/{APP_NAME}.app")
        print(f"📦 DMG位置: {APP_NAME}_v{APP_VERSION}.dmg")
        
        return True
        
    except Exception as e:
        print(f"❌ 构建过程中出现错误: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
