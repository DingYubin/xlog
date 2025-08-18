#!/bin/bash

# XLog解码器兼容性检查脚本
# 用于诊断在其他Mac上的兼容性问题

echo "🔍 XLog解码器兼容性检查"
echo "=========================="

# 检查系统版本
echo "📱 系统信息:"
echo "   macOS版本: $(sw_vers -productVersion)"
echo "   系统架构: $(uname -m)"
echo "   内核版本: $(uname -r)"

# 检查Python环境
echo ""
echo "🐍 Python环境:"
if command -v python3 &> /dev/null; then
    python3_version=$(python3 --version 2>&1)
    echo "   Python3: $python3_version"
    echo "   Python3路径: $(which python3)"
    
    # 检查Python模块
    echo "   检查必要模块..."
    python3 -c "import tkinter; print('   tkinter: ✅')" 2>/dev/null || echo "   tkinter: ❌"
    python3 -c "import subprocess; print('   subprocess: ✅')" 2>/dev/null || echo "   subprocess: ❌"
    python3 -c "import pathlib; print('   pathlib: ✅')" 2>/dev/null || echo "   pathlib: ❌"
else
    echo "   Python3: ❌ 未安装"
fi

# 检查系统工具
echo ""
echo "🛠️ 系统工具:"
tools=("unzip" "bash" "hdiutil" "codesign")
for tool in "${tools[@]}"; do
    if command -v "$tool" &> /dev/null; then
        echo "   $tool: ✅ $(which $tool)"
    else
        echo "   $tool: ❌ 未找到"
    fi
done

# 检查权限设置
echo ""
echo "🔐 权限检查:"
if [ -d "/Applications/XLog解码器.app" ]; then
    app_path="/Applications/XLog解码器.app"
    echo "   应用路径: $app_path"
    
    # 检查应用权限
    if [ -x "$app_path/Contents/MacOS/XLog解码器" ]; then
        echo "   主程序: ✅ 可执行"
    else
        echo "   主程序: ❌ 不可执行"
    fi
    
    # 检查资源文件权限
    if [ -d "$app_path/Contents/Resources/xlog" ]; then
        echo "   资源目录: ✅ 存在"
        
        # 检查脚本权限
        script_path="$app_path/Contents/Resources/xlog/decode/process_xlog_files.sh"
        if [ -f "$script_path" ]; then
            if [ -x "$script_path" ]; then
                echo "   处理脚本: ✅ 可执行"
            else
                echo "   处理脚本: ❌ 不可执行"
                echo "   尝试修复权限..."
                chmod +x "$script_path"
                if [ -x "$script_path" ]; then
                    echo "   权限修复: ✅ 成功"
                else
                    echo "   权限修复: ❌ 失败"
                fi
            fi
        else
            echo "   处理脚本: ❌ 不存在"
        fi
    else
        echo "   资源目录: ❌ 不存在"
    fi
else
    echo "   应用: ❌ 未安装或不在标准位置"
fi

# 检查安全设置
echo ""
echo "🛡️ 安全设置检查:"
echo "   检查Gatekeeper状态..."

# 检查应用是否被阻止
if [ -d "/Applications/XLog解码器.app" ]; then
    # 使用spctl检查应用状态
    spctl_result=$(spctl --assess --verbose "/Applications/XLog解码器.app" 2>&1)
    if echo "$spctl_result" | grep -q "accepted"; then
        echo "   Gatekeeper: ✅ 应用已被接受"
    elif echo "$spctl_result" | grep -q "rejected"; then
        echo "   Gatekeeper: ❌ 应用被拒绝"
        echo "   建议: 在'系统偏好设置 > 安全性与隐私'中允许运行"
    else
        echo "   Gatekeeper: ⚠️ 状态未知"
    fi
fi

# 检查代码签名
echo ""
echo "✍️ 代码签名检查:"
if [ -d "/Applications/XLog解码器.app" ]; then
    codesign_result=$(codesign -dv "/Applications/XLog解码器.app" 2>&1)
    if echo "$codesign_result" | grep -q "signed"; then
        echo "   代码签名: ✅ 已签名"
        echo "   签名信息:"
        echo "$codesign_result" | grep -E "(Authority|TeamIdentifier|Timestamp)" | sed 's/^/     /'
    else
        echo "   代码签名: ❌ 未签名"
        echo "   注意: 未签名的应用可能被macOS阻止运行"
    fi
fi

# 提供解决建议
echo ""
echo "💡 常见问题解决方案:"
echo "   1. 如果应用无法运行，请右键点击应用选择'打开'"
echo "   2. 在'系统偏好设置 > 安全性与隐私'中允许运行"
echo "   3. 确保系统版本不低于macOS 10.12"
echo "   4. 检查应用是否完整下载，文件大小应约为 $(du -sh "/Applications/XLog解码器.app" 2>/dev/null | cut -f1 || echo "未知")"

echo ""
echo "🔍 兼容性检查完成！"
