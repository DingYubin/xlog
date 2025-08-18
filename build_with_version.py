#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动化打包脚本 - 集成版本管理
"""

import os
import sys
import subprocess
import argparse
import json
from datetime import datetime
from typing import Dict, List, Optional

class VersionManager:
    def __init__(self, version_file: str = "version_history.json"):
        self.version_file = version_file
        self.history = self._load_history()
    
    def _load_history(self) -> List[Dict]:
        """加载版本历史"""
        if os.path.exists(self.version_file):
            try:
                with open(self.version_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return []
        return []
    
    def _save_history(self):
        """保存版本历史"""
        with open(self.version_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def get_next_version(self) -> str:
        """获取下一个版本号"""
        if not self.history:
            return "1.0.0"
        
        last_version = self.history[-1]['version']
        major, minor, patch = map(int, last_version.split('.'))
        
        # 默认增加patch版本
        patch += 1
        return f"{major}.{minor}.{patch}"
    
    def add_version(self, changes: List[str], version: Optional[str] = None, build_type: str = "patch") -> str:
        """添加新版本记录"""
        if version is None:
            if build_type == "major":
                if self.history:
                    last_version = self.history[-1]['version']
                    major, _, _ = map(int, last_version.split('.'))
                    version = f"{major + 1}.0.0"
                else:
                    version = "1.0.0"
            elif build_type == "minor":
                if self.history:
                    last_version = self.history[-1]['version']
                    major, minor, _ = map(int, last_version.split('.'))
                    version = f"{major}.{minor + 1}.0"
                else:
                    version = "1.1.0"
            else:  # patch
                version = self.get_next_version()
        
        version_record = {
            "version": version,
            "timestamp": datetime.now().isoformat(),
            "build_type": build_type,
            "changes": changes,
            "build_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.history.append(version_record)
        self._save_history()
        
        return version
    
    def get_current_version(self) -> str:
        """获取当前版本"""
        if self.history:
            return self.history[-1]['version']
        return "1.0.0"
    
    def print_history(self, limit: int = 10):
        """打印版本历史"""
        print("\n=== XLog解码器版本历史 ===")
        recent_history = self.history[-limit:] if limit else self.history
        
        for record in reversed(recent_history):
            print(f"\n版本: {record['version']} ({record['build_type']})")
            print(f"时间: {record['build_date']}")
            print("变更:")
            for change in record['changes']:
                print(f"  • {change}")
            print("-" * 50)

def run_command(cmd, cwd=None):
    """执行命令并返回结果"""
    print(f"🔧 执行命令: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ 命令执行失败: {result.stderr}")
            return False
        print(f"✅ 命令执行成功")
        return True
    except Exception as e:
        print(f"❌ 命令执行异常: {e}")
        return False

def update_version_in_app(version):
    """更新应用中的版本信息"""
    app_file = "xlog_decoder_app.py"
    if not os.path.exists(app_file):
        print(f"❌ 找不到应用文件: {app_file}")
        return False
    
    # 读取文件内容
    with open(app_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并更新版本信息
    if 'APP_VERSION =' in content:
        # 替换现有版本
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.strip().startswith('APP_VERSION ='):
                lines[i] = f'APP_VERSION = "{version}"'
                break
        content = '\n'.join(lines)
    else:
        # 在文件开头添加版本信息
        version_line = f'APP_VERSION = "{version}"\n\n'
        content = version_line + content
    
    # 写回文件
    with open(app_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 已更新应用版本为: {version}")
    return True

def build_app(clean=True):
    """构建应用"""
    print("\n🏗️  开始构建应用...")
    
    # 清理之前的构建
    if clean:
        print("🧹 清理之前的构建文件...")
        if not run_command("rm -rf build dist"):
            return False
    
    # 使用PyInstaller构建
    cmd = "pyinstaller --clean --noconfirm XLog解码器.spec"
    if not run_command(cmd):
        return False
    
    print("✅ 应用构建完成")
    return True

def main():
    parser = argparse.ArgumentParser(description='XLog解码器自动化打包工具')
    parser.add_argument('changes', nargs='+', help='版本变更描述')
    parser.add_argument('--major', action='store_true', help='主版本更新')
    parser.add_argument('--minor', action='store_true', help='次版本更新')
    parser.add_argument('--patch', action='store_true', help='补丁版本更新（默认）')
    parser.add_argument('--version', type=str, help='指定版本号')
    parser.add_argument('--no-clean', action='store_true', help='不清理之前的构建')
    parser.add_argument('--dry-run', action='store_true', help='仅显示将要执行的操作，不实际执行')
    
    args = parser.parse_args()
    
    # 确定构建类型
    build_type = "patch"  # 默认
    if args.major:
        build_type = "major"
    elif args.minor:
        build_type = "minor"
    
    # 初始化版本管理器
    vm = VersionManager()
    
    print("\n=== XLog解码器自动化打包工具 ===")
    print(f"当前版本: {vm.get_current_version()}")
    print(f"构建类型: {build_type}")
    print(f"变更描述: {', '.join(args.changes)}")
    
    if args.dry_run:
        print("\n🔍 预览模式 - 将要执行的操作:")
        if args.version:
            new_version = args.version
        else:
            if build_type == "major":
                if vm.history:
                    last_version = vm.history[-1]['version']
                    major, _, _ = map(int, last_version.split('.'))
                    new_version = f"{major + 1}.0.0"
                else:
                    new_version = "1.0.0"
            elif build_type == "minor":
                if vm.history:
                    last_version = vm.history[-1]['version']
                    major, minor, _ = map(int, last_version.split('.'))
                    new_version = f"{major}.{minor + 1}.0"
                else:
                    new_version = "1.1.0"
            else:  # patch
                new_version = vm.get_next_version()
        
        print(f"1. 更新版本号到: {new_version}")
        print(f"2. 更新应用文件中的版本信息")
        print(f"3. 构建应用 (clean={not args.no_clean})")
        print(f"4. 记录版本变更")
        return
    
    # 添加版本记录
    new_version = vm.add_version(args.changes, version=args.version, build_type=build_type)
    print(f"\n📝 已记录新版本: {new_version}")
    
    # 更新应用中的版本信息
    if not update_version_in_app(new_version):
        print("❌ 更新应用版本失败")
        return 1
    
    # 构建应用
    if not build_app(clean=not args.no_clean):
        print("❌ 应用构建失败")
        return 1
    
    # 显示构建结果
    print(f"\n🎉 构建完成！")
    print(f"版本: {new_version}")
    print(f"构建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"应用路径: ./dist/XLog解码器.app")
    
    # 显示最近的版本历史
    print("\n📋 最近版本历史:")
    vm.print_history(limit=3)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())