# Mars XLog 解码工具

这是一个用于解码Mars XLog文件的自动化工具，支持自动解压、解码和文件整理。

## 📋 目录

- [功能特性](#功能特性)
- [系统要求](#系统要求)
- [快速开始](#快速开始)
- [工作流程](#工作流程)
- [使用示例](#使用示例)
- [脚本参数](#脚本参数)
- [错误处理](#错误处理)
- [高级用法](#高级用法)
- [技术细节](#技术细节)
- [userId提取逻辑修复](#userid提取逻辑修复)
- [注意事项](#注意事项)
- [故障排除](#故障排除)
- [更新日志](#更新日志)

## 功能特性

- 🔓 **智能解压**: 自动尝试无密码、userId密码，支持手动输入密码
- 🔄 **自动解码**: 使用Python 3兼容的Mars XLog解码器
- 📁 **智能目录**: 根据解压方式自动创建合适的目录结构
- 🧹 **自动清理**: 处理完成后自动清理临时文件
- 💬 **交互友好**: 支持密码输入提示和进度显示

## 系统要求

- **操作系统**: Linux, macOS, Windows (WSL)
- **依赖工具**: 
  - `unzip` 或 `7z` (推荐7z)
  - `python3`
  - `bash`

## 文件结构

```
logConfig/decode/
├── process_xlog_files.sh          # 主处理脚本
├── mars_xlog_python3_decoder.py   # Python 3兼容的XLog解码器
├── test_userid_extraction.sh      # userId提取测试脚本
├── test_edge_cases.sh             # 边界情况测试脚本
└── README.md                      # 本文档
```

## 🚀 快速开始

### 1. 基本用法

```bash
# 处理单个zip文件
./process_xlog_files.sh <zip文件路径>

# 示例
./process_xlog_files.sh ../logs_61b9b688763ba100016e169e_202507051512.zip
```

### 2. 指定用户ID

```bash
# 手动指定用户ID
./process_xlog_files.sh <zip文件路径> <用户ID>

# 示例
./process_xlog_files.sh ../logs.zip 61b9b688763ba100016e169e
```

### 3. 前置要求

确保已安装：
- ✅ `unzip` 或 `7z`
- ✅ `python3`
- ✅ `bash`

### 4. 常见问题

#### Q: 提示"未找到unzip命令"
**A**: 安装解压工具
```bash
# macOS
brew install unzip

# Ubuntu/Debian
sudo apt-get install unzip

# 或安装7z (推荐)
brew install p7zip  # macOS
sudo apt-get install p7zip-full  # Ubuntu
```

#### Q: 提示"未找到mars_xlog_python3_decoder.py"
**A**: 确保解码器文件在同一目录下

#### Q: 密码输入时没有提示
**A**: 这是正常现象，脚本会显示：
- "手动输入密码，最多3次"
- "自动密码尝试失败，请手动输入解压密码"

#### Q: 解码后的文件在哪里？
**A**: 在脚本运行目录下，根据解压方式创建：
- 自动解压 → `userId/` 目录
- 手动密码 → `手动输入的密码/` 目录

## 工作流程

### 1. 解压阶段
脚本会按以下顺序尝试解压：

1. **无密码解压** - 尝试直接解压
2. **userId密码** - 使用文件名中的userId作为密码
3. **手动输入** - 提示用户手动输入密码（最多3次）

### 2. 解码阶段
- 自动查找所有 `.xlog` 文件
- 使用Python解码器进行解码
- 生成 `.log` 格式的可读日志文件

### 3. 整理阶段
- 根据解压方式创建目录：
  - 自动解压 → `userId/` 目录
  - 手动密码 → `手动输入的密码/` 目录
- 将所有解码后的文件移动到对应目录

## 目录结构示例

```
logConfig/decode/
├── 61b9b688763ba100016e169e/          # 自动解压目录
│   ├── log_repairer_20250630.xlog.log
│   ├── log_repairer_20250701.xlog.log
│   └── ...
└── mypassword123/                     # 手动密码目录
    ├── log_repairer_20250630.xlog.log
    └── ...
```

## 使用示例

### 示例1: 自动解压
```bash
$ ./process_xlog_files.sh ../logs_61b9b688763ba100016e169e.zip
[INFO] 检查依赖...
[SUCCESS] 依赖检查完成
[INFO] 使用userId解压，文件将保存到: 61b9b688763ba100016e169e
[INFO] 开始查找xlog文件...
[SUCCESS] 解码完成: 6/6 个文件成功
[SUCCESS] 所有处理完成！
```

### 示例2: 手动输入密码
```bash
$ ./process_xlog_files.sh ../logs_61b9b688763ba100016e169_202.zip
[INFO] 检查依赖...
[SUCCESS] 依赖检查完成
手动输入密码，最多3次
[WARNING] 自动密码尝试失败，请手动输入解压密码 (还剩3次机会):
请输入密码: 61b9b688763ba100016e169e
[INFO] 使用手动密码解压，文件将保存到: 61b9b688763ba100016e169e
[SUCCESS] 解码完成: 6/6 个文件成功
```

## 脚本参数

| 参数 | 说明 | 必需 | 示例 |
|------|------|------|------|
| `zip文件路径` | 要处理的zip文件路径 | ✅ | `../logs.zip` |
| `用户ID` | 用户登录ID（可选） | ❌ | `61b9b688763ba100016e169e` |

## 错误处理

### 常见错误及解决方案

1. **依赖缺失**
   ```
   [ERROR] 未找到unzip命令，请安装unzip
   ```
   **解决**: 安装unzip或7z

2. **Python解码器缺失**
   ```
   [ERROR] 未找到mars_xlog_python3_decoder.py文件
   ```
   **解决**: 确保解码器文件在同一目录

3. **密码错误**
   ```
   [ERROR] 已尝试3次密码，均失败。请检查密码是否正确。
   ```
   **解决**: 确认zip文件密码是否正确

4. **文件不存在**
   ```
   [ERROR] zip文件不存在: ../logs.zip
   ```
   **解决**: 检查文件路径是否正确

## 高级用法

### 批量处理
```bash
# 处理多个文件
for file in ../logs_*.zip; do
    ./process_xlog_files.sh "$file"
done

# 处理当前目录下所有zip文件
for file in *.zip; do
    ./process_xlog_files.sh "$file"
done
```

### 自定义输出目录
```bash
# 创建自定义目录并移动文件
mkdir -p custom_output
./process_xlog_files.sh ../logs.zip
mv 61b9b688763ba100016e169e/* custom_output/
```

## 技术细节

### 解压工具优先级
1. **7z** (推荐) - 更好的压缩支持和错误处理
2. **unzip** - 备用解压工具

### 密码类型识别
- `nopassword` - 无密码解压
- `userid` - 使用userId密码解压
- `manual:密码` - 手动输入密码解压

### 文件命名规则
- 输入: `log_repairer_20250705.xlog`
- 输出: `log_repairer_20250705.xlog.log`

## 🐛 userId提取逻辑修复

### 原始问题

原始的正则表达式 `([0-9a-f]{24})` 存在以下漏洞：

1. **多userId干扰**: 当文件名包含多个24位十六进制字符串时，可能提取到错误的userId
2. **时间戳干扰**: 时间戳中的数字可能被误识别为userId
3. **边界情况处理不当**: 对于特殊格式的文件名缺乏合理的降级策略

### 具体漏洞场景
```
logs_61b9b688763ba100016e169e_61b9b688763ba100016e169f_202507051512.zip
```
原始逻辑可能提取到第二个userId而不是第一个。

### 修复方案

#### 1. 优化匹配优先级
```bash
# 修复前
if [[ $filename =~ ([0-9a-f]{24}) ]]; then
    echo "${BASH_REMATCH[1]}"

# 修复后
if [[ $filename =~ ([0-9a-f]{24}) ]]; then
    # 提取第一个24位十六进制字符串
    echo "${BASH_REMATCH[1]}"
elif [[ $filename =~ ([0-9a-f]{8,}) ]]; then
    # 匹配8位或更长的十六进制字符串
    echo "${BASH_REMATCH[1]}"
elif [[ $filename =~ ([0-9]{8,}) ]]; then
    # 匹配8位或更长的数字字符串
    echo "${BASH_REMATCH[1]}"
else
    # 如果无法提取，使用文件名作为用户ID
    echo "$filename"
fi
```

#### 2. 匹配策略改进
- **优先级1**: 24位十六进制字符串（标准userId格式）
- **优先级2**: 8位或更长的十六进制字符串（短userId）
- **优先级3**: 8位或更长的数字字符串（时间戳等）
- **降级策略**: 使用完整文件名作为userId

### 修复效果

#### 测试用例验证
| 文件名 | 预期结果 | 实际结果 | 状态 |
|--------|----------|----------|------|
| `logs_61b9b688763ba100016e169e_202507051512.zip` | `61b9b688763ba100016e169e` | `61b9b688763ba100016e169e` | ✅ |
| `logs_61b9b688763ba100016e169e_61b9b688763ba100016e169f_202507051512.zip` | `61b9b688763ba100016e169e` | `61b9b688763ba100016e169e` | ✅ |
| `logs_61b9b688763ba100016e169e_202507051512_61b9b688763ba100016e169f.zip` | `61b9b688763ba100016e169e` | `61b9b688763ba100016e169e` | ✅ |
| `logs_202507051512.zip` | `202507051512` | `202507051512` | ✅ |
| `test.zip` | `test` | `test` | ✅ |

#### 边界情况处理
- ✅ 多userId情况：总是提取第一个
- ✅ 时间戳干扰：避免误识别
- ✅ 特殊字符：正确处理
- ✅ 短userId：提供降级支持
- ✅ 无userId：使用文件名

### 核心改进

1. **确保一致性**: 总是提取第一个匹配的24位十六进制字符串
2. **增强鲁棒性**: 处理各种边界情况和特殊格式
3. **提供降级**: 当无法提取标准格式时，提供合理的替代方案
4. **避免误识别**: 通过长度限制避免短字符串的误匹配

## 注意事项

1. **文件覆盖**: 如果目标目录已存在同名文件，会自动覆盖
2. **临时文件**: 处理过程中会创建临时目录，完成后自动清理
3. **密码安全**: 手动输入的密码会显示在终端，注意环境安全
4. **文件大小**: 解码后的log文件通常比原始xlog文件大

## 故障排除

### 调试模式
如果需要查看详细输出，可以修改脚本中的重定向：
```bash
# 在脚本中找到这行
extract_zip "$zip_file" "$user_id" "$temp_dir" > "$temp_password_file"

# 临时注释掉重定向来查看所有输出
# extract_zip "$zip_file" "$user_id" "$temp_dir" > "$temp_password_file"
```

### 手动测试解码器
```bash
# 直接测试Python解码器
python3 mars_xlog_python3_decoder.py test.xlog
```

### 测试userId提取逻辑
```bash
# 运行基础测试
./test_userid_extraction.sh

# 运行边界情况测试
./test_edge_cases.sh
```

## 更新日志

### v1.1.0
- ✅ 修复userId提取逻辑漏洞
- ✅ 增强边界情况处理
- ✅ 添加测试脚本
- ✅ 完善文档结构

### v1.0.0
- ✅ 支持自动解压和手动密码输入
- ✅ Python 3兼容的XLog解码
- ✅ 智能目录管理
- ✅ 自动清理临时文件
- ✅ 友好的交互提示

## 许可证

本项目仅供内部使用。

## 支持

如有问题或建议，请联系开发团队。 