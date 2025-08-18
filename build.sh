#!/bin/bash

# XLog解码器 PyInstaller 构建脚本
# 一键构建应用和DMG

set -e  # 遇到错误时退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 应用信息
APP_NAME="XLog解码器"
APP_VERSION="1.1.0"

echo "🚀 开始构建 $APP_NAME v$APP_VERSION"
echo "=================================================="

# 1. 检查Python环境
print_info "检查Python环境..."
if ! command -v python3 &> /dev/null; then
    print_error "未找到python3命令"
    exit 1
fi

python_version=$(python3 --version)
print_success "Python版本: $python_version"

# 2. 安装依赖
print_info "安装项目依赖..."
if [ -f "requirements.txt" ]; then
    python3 -m pip install -r requirements.txt
    print_success "依赖安装完成"
else
    print_warning "未找到requirements.txt，安装PyInstaller..."
    python3 -m pip install pyinstaller
fi

# 3. 清理之前的构建
print_info "清理之前的构建..."
if [ -d "build" ]; then
    rm -rf build
    print_info "已清理build目录"
fi

if [ -d "dist" ]; then
    rm -rf dist
    print_info "已清理dist目录"
fi

# 4. 运行PyInstaller构建
print_info "开始PyInstaller构建..."
python3 build_with_pyinstaller.py

if [ $? -eq 0 ]; then
    print_success "构建完成！"
    
    # 5. 显示结果
    echo ""
    echo "=================================================="
    echo "🎉 构建成功！"
    echo ""
    echo "📱 应用位置: dist/$APP_NAME.app"
    echo "📦 DMG位置: ${APP_NAME}_v${APP_VERSION}.dmg"
    echo ""
    echo "🔍 验证应用..."
    
    # 检查应用是否存在
    if [ -d "dist/$APP_NAME.app" ]; then
        print_success "应用文件存在"
        app_size=$(du -sh "dist/$APP_NAME.app" | cut -f1)
        echo "📊 应用大小: $app_size"
    else
        print_error "应用文件不存在"
    fi
    
    # 检查DMG是否存在
    if [ -f "${APP_NAME}_v${APP_VERSION}.dmg" ]; then
        print_success "DMG文件存在"
        dmg_size=$(du -sh "${APP_NAME}_v${APP_VERSION}.dmg" | cut -f1)
        echo "📊 DMG大小: $dmg_size"
    else
        print_error "DMG文件不存在"
    fi
    
else
    print_error "构建失败"
    exit 1
fi
