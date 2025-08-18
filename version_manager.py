#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版本管理器 - 用于记录XLog解码器的版本变更
"""

import json
import os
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
                    version = "1.0.0"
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
    
    def generate_changelog(self) -> str:
        """生成变更日志"""
        changelog = "# XLog解码器 变更日志\n\n"
        
        for record in reversed(self.history):
            changelog += f"## 版本 {record['version']} - {record['build_date']}\n\n"
            for change in record['changes']:
                changelog += f"- {change}\n"
            changelog += "\n"
        
        return changelog

if __name__ == "__main__":
    import sys
    
    vm = VersionManager()
    
    if len(sys.argv) < 2:
        print("用法:")
        print("  python version_manager.py add '修改描述1' '修改描述2' [--major|--minor|--patch]")
        print("  python version_manager.py history [数量]")
        print("  python version_manager.py current")
        print("  python version_manager.py changelog")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "add":
        changes = []
        build_type = "patch"
        
        for arg in sys.argv[2:]:
            if arg in ["--major", "--minor", "--patch"]:
                build_type = arg[2:]
            else:
                changes.append(arg)
        
        if not changes:
            print("请提供至少一个修改描述")
            sys.exit(1)
        
        version = vm.add_version(changes, build_type=build_type)
        print(f"✅ 已添加版本 {version}")
        
    elif command == "history":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        vm.print_history(limit)
        
    elif command == "current":
        print(f"当前版本: {vm.get_current_version()}")
        
    elif command == "changelog":
        changelog = vm.generate_changelog()
        with open("CHANGELOG.md", "w", encoding="utf-8") as f:
            f.write(changelog)
        print("✅ 变更日志已生成到 CHANGELOG.md")
        
    else:
        print(f"未知命令: {command}")
        sys.exit(1)