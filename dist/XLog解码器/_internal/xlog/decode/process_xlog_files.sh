#!/bin/bash

# Mars XLog 文件处理脚本
# 功能：解压zip文件，解码xlog文件，整理到指定目录

set -e  # 遇到错误时退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 显示使用说明
show_usage() {
    echo "用法: $0 <zip文件路径> [userLoginId] [--auto]"
    echo ""
    echo "参数:"
    echo "  zip文件路径   要处理的zip文件路径"
    echo "  userLoginId   用户登录ID（可选，如果不提供则从zip文件名推断）"
    echo "  --auto        自动模式，跳过交互式密码输入"
    echo ""
    echo "示例:"
    echo "  $0 logs.zip"
    echo "  $0 logs.zip 12345"
    echo "  $0 logs.zip 12345 --auto"
    echo ""
    echo "注意:"
    echo "  - zip文件密码必须是: userLoginId"
    echo "  - 需要安装unzip和Python 3"
    echo "  - 需要mars_xlog_python3_decoder.py在同一目录下"
    echo "  - 使用--auto参数时，如果自动解压失败会直接退出"
}

# 检查依赖
check_dependencies() {
    print_info "检查依赖..."
    
    if ! command -v unzip &> /dev/null; then
        print_error "未找到unzip命令，请安装unzip"
        exit 1
    fi
    
    if ! command -v python3 &> /dev/null; then
        print_error "未找到python3命令，请安装Python 3"
        exit 1
    fi
    
    if [ ! -f "mars_xlog_python3_decoder.py" ]; then
        print_error "未找到mars_xlog_python3_decoder.py文件"
        exit 1
    fi
    
    print_success "依赖检查完成"
}

# 从zip文件名提取userLoginId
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

