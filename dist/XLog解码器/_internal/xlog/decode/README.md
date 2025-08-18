# XLog文件处理脚本使用说明

## 功能概述
这个脚本用于自动解压zip文件并解码其中的xlog文件。

## 使用方法

### 基本用法
```bash
./process_xlog_files.sh <zip文件路径> [userLoginId]
```

### 自动模式（推荐）
```bash
./process_xlog_files.sh <zip文件路径> [userLoginId] --auto
```

## 参数说明
- `zip文件路径`: 要处理的zip文件路径（必需）
- `userLoginId`: 用户登录ID（可选，如果不提供则从zip文件名推断）
- `--auto`: 启用自动模式，跳过交互式密码输入

## 自动模式特性
使用`--auto`参数时，脚本会：
1. 自动尝试无密码解压
2. 自动尝试使用userId作为密码
3. 自动尝试使用环境变量`XLOG_PASSWORD`作为密码
4. 自动尝试常见密码格式（如123456、password等）
5. 跳过所有交互式密码输入

## 环境变量
- `XLOG_PASSWORD`: 设置解压密码，避免手动输入

## 示例

### 示例1：基本使用
```bash
./process_xlog_files.sh logs.zip
```

### 示例2：指定用户ID
```bash
./process_xlog_files.sh logs.zip 12345
```

### 示例3：自动模式
```bash
./process_xlog_files.sh logs.zip 12345 --auto
```

### 示例4：设置环境变量密码
```bash
export XLOG_PASSWORD="your_password"
./process_xlog_files.sh logs.zip --auto
```

## 注意事项
1. 确保zip文件存在且可读
2. 需要安装unzip或7z工具
3. 需要安装Python 3
4. 需要`mars_xlog_python3_decoder.py`在同一目录下
5. 自动模式下如果所有密码尝试均失败，脚本会直接退出

## 故障排除
如果自动模式失败，可以：
1. 手动运行脚本（不使用--auto参数）
2. 设置`XLOG_PASSWORD`环境变量
3. 检查zip文件是否损坏
4. 确认密码是否正确 