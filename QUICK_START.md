# XLog解码器版本管理 - 快速开始

## 🚀 一键打包（推荐）

```bash
# 修复bug后打包
python build_with_version.py "修复解码器问题" "优化界面响应"

# 添加新功能后打包
python build_with_version.py "添加新解码算法" "支持更多文件格式" --minor

# 重大更新后打包
python build_with_version.py "重构核心架构" "API重大变更" --major
```

## 📋 版本管理命令

```bash
# 查看当前版本
python version_manager.py current

# 查看版本历史
python version_manager.py history 5

# 手动添加版本记录
python version_manager.py add "修复bug" "添加功能" --patch

# 生成变更日志
python version_manager.py changelog
```

## 🔍 预览模式

在实际执行前预览操作：

```bash
python build_with_version.py "测试变更" --dry-run
```

## 📊 当前状态

- **当前版本**: 1.1.1
- **最新变更**: 
  - 添加版本管理系统
  - 集成自动化打包脚本
  - 创建版本历史记录
  - 测试补丁修复
  - 优化性能

## 🎯 版本类型说明

- `--patch` (默认): 修复bug、小改进 (1.1.1 → 1.1.2)
- `--minor`: 新功能、向下兼容 (1.1.1 → 1.2.0)
- `--major`: 重大变更、不兼容 (1.1.1 → 2.0.0)

## 📁 生成的文件

- `version_history.json` - 版本历史记录
- `dist/XLog解码器.app` - 打包后的应用
- `CHANGELOG.md` - 变更日志（可选生成）

## ⚡ 常用工作流

1. **开发完成** → 运行测试
2. **测试通过** → `python build_with_version.py "描述变更" [--minor/--major]`
3. **查看结果** → `python version_manager.py history 3`
4. **分发应用** → 使用 `dist/XLog解码器.app`

---

💡 **提示**: 每次打包都会自动更新应用中的版本号，并记录完整的变更历史。