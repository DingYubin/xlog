# XLog解码器 DMG 兼容性说明

## 概述

本文档说明如何解决 XLog解码器 在其他 Mac 电脑上使用 DMG 安装包时可能遇到的问题。

## 系统要求

- **最低系统版本**: macOS 10.13 (High Sierra)
- **推荐系统版本**: macOS 11.0 (Big Sur) 或更高
- **架构支持**: Intel (x86_64) 和 Apple Silicon (arm64)

## 常见问题及解决方案

### 1. 应用无法运行 - "无法验证开发者"

**问题描述**: 双击应用时提示"无法验证开发者"或"来自未识别的开发者"

**解决方案**:
1. 右键点击应用图标
2. 选择"打开"
3. 在弹出的对话框中点击"打开"
4. 应用将正常运行

**永久解决**:
1. 打开"系统偏好设置" > "安全性与隐私"
2. 在"通用"标签页中，点击"仍要打开"
3. 应用将被添加到允许列表

### 2. 权限被拒绝

**问题描述**: 运行时提示权限不足或无法访问文件

**解决方案**:
1. 确保应用有执行权限
2. 在"系统偏好设置" > "安全性与隐私"中允许应用运行
3. 如果问题持续，运行兼容性检查脚本

### 3. 依赖缺失

**问题描述**: 提示缺少 Python 模块或系统工具

**解决方案**:
1. 确保系统已安装 Python 3.7+
2. 运行兼容性检查脚本诊断问题
3. 手动安装缺失的依赖

## 安装步骤

### 方法一：标准安装
1. 下载 DMG 文件
2. 双击挂载 DMG
3. 将应用拖拽到 Applications 文件夹
4. 从 Applications 文件夹启动应用

### 方法二：绕过安全限制
1. 下载 DMG 文件
2. 双击挂载 DMG
3. 右键点击应用，选择"打开"
4. 在安全提示中点击"打开"
5. 将应用拖拽到 Applications 文件夹

## 故障排除

### 运行兼容性检查
```bash
# 给脚本添加执行权限
chmod +x compatibility_check.sh

# 运行检查
./compatibility_check.sh
```

### 手动权限修复
```bash
# 修复应用权限
sudo chmod +x "/Applications/XLog解码器.app/Contents/MacOS/"*
sudo chmod +x "/Applications/XLog解码器.app/Contents/Resources/xlog/decode/"*.sh
sudo chmod +x "/Applications/XLog解码器.app/Contents/Resources/xlog/decode/"*.py

# 修复文件所有者
sudo chown -R $(whoami) "/Applications/XLog解码器.app"
```

### 检查系统日志
```bash
# 查看系统日志中的错误信息
log show --predicate 'process == "XLog解码器"' --last 1h
```

## 高级配置

### 禁用 Gatekeeper (不推荐)
```bash
# 临时禁用 Gatekeeper
sudo spctl --master-disable

# 重新启用 Gatekeeper
sudo spctl --master-enable
```

### 添加应用例外
```bash
# 将应用添加到 Gatekeeper 例外列表
sudo spctl --add "/Applications/XLog解码器.app"
```

## 联系支持

如果遇到无法解决的问题：

1. 运行兼容性检查脚本并保存输出
2. 记录错误信息和系统版本
3. 联系技术支持团队

## 更新日志

- **v1.0.0**: 初始版本，支持 macOS 10.13+
- **v1.1.0**: 改进权限处理和错误提示

---

**注意**: 本应用需要访问系统功能来解码 XLog 文件，请确保在安全设置中允许运行。
