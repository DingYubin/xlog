# PyInstaller 打包指南

## 🚀 概述

本指南介绍如何使用 PyInstaller 将 XLog 解码器 Python 应用打包成 macOS .app 文件，并创建 DMG 安装包。

## 📋 前置要求

### 系统要求
- macOS 10.13 或更高版本
- Python 3.6 或更高版本
- 足够的磁盘空间（建议至少 2GB）

### 必需工具
- Python 3
- pip（Python 包管理器）
- Homebrew（用于安装 create-dmg）

## 🔧 安装依赖

### 1. 安装 PyInstaller
```bash
# 使用 pip 安装
python3 -m pip install pyinstaller

# 或者安装项目依赖
python3 -m pip install -r requirements.txt
```

### 2. 安装 create-dmg（用于创建 DMG）
```bash
# 使用 Homebrew 安装
brew install create-dmg

# 验证安装
create-dmg --version
```

## 🏗️ 构建方式

### 方式1：使用构建脚本（推荐）

#### 一键构建
```bash
# 给脚本添加执行权限
chmod +x build.sh

# 运行构建脚本
./build.sh
```

#### 构建脚本功能
- ✅ 自动检查 Python 环境
- ✅ 自动安装依赖
- ✅ 清理之前的构建
- ✅ 运行 PyInstaller 构建
- ✅ 创建 DMG 安装包
- ✅ 验证构建结果

### 方式2：使用 Python 脚本

#### 直接运行
```bash
python3 build_with_pyinstaller.py
```

#### Python 脚本功能
- ✅ 检查依赖
- ✅ 创建 PyInstaller spec 文件
- ✅ 构建应用
- ✅ 验证应用
- ✅ 创建 DMG

### 方式3：手动构建

#### 步骤1：创建 spec 文件
```bash
# 生成基础 spec 文件
pyi-makespec xlog_decoder_app.py --onefile --windowed --icon=app_icon.icns

# 或者使用我们的预配置脚本
python3 build_with_pyinstaller.py
```

#### 步骤2：构建应用
```bash
# 使用 spec 文件构建
pyinstaller XLog解码器.spec

# 或者直接构建
pyinstaller --onefile --windowed --icon=app_icon.icns xlog_decoder_app.py
```

#### 步骤3：创建 DMG
```bash
# 使用 create-dmg 创建安装包
create-dmg \
    --volname "XLog解码器" \
    --volicon "app_icon.icns" \
    --window-pos 200 120 \
    --window-size 800 400 \
    --icon-size 100 \
    --icon "XLog解码器.app" 200 190 \
    --hide-extension "XLog解码器.app" \
    --app-drop-link 600 185 \
    --format UDZO \
    "XLog解码器_v1.1.0.dmg" \
    "dist/"
```

## 📁 构建输出

### 目录结构
```
项目根目录/
├── build/                    # 构建临时文件
├── dist/                     # 构建输出目录
│   └── XLog解码器.app/      # macOS 应用包
│       ├── Contents/
│       │   ├── Info.plist   # 应用信息
│       │   ├── MacOS/       # 可执行文件
│       │   └── Resources/   # 资源文件
│       │       └── xlog/    # XLog 相关资源
└── XLog解码器_v1.1.0.dmg    # DMG 安装包
```

### 应用包内容
- **可执行文件**: 打包后的 Python 应用
- **资源文件**: xlog 目录、图标等
- **依赖库**: Python 运行时和依赖库
- **元数据**: Info.plist、版本信息等

## ⚙️ 配置选项

### PyInstaller 主要选项

#### 基本选项
```bash
--onefile          # 打包成单个文件
--onedir           # 打包成目录（推荐）
--windowed         # 无控制台窗口
--console          # 显示控制台窗口
--icon=ICON        # 设置应用图标
--name=NAME        # 设置应用名称
```

#### 高级选项
```bash
--hidden-import=MODULE    # 添加隐藏导入
--exclude-module=MODULE   # 排除模块
--add-data=SRC;DST        # 添加数据文件
--add-binary=SRC;DST      # 添加二进制文件
--clean                   # 清理临时文件
--noconfirm              # 不询问确认
```

### 自定义 spec 文件

