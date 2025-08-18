# XLog解码器版本管理系统

## 概述

本项目现在包含了完整的版本管理系统，可以自动记录每次修改和打包的版本信息。

## 文件说明

- `version_manager.py` - 独立的版本管理器
- `build_with_version.py` - 集成版本管理的自动化打包脚本
- `version_history.json` - 版本历史记录文件（自动生成）
- `CHANGELOG.md` - 变更日志文件（可选生成）

## 使用方法

### 1. 自动化打包（推荐）

使用集成的打包脚本，一次性完成版本记录和应用打包：

```bash
# 补丁版本更新（默认）
python build_with_version.py "修复无密码ZIP文件解码问题" "优化GUI界面响应"

# 次版本更新
python build_with_version.py "添加新功能" "改进用户体验" --minor

# 主版本更新
python build_with_version.py "重大架构改进" "API变更" --major

# 指定版本号
python build_with_version.py "紧急修复" --version "1.2.3"

# 预览模式（不实际执行）
python build_with_version.py "测试变更" --dry-run

# 不清理之前的构建
python build_with_version.py "增量更新" --no-clean
```

### 2. 独立版本管理

如果只需要管理版本而不打包：

```bash
# 添加版本记录
python version_manager.py add "修复bug" "添加功能" --patch

# 查看版本历史
python version_manager.py history 5

# 查看当前版本
python version_manager.py current

# 生成变更日志
python version_manager.py changelog
```

## 版本号规则

采用语义化版本控制（Semantic Versioning）：

- **主版本号（Major）**: 不兼容的API修改
- **次版本号（Minor）**: 向下兼容的功能性新增
- **修订号（Patch）**: 向下兼容的问题修正

格式：`主版本号.次版本号.修订号`（例如：1.2.3）

## 自动化功能

### 版本记录

每次打包时自动记录：
- 版本号
- 构建时间
- 变更描述
- 构建类型（major/minor/patch）

### 应用版本更新

自动在 `xlog_decoder_app.py` 中更新 `APP_VERSION` 变量，如果不存在则自动添加。

### 构建优化

- 自动清理之前的构建文件
- 使用 PyInstaller 进行打包
- 显示构建结果和路径

## 版本历史文件格式

`version_history.json` 文件格式：

```json
[
  {
    "version": "1.0.1",
    "timestamp": "2025-01-13T11:45:00.123456",
    "build_type": "patch",
    "changes": [
      "修复无密码ZIP文件解码问题",
      "优化GUI界面响应"
    ],
    "build_date": "2025-01-13 11:45:00"
  }
]
```

## 最佳实践

1. **描述性变更记录**: 使用清晰、具体的变更描述
2. **合理的版本类型**: 根据变更影响选择合适的版本类型
3. **定期生成变更日志**: 使用 `changelog` 命令生成用户友好的变更日志
4. **预览模式**: 使用 `--dry-run` 预览将要执行的操作

## 示例工作流

```bash
# 1. 开发完成后，记录版本并打包
python build_with_version.py "修复解码器bug" "改进错误处理" --patch

# 2. 查看构建结果
ls -la dist/

# 3. 查看版本历史
python version_manager.py history 3

# 4. 生成变更日志（可选）
python version_manager.py changelog
```

## 故障排除

### 常见问题

1. **构建失败**: 检查 PyInstaller 是否正确安装
2. **版本文件损坏**: 删除 `version_history.json` 重新开始
3. **权限问题**: 确保有写入当前目录的权限

### 恢复版本历史

如果版本历史文件丢失，可以手动创建：

```json
[
  {
    "version": "1.0.0",
    "timestamp": "2025-01-13T10:00:00.000000",
    "build_type": "major",
    "changes": ["初始版本"],
    "build_date": "2025-01-13 10:00:00"
  }
]
```

## 集成到CI/CD

可以将此版本管理系统集成到持续集成流程中：

```bash
# 在CI脚本中
python build_with_version.py "自动构建" "CI/CD集成" --patch
```