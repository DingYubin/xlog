#!/bin/bash

# XLog解码器 DMG 创建脚本
# 将打包好的 .app 文件创建为 DMG 安装包

APP_NAME="XLog解码器"
APP_VERSION="1.0.0"
DMG_NAME="${APP_NAME}_v${APP_VERSION}"
APP_PATH="dist/${APP_NAME}.app"
DMG_PATH="${DMG_NAME}.dmg"

echo "📦 开始创建 DMG 安装包..."

# 检查应用是否存在
if [ ! -d "$APP_PATH" ]; then
    echo "❌ 应用文件不存在: $APP_PATH"
    echo "请先运行 python3 setup.py py2app 打包应用"
    exit 1
fi

# 检查 create-dmg 是否安装
if ! command -v create-dmg &> /dev/null; then
    echo "❌ 未找到 create-dmg 命令"
    echo "请先安装 create-dmg: brew install create-dmg"
    exit 1
fi

# 删除已存在的 DMG 文件
if [ -f "$DMG_PATH" ]; then
    echo "🗑️ 删除已存在的 DMG 文件..."
    rm "$DMG_PATH"
fi

echo "🔐 设置应用权限..."
# 设置应用权限，确保可执行
chmod +x "$APP_PATH/Contents/MacOS/"*
chmod +x "$APP_PATH/Contents/Resources/xlog/decode/"*.sh
chmod +x "$APP_PATH/Contents/Resources/xlog/decode/"*.py

echo "📱 检查应用包结构..."
# 验证应用包结构
if [ ! -f "$APP_PATH/Contents/Info.plist" ]; then
    echo "❌ 应用包结构不完整，缺少 Info.plist"
    exit 1
fi

if [ ! -d "$APP_PATH/Contents/Resources/xlog" ]; then
    echo "❌ 应用包缺少必要的资源文件"
    exit 1
fi

echo "🎨 创建 DMG 安装包..."

# 使用 create-dmg 创建 DMG，添加更多兼容性选项
create-dmg \
    --volname "$APP_NAME" \
    --volicon "app_icon.icns" \
    --window-pos 200 120 \
    --window-size 800 400 \
    --icon-size 100 \
    --icon "${APP_NAME}.app" 200 190 \
    --hide-extension "${APP_NAME}.app" \
    --app-drop-link 600 185 \
    --format UDZO \
    --code-sign-identity "Developer ID Application" \
    --notarize \
    "$DMG_PATH" \
    "dist/"

# 如果代码签名失败，尝试创建未签名的DMG
if [ ! -f "$DMG_PATH" ]; then
    echo "⚠️ 代码签名失败，创建未签名的DMG..."
    create-dmg \
        --volname "$APP_NAME" \
        --volicon "app_icon.icns" \
        --window-pos 200 120 \
        --window-size 800 400 \
        --icon-size 100 \
        --icon "${APP_NAME}.app" 200 190 \
        --hide-extension "${APP_NAME}.app" \
        --app-drop-link 600 185 \
        --format UDZO \
        "$DMG_PATH" \
        "dist/"
fi

if [ -f "$DMG_PATH" ]; then
    echo "✅ DMG 创建成功: $DMG_PATH"
    echo "📁 文件大小: $(du -h "$DMG_PATH" | cut -f1)"
    
    # 验证DMG文件
    echo "🔍 验证DMG文件..."
    if hdiutil verify "$DMG_PATH" &>/dev/null; then
        echo "✅ DMG文件验证通过"
    else
        echo "⚠️ DMG文件验证失败，但文件已创建"
    fi
    
    echo "🎉 安装包创建完成！"
    
    # 显示文件信息
    echo ""
    echo "📋 文件信息:"
    echo "   应用名称: $APP_NAME"
    echo "   版本号: $APP_VERSION"
    echo "   DMG文件: $DMG_PATH"
    echo "   应用路径: $APP_PATH"
    echo "   最低系统要求: macOS 10.12+"
    
    # 显示兼容性提示
    echo ""
    echo "⚠️ 兼容性提示:"
    echo "   1. 目标Mac需要macOS 10.12或更高版本"
    echo "   2. 首次运行可能需要在'系统偏好设置 > 安全性与隐私'中允许运行"
    echo "   3. 如果遇到权限问题，请右键点击应用选择'打开'"
    
    # 询问是否打开 Finder
    echo ""
    read -p "是否在 Finder 中显示 DMG 文件? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        open -R "$DMG_PATH"
    fi
else
    echo "❌ DMG 创建失败"
    exit 1
fi