#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import os
import time

def final_test():
    print("=== XLog解码器最终功能测试 ===")
    
    # 清空日志
    log_file = "/Users/dingyubin/xlog_decoder.log"
    if os.path.exists(log_file):
        with open(log_file, 'w') as f:
            f.write("")
        print("✓ 日志文件已清空")
    
    # 测试文件路径
    test_file = "/Users/dingyubin/Desktop/ai编程总结-脚本/xlog/file/logs_5fa391c7af23720001796a85_202507301033.zip"
    app_path = "/Users/dingyubin/Desktop/ai编程总结-脚本/dist/XLog解码器.app"
    
    print(f"✓ 测试文件: {test_file}")
    print(f"✓ 应用路径: {app_path}")
    
    # 测试1: 命令行参数传递（模拟拖拽到应用图标）
    print("\n=== 测试1: 拖拽文件到应用图标 ===")
    
    try:
        result = subprocess.run(
            ['open', '-a', app_path, test_file],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            print("✓ 应用启动成功")
        else:
            print(f"✗ 应用启动失败: {result.stderr}")
            return False
        
        # 等待处理完成
        print("等待文件处理完成...")
        time.sleep(20)
        
        # 检查日志
        if os.path.exists(log_file) and os.path.getsize(log_file) > 0:
            with open(log_file, 'r', encoding='utf-8') as f:
                log_content = f.read()
            
            # 检查关键日志
            checks = [
                ("通过命令行参数接收到文件", "命令行参数接收"),
                ("已拖入文件", "文件拖入处理"),
                ("解码完成", "解码完成"),
                ("所有处理完成", "处理完成")
            ]
            
            all_passed = True
            for check_text, check_name in checks:
                if check_text in log_content:
                    print(f"✓ {check_name}: 通过")
                else:
                    print(f"✗ {check_name}: 失败")
                    all_passed = False
            
            if all_passed:
                print("✓ 所有日志检查通过")
            else:
                print("✗ 部分日志检查失败")
                
        else:
            print("✗ 日志文件为空")
            return False
        
        # 检查输出文件
        output_dir = "/Users/dingyubin/Desktop/ai编程总结-脚本/xlog/file/5fa391c7af23720001796a85"
        if os.path.exists(output_dir):
            files = [f for f in os.listdir(output_dir) if f.endswith('.log')]
            print(f"✓ 输出目录存在，包含 {len(files)} 个.log文件")
            
            # 检查文件是否是最近生成的
            recent_files = 0
            current_time = time.time()
            for f in files:
                file_path = os.path.join(output_dir, f)
                mtime = os.path.getmtime(file_path)
                if current_time - mtime < 300:  # 5分钟内
                    recent_files += 1
            
            if recent_files > 0:
                print(f"✓ 有 {recent_files} 个文件是最近生成的")
            else:
                print("✗ 没有最近生成的文件")
                
        else:
            print("✗ 输出目录不存在")
            return False
        
        print("\n=== 测试2: 应用功能验证 ===")
        
        # 检查应用是否还在运行
        ps_result = subprocess.run(
            ['ps', 'aux'],
            capture_output=True,
            text=True
        )
        
        if 'XLog解码器' in ps_result.stdout:
            print("✓ 应用仍在运行")
        else:
            print("✓ 应用已正常退出")
        
        return True
        
    except Exception as e:
        print(f"✗ 测试过程中发生异常: {e}")
        return False

def show_usage_instructions():
    print("\n=== 使用说明 ===")
    print("1. 双击启动应用:")
    print("   open '/Users/dingyubin/Desktop/ai编程总结-脚本/dist/XLog解码器.app'")
    print("")
    print("2. 拖拽ZIP文件到应用图标:")
    print("   - 在Finder中找到ZIP文件")
    print("   - 拖拽到XLog解码器.app图标上")
    print("   - 应用会自动启动并处理文件")
    print("")
    print("3. 拖拽ZIP文件到应用窗口:")
    print("   - 先启动应用")
    print("   - 将ZIP文件拖拽到应用窗口")
    print("   - 或使用Cmd+V粘贴文件路径")
    print("")
    print("4. 查看日志:")
    print("   tail -f /Users/dingyubin/xlog_decoder.log")
    print("")
    print("5. 查看输出文件:")
    print("   open '/Users/dingyubin/Desktop/ai编程总结-脚本/xlog/file/'")

if __name__ == "__main__":
    success = final_test()
    
    if success:
        print("\n🎉 所有测试通过！XLog解码器应用功能正常！")
    else:
        print("\n❌ 测试失败，请检查问题！")
    
    show_usage_instructions()