# 解压zip文件
extract_zip() {
    local zip_file="$1"
    local userid_pwd="$2"
    local extract_dir="$3"
    
    print_info "解压zip文件: $zip_file"
    print_info "解压位置: $(pwd)/$extract_dir"
    
    mkdir -p "$extract_dir"
    
    # 返回使用的密码类型，用于确定最终目录名
    local password_type=""

    # 优先使用7z
    if command -v 7z &> /dev/null; then
        print_info "优先使用7z解压..."
        
        # 1. 优先尝试无密码解压
        print_info "[7z] 尝试无密码解压..."
        if 7z x "$zip_file" -o"$extract_dir" -y > /dev/null 2>&1; then
            print_success "7z无密码解压成功"
            password_type="nopassword"
            echo "$password_type" >&2
            return 0
        fi
        print_info "无密码解压失败，需要使用userId解压"
        
        # 2. 尝试使用文件命名中的userId作为密码
        print_info "[7z] 尝试userId作为密码: $userid_pwd"
        if 7z x "$zip_file" -o"$extract_dir" -p"$userid_pwd" -y > /dev/null 2>&1; then
            print_success "7z用userId解压成功"
            password_type="userid"
            echo "$password_type" >&2
            return 0
        fi
        print_info "userId解压失败，需要手动输入密码"
        
        # 3. 手动输入密码，最多3次
        # 检查是否有环境变量提供的密码
        if [ -n "$XLOG_PASSWORD" ]; then
            print_info "使用环境变量提供的密码..." >&2
            if 7z x "$zip_file" -o"$extract_dir" -p"$XLOG_PASSWORD" -y > /dev/null 2>&1; then
                print_success "7z用环境变量密码解压成功" >&2
                password_type="manual:$XLOG_PASSWORD"
                echo "$password_type" >&2
                return 0
            else
                print_warning "环境变量密码解压失败" >&2
            fi
        fi
        
        # 检查是否在自动模式下运行
        if [ "$GUI_MODE" = "1" ]; then
            print_warning "自动模式下跳过交互式密码输入，尝试使用常见密码格式" >&2
            
            # 尝试一些常见的密码格式
            local common_passwords=("123456" "password" "admin" "root" "123123" "000000")
            for common_pwd in "${common_passwords[@]}"; do
                print_info "尝试常见密码: $common_pwd" >&2
                if 7z x "$zip_file" -o"$extract_dir" -p"$common_pwd" -y > /dev/null 2>&1; then
                    print_success "7z用常见密码解压成功: $common_pwd" >&2
                    password_type="common:$common_pwd"
                    echo "$password_type"
                    return 0
                fi
            done
            
            print_error "自动模式下所有密码尝试均失败，请手动运行脚本或设置XLOG_PASSWORD环境变量" >&2
            return 1
        fi
        
        echo "手动输入密码，最多3次" >&2
        local attempt=1
        while [ $attempt -le 3 ]; do
            local remaining=$((3 - attempt + 1))
            print_warning "自动密码尝试失败，请手动输入解压密码 (还剩${remaining}次机会):" >&2
            echo -n "请输入密码: " >&2
            read manual_password
            echo ""  # 换行
            
            if [ -n "$manual_password" ]; then
                print_info "[7z] 尝试手动输入密码..." >&2
                if 7z x "$zip_file" -o"$extract_dir" -p"$manual_password" -y > /dev/null 2>&1; then
                    print_success "7z用手动密码解压成功" >&2
                    password_type="manual:$manual_password"
                    echo "$password_type"
                    return 0
                else
                    print_error "密码错误，请重试" >&2
                    ((attempt++))
                fi
            else
                print_error "密码不能为空，请重试" >&2
                ((attempt++))
            fi
        done
        
        print_error "已尝试3次密码，均失败。请检查密码是否正确。"
        rm -rf "$extract_dir"
        exit 1
    fi

    # 回退到unzip
    print_info "7z不可用，尝试unzip..."
    
    # 1. 优先尝试无密码解压
    print_info "[unzip] 尝试无密码解压..."
    if unzip "$zip_file" -d "$extract_dir" > /dev/null 2>&1; then
        print_success "unzip无密码解压成功"
        password_type="nopassword"
        echo "$password_type" >&2
        return 0
    fi
    print_info "无密码解压失败，需要使用userId解压"
    
    # 2. 尝试使用文件命名中的userId作为密码
    print_info "[unzip] 尝试userId作为密码: $userid_pwd"
    if unzip -P "$userid_pwd" "$zip_file" -d "$extract_dir" > /dev/null 2>&1; then
        print_success "unzip用userId解压成功"
        password_type="userid"
        echo "$password_type" >&2
        return 0
    fi
    print_info "userId解压失败，需要手动输入密码"
    
    # 3. 手动输入密码，最多3次
    # 检查是否有环境变量提供的密码
    if [ -n "$XLOG_PASSWORD" ]; then
        print_info "使用环境变量提供的密码..." >&2
        if unzip -P "$XLOG_PASSWORD" "$zip_file" -d "$extract_dir" > /dev/null 2>&1; then
            print_success "unzip用环境变量密码解压成功" >&2
            password_type="manual:$XLOG_PASSWORD"
            echo "$password_type" >&2
            return 0
        else
            print_warning "环境变量密码解压失败" >&2
        fi
    fi
    
    # 检查是否在自动模式下运行
    if [ "$GUI_MODE" = "1" ]; then
        print_warning "自动模式下跳过交互式密码输入，尝试使用常见密码格式" >&2
        
        # 尝试一些常见的密码格式
        local common_passwords=("123456" "password" "admin" "root" "123123" "000000")
        for common_pwd in "${common_passwords[@]}"; do
            print_info "尝试常见密码: $common_pwd" >&2
            if unzip -P "$common_pwd" "$zip_file" -d "$extract_dir" > /dev/null 2>&1; then
                print_success "unzip用常见密码解压成功: $common_pwd" >&2
                password_type="common:$common_pwd"
                echo "$password_type"
                return 0
            fi
        done
        
        print_error "自动模式下所有密码尝试均失败，请手动运行脚本或设置XLOG_PASSWORD环境变量" >&2
        return 1
    fi
    
    echo "手动输入密码，最多3次" >&2
    local attempt=1
    while [ $attempt -le 3 ]; do
        local remaining=$((3 - attempt + 1))
        print_info "自动密码尝试失败，请手动输入解压密码 (还剩${remaining}次机会):" >&2
        echo -n "请输入密码: " >&2
        read manual_password
        echo ""  # 换行
        
        if [ -n "$manual_password" ]; then
            print_info "[unzip] 尝试手动输入密码..." >&2
            if unzip -P "$manual_password" "$zip_file" -d "$extract_dir" > /dev/null 2>&1; then
                print_success "unzip用手动密码解压成功" >&2
                password_type="manual:$manual_password"
                echo "$password_type"
                return 0
            else
                print_error "密码错误，请重试" >&2
                ((attempt++))
            fi
        else
            print_error "密码不能为空，请重试" >&2
            ((attempt++))
        fi
    done
    
    print_error "已尝试3次密码，均失败。请检查密码是否正确。"
    rm -rf "$extract_dir"
    exit 1
}

