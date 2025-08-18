#!/bin/bash

# 测试userId提取逻辑
# 从zip文件名提取userLoginId
extract_user_id_from_filename() {
    local zip_file="$1"
    local filename=$(basename "$zip_file" .zip)
    
    # 尝试从文件名中提取用户ID
    # 使用更精确的正则表达式，确保提取第一个userId
    if [[ $filename =~ ([0-9a-f]{24}) ]]; then
        # 提取第一个24位十六进制字符串
        echo "${BASH_REMATCH[1]}"
    # 如果没有24位十六进制，尝试匹配其他数字格式
    elif [[ $filename =~ ([0-9a-f]+) ]]; then
        echo "${BASH_REMATCH[1]}"
    elif [[ $filename =~ ([0-9]+) ]]; then
        echo "${BASH_REMATCH[1]}"
    else
        # 如果无法提取，使用文件名作为用户ID
        echo "$filename"
    fi
}

echo "🧪 测试userId提取逻辑"
echo "================================"

# 测试用例
test_cases=(
    "logs_61b9b688763ba100016e169e_202507051512.zip"
    "61b9b688763ba100016e169e_202507051512.zip"
    "logs_61b9b688763ba100016e169e_61b9b688763ba100016e169f_202507051512.zip"
    "logs_61b9b688763ba100016e169e_abc123_202507051512.zip"
    "logs_61b9b688763ba100016e169e.zip"
    "logs_61b9b688763ba100016e169e_202507051512_extra.zip"
    "logs_61b9b688763ba100016e169e_202507051512_61b9b688763ba100016e169f.zip"
)

for test_file in "${test_cases[@]}"; do
    echo "📁 测试文件: $test_file"
    user_id=$(extract_user_id_from_filename "$test_file")
    echo "   ✅ 提取的userId: $user_id"
    echo "---"
done

echo "🎯 预期结果分析:"
echo "1. logs_61b9b688763ba100016e169e_202507051512.zip → 61b9b688763ba100016e169e"
echo "2. 61b9b688763ba100016e169e_202507051512.zip → 61b9b688763ba100016e169e"
echo "3. logs_61b9b688763ba100016e169e_61b9b688763ba100016e169f_202507051512.zip → 61b9b688763ba100016e169e (第一个)"
echo "4. logs_61b9b688763ba100016e169e_abc123_202507051512.zip → 61b9b688763ba100016e169e"
echo "5. logs_61b9b688763ba100016e169e.zip → 61b9b688763ba100016e169e"
echo "6. logs_61b9b688763ba100016e169e_202507051512_extra.zip → 61b9b688763ba100016e169e"
echo "7. logs_61b9b688763ba100016e169e_202507051512_61b9b688763ba100016e169f.zip → 61b9b688763ba100016e169e (第一个)" 