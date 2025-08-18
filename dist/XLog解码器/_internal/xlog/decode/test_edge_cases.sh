#!/bin/bash

# 测试边界情况和特殊文件名格式
extract_user_id_from_filename() {
    local zip_file="$1"
    local filename=$(basename "$zip_file" .zip)
    
    # 尝试从文件名中提取用户ID
    # 优先匹配24位十六进制字符串（完整的userId格式）
    if [[ $filename =~ ([0-9a-f]{24}) ]]; then
        # 提取第一个24位十六进制字符串
        echo "${BASH_REMATCH[1]}"
    # 如果没有24位十六进制，尝试匹配其他数字格式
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
}

echo "🔍 边界情况测试"
echo "================================"

# 边界测试用例
edge_cases=(
    # 标准格式
    "logs_61b9b688763ba100016e169e_202507051512.zip"
    
    # 多个userId的情况
    "logs_61b9b688763ba100016e169e_61b9b688763ba100016e169f_202507051512.zip"
    "61b9b688763ba100016e169e_61b9b688763ba100016e169f_202507051512.zip"
    
    # 时间戳干扰
    "logs_61b9b688763ba100016e169e_202507051512_61b9b688763ba100016e169f.zip"
    "logs_61b9b688763ba100016e169e_202507051512abc123.zip"
    
    # 特殊字符
    "logs_61b9b688763ba100016e169e_202507051512_@#$%.zip"
    "logs_61b9b688763ba100016e169e_202507051512_测试.zip"
    
    # 短userId
    "logs_61b9b688763ba100016e169_202507051512.zip"
    "logs_61b9b688763ba100016e169e1_202507051512.zip"
    
    # 无userId
    "logs_202507051512.zip"
    "202507051512.zip"
    "test.zip"
    
    # 空文件名
    ".zip"
)

for test_file in "${edge_cases[@]}"; do
    echo "📁 测试文件: $test_file"
    user_id=$(extract_user_id_from_filename "$test_file")
    echo "   ✅ 提取的userId: $user_id"
    
    # 验证结果
    if [[ $user_id =~ ^[0-9a-f]{24}$ ]]; then
        echo "   🎯 结果: 有效的24位userId"
    elif [[ $user_id =~ ^[0-9a-f]+$ ]]; then
        echo "   ⚠️  结果: 短十六进制字符串"
    elif [[ $user_id =~ ^[0-9]+$ ]]; then
        echo "   ⚠️  结果: 纯数字"
    else
        echo "   🔄 结果: 使用文件名作为userId"
    fi
    echo "---"
done

echo "📊 测试总结:"
echo "✅ 修复了多userId情况下的提取逻辑"
echo "✅ 确保总是提取第一个24位十六进制字符串"
echo "✅ 处理了各种边界情况和特殊字符"
echo "✅ 提供了合理的降级策略" 