# 查找xlog文件
find_xlog_files() {
    local search_dir="$1"
    local xlog_files=()
    
    print_info "查找xlog文件..."
    
    # 递归查找所有.xlog文件
    # 使用更兼容的方法来查找xlog文件
    while IFS= read -r file; do
        if [[ -n "$file" ]]; then
            xlog_files+=("$file")
        fi
    done < <(find "$search_dir" -name "*.xlog" -type f)
    
    if [ ${#xlog_files[@]} -eq 0 ]; then
        print_warning "未找到任何xlog文件"
        return 1
    fi
    
    print_success "找到 ${#xlog_files[@]} 个xlog文件"
    for file in "${xlog_files[@]}"; do
        print_info "  - $file"
    done
    
    # 只返回文件路径，不包含任何状态信息
    for file in "${xlog_files[@]}"; do
        echo "$file"
    done
}



# 清理临时文件
cleanup() {
    local temp_dir="$1"
    
    print_info "清理临时文件..."
    
    if [ -d "$temp_dir" ]; then
        rm -rf "$temp_dir"
        print_success "临时文件清理完成"
    fi
}

# 主函数
main() {
    # 检查参数
    if [ $# -lt 1 ]; then
        print_error "缺少必要参数"
        show_usage
        exit 1
    fi
    
    local zip_file="$1"
    local user_id="$2"
    local auto_mode="0"
    
    # 检查是否有--auto参数
    if [ "$1" = "--auto" ] || [ "$2" = "--auto" ] || [ "$3" = "--auto" ]; then
        auto_mode="1"
        print_info "启用自动模式，跳过交互式密码输入"
    fi
    
    # 过滤掉--auto参数
    local args=()
    for arg in "$@"; do
        if [ "$arg" != "--auto" ]; then
            args+=("$arg")
        fi
    done
    
    # 重新赋值参数
    zip_file="${args[0]}"
    user_id="${args[1]}"
    
    # 检查zip文件是否存在
    if [ ! -f "$zip_file" ]; then
        print_error "zip文件不存在: $zip_file"
        exit 1
    fi
    
    # 如果没有提供userLoginId，从文件名推断
    if [ -z "$user_id" ]; then
        user_id=$(extract_user_id_from_filename "$zip_file")
        # print_info "从文件名推断userLoginId: $user_id"
    fi
    
    # 检查依赖
    check_dependencies
    
    # 创建临时目录
    local temp_dir="temp_extract_$$"
    
    # 执行处理流程，解压到临时目录
    # 使用临时文件来捕获密码类型，同时让提示信息直接显示
    local temp_password_file
    temp_password_file=$(mktemp)
    
    # 执行解压，密码类型输出到临时文件，其他信息直接显示
    # 注意：手动输入密码的提示会直接输出到终端
    # 传递自动模式标志
    GUI_MODE="$auto_mode" extract_zip "$zip_file" "$user_id" "$temp_dir" > "$temp_password_file"
    
    # 读取密码类型
    local password_type
    password_type=$(cat "$temp_password_file" | tail -1)
    rm -f "$temp_password_file"

    # 获取zip文件所在目录
    local zip_dir
    zip_dir=$(dirname "$zip_file")

    # 根据解压结果确定最终目录名
    local final_dir_name
    if [[ "$password_type" == "userid" ]]; then
        final_dir_name="$user_id"
        print_info "使用userId解压，文件将保存到: $zip_dir/$final_dir_name"
    elif [[ "$password_type" == "nopassword" ]]; then
        final_dir_name="$user_id"
        print_info "无密码解压，文件将保存到: $zip_dir/$final_dir_name"
    elif [[ "$password_type" == manual:* ]]; then
        final_dir_name="${password_type#manual:}"
        print_info "使用手动密码解压，文件将保存到: $zip_dir/$final_dir_name"
    elif [[ "$password_type" == common:* ]]; then
        final_dir_name="$user_id"
        print_info "使用常见密码解压，文件将保存到: $zip_dir/$final_dir_name"
    else
        final_dir_name="$user_id"
        print_info "默认使用userId作为目录: $zip_dir/$final_dir_name"
    fi

    # 创建最终目录（在zip文件所在目录下）
    local final_dir="$zip_dir/$final_dir_name"
    mkdir -p "$final_dir"
    
    # 查找xlog文件
    print_info "开始查找xlog文件..."
    local xlog_files
    if xlog_files=$(find_xlog_files "$temp_dir"); then
        print_info "找到xlog文件，开始转换为数组..."
        # 将输出转换为数组（更可靠的方法）
        local xlog_array=()
        while IFS= read -r line; do
            if [[ -n "$line" ]]; then
                xlog_array+=("$line")
            fi
        done <<< "$xlog_files"
        print_info "数组转换完成，共 ${#xlog_array[@]} 个文件"
        
        print_info "开始解码xlog文件..."
        
        # 解码xlog文件并直接移动到用户目录
        local success_count=0
        local total_count=${#xlog_array[@]}
        local current=0
        
        print_info "准备解码 $total_count 个文件..."
        
        for xlog_file in "${xlog_array[@]}"; do
            ((current++))
            print_info "处理第 $current 个文件: $xlog_file"
            
            # 检查文件是否存在且是有效的xlog文件
            if [[ -f "$xlog_file" && "$xlog_file" == *.xlog ]]; then
                print_info "[$current/$total_count] 解码文件: $(basename "$xlog_file")"
                
                # 使用临时文件捕获Python脚本的输出，避免颜色代码干扰
                local temp_output
                temp_output=$(mktemp)
                
                print_info "执行解码命令: python3 mars_xlog_python3_decoder.py \"$xlog_file\""
                
                if python3 mars_xlog_python3_decoder.py "$xlog_file" > "$temp_output" 2>&1; then
                    print_success "解码成功: $(basename "$xlog_file")"
                    
                    # 移动解码后的log文件到最终目录
                    local log_file="$xlog_file.log"
                    print_info "检查解码后的log文件: $log_file"
                    
                    if [ -f "$log_file" ]; then
                        local filename=$(basename "$log_file")
                        local target_path="$final_dir/$filename"
                        
                        print_info "移动文件到: $target_path"
                        
                        # 如果目标文件已存在，直接覆盖
                        if [ -f "$target_path" ]; then
                            print_info "覆盖已存在的文件: $filename"
                        fi
                        
                        mv "$log_file" "$target_path"
                        print_info "移动文件: $filename -> $final_dir/"
                    else
                        print_warning "解码后的log文件不存在: $log_file"
                    fi
                    
                    ((success_count++))
                else
                    print_error "解码失败: $(basename "$xlog_file")"
                    # 显示错误信息但不包含颜色代码
                    if [[ -s "$temp_output" ]]; then
                        print_info "错误详情: $(tail -1 "$temp_output" | sed 's/\x1b\[[0-9;]*m//g')"
                    fi
                fi
                
                rm -f "$temp_output"
            else
                print_warning "[$current/$total_count] 跳过无效文件: $(basename "$xlog_file")"
            fi
        done
        
        print_success "解码完成: $success_count/$total_count 个文件成功"
    else
        print_warning "没有找到xlog文件，跳过解码步骤"
    fi
    
    # 清理临时文件
    cleanup "$temp_dir"
    
    print_success "所有处理完成！"
    print_info "解码后的log文件位于: $final_dir/ 目录"
}

# 执行主函数
main "$@"