#### 数据文件配置
```python
datas = [
    ('xlog', 'xlog'),           # 包含整个 xlog 目录
    ('app_icon.icns', '.'),     # 应用图标
]
```

#### 隐藏导入配置
```python
hiddenimports = [
    'tkinter',
    'tkinter.ttk',
    'pathlib',
    'logging',
    # 添加其他需要的模块
]
```

#### 排除模块配置
```python
excludes = [
    'matplotlib', 'numpy', 'scipy',  # 排除大型科学计算库
    'test', 'unittest', 'doctest',   # 排除测试模块
    'email', 'http', 'urllib',       # 排除网络模块
]
```

## 🔍 故障排除

### 常见问题

#### 问题1：模块导入错误
```bash
# 解决方案：添加隐藏导入
--hidden-import=模块名

# 或者在 spec 文件中添加
hiddenimports = ['模块名']
```

#### 问题2：资源文件缺失
```bash
# 解决方案：检查数据文件配置
datas = [
    ('源路径', '目标路径'),
]

# 确保路径正确且文件存在
```

#### 问题3：应用无法启动
```bash
# 解决方案：检查控制台输出
# 使用 --console 选项查看错误信息
pyinstaller --console xlog_decoder_app.py
```

#### 问题4：文件过大
```bash
# 解决方案：优化排除模块
excludes = [
    'matplotlib', 'numpy', 'scipy', 'pandas',
    'PIL', 'cv2', 'tensorflow', 'torch'
]

# 使用 --exclude-module 选项
--exclude-module=matplotlib
```

### 调试技巧

#### 启用详细输出
```bash
# 显示详细构建信息
pyinstaller --log-level=DEBUG xlog_decoder_app.py
```

#### 检查依赖
```bash
# 分析应用的依赖关系
pyi-bindepend dist/XLog解码器.app/Contents/MacOS/XLog解码器
```

#### 验证应用包
```bash
# 检查应用包结构
ls -la dist/XLog解码器.app/Contents/

# 检查资源文件
ls -la dist/XLog解码器.app/Contents/Resources/
```

## 🚀 优化建议

### 1. 减小文件大小
- 排除不需要的模块
- 使用 `--exclude-module` 选项
- 优化 `excludes` 列表

### 2. 提高启动速度
- 使用 `--onedir` 而不是 `--onefile`
- 减少不必要的依赖
- 优化资源文件加载

### 3. 增强兼容性
- 设置合适的最低系统版本
- 测试不同 macOS 版本
- 处理架构兼容性（Intel/Apple Silicon）

### 4. 代码签名和公证
```bash
# 代码签名（需要开发者证书）
codesign --force --deep --sign "Developer ID Application" dist/XLog解码器.app

# 公证（需要 Apple ID）
xcrun altool --notarize-app --primary-bundle-id "com.xlogdecoder.app" \
    --username "your-apple-id@example.com" \
    --password "app-specific-password" \
    --file XLog解码器_v1.1.0.dmg
```

## 📚 参考资源

### 官方文档
- [PyInstaller 官方文档](https://pyinstaller.org/en/stable/)
- [PyInstaller 选项参考](https://pyinstaller.org/en/stable/usage.html)
- [PyInstaller 故障排除](https://pyinstaller.org/en/stable/when-things-go-wrong.html)

### 相关工具
- [create-dmg](https://github.com/create-dmg/create-dmg) - DMG 创建工具
- [codesign](https://developer.apple.com/library/archive/documentation/Security/Conceptual/CodeSigningGuide/Introduction/Introduction.html) - 代码签名工具

### 最佳实践
- 使用虚拟环境隔离依赖
- 定期更新 PyInstaller 版本
- 测试不同目标环境
- 保持构建脚本的可维护性

## 🎯 总结

使用 PyInstaller 打包 XLog 解码器应用的优势：

1. **简单易用** - 一键构建，自动化程度高
2. **跨平台支持** - 支持 macOS、Windows、Linux
3. **资源管理** - 自动处理依赖和资源文件
4. **性能优化** - 支持多种优化选项
5. **专业输出** - 生成标准的应用包格式

通过本指南，你可以轻松地将 Python 应用打包成专业的 macOS 应用，并创建 DMG 安装包进行分发。
