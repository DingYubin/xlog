#!/bin/bash

# XLog解码器图标创建脚本
# 将SVG图标转换为macOS .icns格式

echo "🎨 开始创建应用图标..."

# 检查是否安装了 rsvg-convert
if ! command -v rsvg-convert &> /dev/null; then
    echo "⚠️ rsvg-convert 未安装，尝试安装..."
    if command -v brew &> /dev/null; then
        brew install librsvg
    else
        echo "❌ 请先安装 Homebrew，然后运行: brew install librsvg"
        exit 1
    fi
fi

# 创建图标集目录
ICON_SET="app_icon.iconset"
rm -rf "$ICON_SET"
mkdir "$ICON_SET"

echo "📐 生成不同尺寸的图标..."

# 生成各种尺寸的PNG图标
rsvg-convert -w 16 -h 16 app_icon.svg -o "$ICON_SET/icon_16x16.png"
rsvg-convert -w 32 -h 32 app_icon.svg -o "$ICON_SET/icon_16x16@2x.png"
rsvg-convert -w 32 -h 32 app_icon.svg -o "$ICON_SET/icon_32x32.png"
rsvg-convert -w 64 -h 64 app_icon.svg -o "$ICON_SET/icon_32x32@2x.png"
rsvg-convert -w 128 -h 128 app_icon.svg -o "$ICON_SET/icon_128x128.png"
rsvg-convert -w 256 -h 256 app_icon.svg -o "$ICON_SET/icon_128x128@2x.png"
rsvg-convert -w 256 -h 256 app_icon.svg -o "$ICON_SET/icon_256x256.png"
rsvg-convert -w 512 -h 512 app_icon.svg -o "$ICON_SET/icon_256x256@2x.png"
rsvg-convert -w 512 -h 512 app_icon.svg -o "$ICON_SET/icon_512x512.png"
rsvg-convert -w 1024 -h 1024 app_icon.svg -o "$ICON_SET/icon_512x512@2x.png"

echo "🔧 转换为 .icns 格式..."

# 使用 iconutil 创建 .icns 文件
iconutil -c icns "$ICON_SET" -o app_icon.icns

if [ -f "app_icon.icns" ]; then
    echo "✅ 图标创建成功: app_icon.icns"
    # 清理临时文件
    rm -rf "$ICON_SET"
else
    echo "❌ 图标创建失败"
    exit 1
fi

echo "🎉 图标创建完成！"