APP_VERSION = "1.1.0"

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
XLog 解码器 macOS 应用
基于现有的 process_xlog_files.sh 脚本功能
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import subprocess
import threading
from pathlib import Path
import sys
import logging

class XLogDecoderApp:
    def __init__(self, root):
        self.root = root
        
        # 明确初始化 GUI 环境配置
        self._initialize_gui_environment()
        
        # 设置应用图标
        self._setup_app_icon()
        
        # 初始化 UI 组件
        self.setup_ui()
        self.setup_drag_drop()
        
        # 初始化资源路径
        self._initialize_resources()
        
        # 记录初始化完成
        logging.info("✅ XLogDecoderApp 初始化完成")
    
    def _initialize_resources(self):
        """初始化资源路径"""
        # 获取资源目录路径（支持PyInstaller打包）
        if getattr(sys, 'frozen', False):
            # 如果是PyInstaller打包的应用
            if sys.platform == 'darwin':  # macOS
                # 在macOS应用包中，资源在Contents/Resources目录
                bundle_dir = Path(sys.executable).parent.parent
                self.script_dir = bundle_dir / "Resources" / "xlog" / "decode"
                # 如果Resources目录不存在，尝试_MEIPASS
                if not self.script_dir.exists():
                    meipass = getattr(sys, '_MEIPASS', None)
                    if meipass:
                        self.script_dir = Path(meipass) / "xlog" / "decode"
            else:
                # 其他平台使用_MEIPASS
                meipass = getattr(sys, '_MEIPASS', None)
                if meipass:
                    self.script_dir = Path(meipass) / "xlog" / "decode"
                else:
                    self.script_dir = Path(__file__).parent / "xlog" / "decode"
        else:
            # 开发环境
            self.script_dir = Path(__file__).parent / "xlog" / "decode"
        
        # 添加调试信息
        logging.info(f"🔍 脚本目录: {self.script_dir}")
        logging.info(f"🔍 脚本目录存在: {self.script_dir.exists()}")
        if self.script_dir.exists():
            script_file = self.script_dir.parent / "decode" / "process_xlog_files.sh"
            logging.info(f"🔍 处理脚本: {script_file}")
            logging.info(f"🔍 处理脚本存在: {script_file.exists()}")
    
    def _initialize_gui_environment(self):
        """初始化 GUI 环境配置"""
        try:
            # 基本窗口设置
            self.root.title(f"XLog 解码器 v{APP_VERSION}")
            self.root.geometry("800x600")
            self.root.resizable(True, True)
            
            # macOS 特定设置
            if sys.platform == 'darwin':
                # 设置窗口最小尺寸
                self.root.minsize(600, 400)
                
                # 设置窗口居中
                self.root.update_idletasks()
                width = self.root.winfo_width()
                height = self.root.winfo_height()
                x = (self.root.winfo_screenwidth() // 2) - (width // 2)
                y = (self.root.winfo_screenheight() // 2) - (height // 2)
                self.root.geometry(f"{width}x{height}+{x}+{y}")
                
                # 设置应用行为
                self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
                
            logging.info("✅ GUI 环境配置完成")
            
        except Exception as e:
            logging.error(f"❌ GUI 环境配置失败: {e}")
            raise
    
    def _setup_app_icon(self):
        """设置应用图标"""
        try:
            # 查找图标文件
            icon_paths = [
                Path(__file__).parent / "app_icon.icns",
                Path(__file__).parent / "app_icon.png",
                Path(__file__).parent / "icon.icns",
                Path(__file__).parent / "icon.png"
            ]
            
            for icon_path in icon_paths:
                if icon_path.exists():
                    if sys.platform == 'darwin' and icon_path.suffix == '.icns':
                        # macOS 使用 .icns 格式
                        self.root.iconbitmap(str(icon_path))
                        logging.info(f"✅ 应用图标已设置: {icon_path}")
                        return
                    elif icon_path.suffix == '.png':
                        # 其他平台使用 PNG
                        try:
                            icon = tk.PhotoImage(file=str(icon_path))
                            self.root.iconphoto(True, icon)
                            logging.info(f"✅ 应用图标已设置: {icon_path}")
                            return
                        except Exception as png_error:
                            logging.warning(f"⚠️ PNG图标设置失败: {png_error}")
            
            logging.info("ℹ️ 未找到应用图标文件")
            
        except Exception as e:
            logging.warning(f"⚠️ 设置应用图标失败: {e}")
    
    def _on_closing(self):
        """处理窗口关闭事件"""
        try:
            logging.info("📱 应用正在关闭...")
            self.root.quit()
            self.root.destroy()
        except Exception as e:
            logging.error(f"❌ 关闭应用时出错: {e}")
            sys.exit(0)
        
    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="XLog 解码器", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 文件选择区域
        ttk.Label(main_frame, text="选择 ZIP 文件:").grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(main_frame, textvariable=self.file_path_var, width=50)
        file_entry.grid(row=1, column=1, sticky=tk.W+tk.E, padx=(10, 5), pady=5)
        
        browse_btn = ttk.Button(main_frame, text="浏览", command=self.browse_file)
        browse_btn.grid(row=1, column=2, padx=(5, 0), pady=5)
        
        # 用户ID输入（可选）
        ttk.Label(main_frame, text="用户ID (可选):").grid(row=2, column=0, sticky=tk.W, pady=5)
        
        self.user_id_var = tk.StringVar()
        user_id_entry = ttk.Entry(main_frame, textvariable=self.user_id_var, width=30)
        user_id_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=20)
        
        self.decode_btn = ttk.Button(button_frame, text="开始解码", command=self.start_decode)
        self.decode_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_btn = ttk.Button(button_frame, text="清空日志", command=self.clear_log)
        self.clear_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.open_folder_btn = ttk.Button(button_frame, text="打开输出文件夹", command=self.open_output_folder)
        self.open_folder_btn.pack(side=tk.LEFT)
        
        # 日志显示区域
        log_frame = ttk.LabelFrame(main_frame, text="处理日志", padding="5")
        log_frame.grid(row=4, column=0, columnspan=3, sticky=tk.W+tk.E+tk.N+tk.S, pady=(10, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=80)
        self.log_text.grid(row=0, column=0, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # 进度条
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=5, column=0, columnspan=3, sticky=tk.W+tk.E, pady=(10, 0))
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪 - 可拖拽 ZIP 文件到此窗口")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_label.grid(row=6, column=0, columnspan=3, sticky=tk.W+tk.E, pady=(5, 0))
        
    def setup_drag_drop(self):
        """设置拖拽功能"""
        # 绑定拖拽事件到整个窗口
        self.root.bind('<Button-1>', self.on_click)
        self.root.bind('<B1-Motion>', self.on_drag)
        self.root.bind('<ButtonRelease-1>', self.on_drop)
        
        # 绑定拖拽进入和离开事件
        self.root.bind('<Enter>', self.on_drag_enter)
        self.root.bind('<Leave>', self.on_drag_leave)
        
        # 为整个窗口设置拖拽目标
        self.setup_drop_target()
        
        # 保留键盘快捷键
        self.root.bind('<Command-v>', self.on_paste)
        self.root.bind('<Control-v>', self.on_paste)
        
        # 为文件输入框添加右键菜单
        self.setup_context_menu()
        
        # 添加提示信息
        self.log_message("💡 提示: 可以直接拖拽 ZIP 文件到此窗口，或使用 Cmd+V 粘贴文件路径")
        
    def setup_drop_target(self):
        """设置拖拽目标区域"""
        # 为主窗口和所有子组件启用拖拽接收
        def enable_drop(widget):
            # 绑定拖拽事件
            widget.bind('<Button-1>', self.on_click, add='+')
            widget.bind('<B1-Motion>', self.on_drag, add='+')
            widget.bind('<ButtonRelease-1>', self.on_drop, add='+')
            
            # 递归为所有子组件启用
            for child in widget.winfo_children():
                enable_drop(child)
        
        enable_drop(self.root)
        
        # 设置拖拽提示
        self.drag_active = False
        
    def on_click(self, event):
        """鼠标点击事件"""
        self.drag_start_x = event.x_root
        self.drag_start_y = event.y_root
        
    def on_drag(self, event):
        """拖拽过程中"""
        if not hasattr(self, 'drag_start_x'):
            return
            
        # 检测是否为拖拽操作（移动距离超过阈值）
        dx = abs(event.x_root - self.drag_start_x)
        dy = abs(event.y_root - self.drag_start_y)
        
        if dx > 5 or dy > 5:  # 拖拽阈值
            if not self.drag_active:
                self.drag_active = True
                self.update_status("检测到拖拽操作...")
                
    def on_drop(self, event):
        """拖拽释放事件"""
        if hasattr(self, 'drag_active') and self.drag_active:
            self.drag_active = False
            
            # 尝试获取拖拽的文件信息
            try:
                # 检查是否有文件被拖拽
                selection = self.root.selection_get(selection='PRIMARY')
                if selection and os.path.exists(selection):
                    self.handle_dropped_file(selection)
                else:
                    # 尝试从剪贴板获取
                    clipboard_content = self.root.clipboard_get()
                    if clipboard_content and os.path.exists(clipboard_content):
                        self.handle_dropped_file(clipboard_content)
                    else:
                        self.update_status("未检测到有效的文件拖拽")
            except:
                # 如果无法获取拖拽信息，提示用户使用其他方式
                self.update_status("拖拽检测失败，请使用浏览按钮或复制粘贴")
                
    def on_drag_enter(self, event):
        """拖拽进入窗口"""
        self.update_status("拖拽文件到此处释放...")
        
    def on_drag_leave(self, event):
        """拖拽离开窗口"""
        if not self.drag_active:
            self.update_status("就绪 - 可拖拽 ZIP 文件到此窗口")
            
    def handle_dropped_file(self, file_path):
        """处理拖拽的文件"""
        if file_path.lower().endswith('.zip'):
            self.file_path_var.set(file_path)
            # 尝试从文件名提取用户ID
            filename = Path(file_path).stem
            import re
            match = re.search(r'([0-9a-f]{24})', filename)
            if match:
                self.user_id_var.set(match.group(1))
            else:
                self.user_id_var.set("")
            self.log_message(f"✅ 已拖入文件: {Path(file_path).name}")
            self.update_status("文件已选择，可以开始解码")
        else:
            messagebox.showwarning("文件类型错误", "请拖入 ZIP 格式的文件")
            self.update_status("请选择 ZIP 文件")
            
    def setup_context_menu(self):
        """为文件输入框设置右键菜单"""
        try:
            # 找到文件输入框
            for widget in self.root.winfo_children():
                if isinstance(widget, ttk.Frame):
                    for child in widget.winfo_children():
                        if isinstance(child, ttk.Entry):
                            # 创建右键菜单
                            context_menu = tk.Menu(self.root, tearoff=0)
                            context_menu.add_command(label="粘贴文件路径", command=self.paste_file_path)
                            context_menu.add_separator()
                            context_menu.add_command(label="浏览文件", command=self.browse_file)
                            
                            def show_context_menu(event):
                                try:
                                    context_menu.tk_popup(event.x_root, event.y_root)
                                finally:
                                    context_menu.grab_release()
                            
                            child.bind("<Button-2>", show_context_menu)  # 右键
                            child.bind("<Control-Button-1>", show_context_menu)  # Ctrl+左键
                            break
        except:
            pass
            
    def on_paste(self, event=None):
        """处理粘贴事件"""
        try:
            # 获取剪贴板内容
            clipboard_content = self.root.clipboard_get()
            if clipboard_content:
                # 检查是否为文件路径
                if os.path.exists(clipboard_content) and clipboard_content.lower().endswith('.zip'):
                    self.file_path_var.set(clipboard_content)
                    # 尝试从文件名提取用户ID
                    filename = Path(clipboard_content).stem
                    import re
                    match = re.search(r'([0-9a-f]{24})', filename)
                    if match:
                        self.user_id_var.set(match.group(1))
                    else:
                        self.user_id_var.set("")
                    self.log_message(f"已粘贴文件: {Path(clipboard_content).name}")
                    self.update_status("文件已选择，可以开始解码")
                    return 'break'
                else:
                    self.log_message("剪贴板内容不是有效的 ZIP 文件路径")
        except tk.TclError:
            self.log_message("剪贴板为空或无法访问")
        except Exception as e:
            self.log_message(f"粘贴失败: {str(e)}")
        return 'break'
        
    def paste_file_path(self):
        """粘贴文件路径的菜单命令"""
        self.on_paste()
        
    def browse_file(self):
        """浏览并选择ZIP文件"""
        file_path = filedialog.askopenfilename(
            title="选择 XLog ZIP 文件",
            filetypes=[("ZIP 文件", "*.zip"), ("所有文件", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            # 尝试从文件名提取用户ID
            filename = Path(file_path).stem
            import re
            match = re.search(r'([0-9a-f]{24})', filename)
            if match:
                self.user_id_var.set(match.group(1))
            else:
                self.user_id_var.set("")
            self.log_message(f"✅ 已拖入文件: {Path(file_path).name}")
            self.update_status("文件已选择，可以开始解码")
        else:
            messagebox.showwarning("文件类型错误", "请拖入 ZIP 格式的文件")
            self.update_status("请选择 ZIP 文件")
            
    def log_message(self, message):
        """在日志区域添加消息"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        # 同时写入文件日志
        logging.info(message)
        
    def clear_log(self):
        """清空日志"""
        self.log_text.delete(1.0, tk.END)
        
    def update_status(self, status):
        """更新状态栏"""
        self.status_var.set(status)
        
    def start_decode(self):
        """开始解码过程"""
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showerror("错误", "请选择一个ZIP文件")
            return
            
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "选择的文件不存在")
            return
            
        # 检查脚本是否存在
        script_path = self.script_dir / "process_xlog_files.sh"
        if not script_path.exists():
            messagebox.showerror("错误", f"解码脚本不存在: {script_path}")
            return
            
        # 在新线程中执行解码
        self.decode_btn.config(state='disabled')
        self.progress.start()
        self.update_status("正在解码...")
        
        thread = threading.Thread(target=self.decode_worker, args=(file_path,))
        thread.daemon = True
        thread.start()
        
    def decode_worker(self, file_path):
        """解码工作线程"""
        try:
            self.log_message(f"开始处理文件: {file_path}")
            
            # 构建命令
            script_path = self.script_dir / "process_xlog_files.sh"
            cmd = ["bash", str(script_path), file_path]
            
            user_id = self.user_id_var.get().strip()
            if user_id:
                cmd.append(user_id)
                
            self.log_message(f"执行命令: {' '.join(cmd)}")
            
            # 切换到脚本目录
            original_cwd = os.getcwd()
            os.chdir(self.script_dir)
            
            try:
                # 准备环境变量
                env = os.environ.copy()
                
                # 设置GUI模式，避免交互式密码输入
                env['GUI_MODE'] = '1'
                
                # 不设置XLOG_PASSWORD，让脚本先尝试userId密码
                # 只有在userId密码失败时，脚本才会检查环境变量
                # 这样可以保持脚本的原有逻辑顺序
                
                # 执行脚本
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1,
                    env=env
                )
                
                # 实时显示输出
                if process.stdout:
                    for line in iter(process.stdout.readline, ''):
                        if line:
                            # 移除ANSI颜色代码
                            import re
                            clean_line = re.sub(r'\x1b\[[0-9;]*m', '', line.strip())
                            if clean_line:
                                self.root.after(0, self.log_message, clean_line)
                            
                process.wait()
                
                if process.returncode == 0:
                    self.root.after(0, self.log_message, "\n✅ 解码完成！")
                    self.root.after(0, self.update_status, "解码完成")
                    self.root.after(0, messagebox.showinfo, "成功", "XLog 文件解码完成！")
                else:
                    self.root.after(0, self.log_message, f"\n❌ 解码失败，退出代码: {process.returncode}")
                    self.root.after(0, self.update_status, "解码失败")
                    
                    # 如果是密码错误，提示用户输入密码重试
                    if process.returncode == 1:
                        self.root.after(0, self.log_message, "[DEBUG] 准备弹出密码输入对话框...")
                        self.root.after(0, self.prompt_password_retry, file_path)
                    
            finally:
                os.chdir(original_cwd)
                
        except Exception as e:
            error_msg = f"解码过程中发生错误: {str(e)}"
            self.root.after(0, self.log_message, f"\n❌ {error_msg}")
            self.root.after(0, self.update_status, "发生错误")
            self.root.after(0, messagebox.showerror, "错误", error_msg)
            
        finally:
            # 恢复UI状态
            self.root.after(0, self.progress.stop)
            self.root.after(0, lambda: self.decode_btn.config(state='normal'))
    
    def prompt_password_retry(self, file_path):
        """提示用户输入密码并重试解码"""
        from tkinter import simpledialog
        
        self.log_message("[DEBUG] 密码重试方法被调用")
        
        password = simpledialog.askstring(
            "输入密码", 
            "自动密码尝试失败，请输入解压密码:",
            show='*'
        )
        
        if password:
            self.log_message(f"[DEBUG] 用户输入密码，长度: {len(password)}")
            # 使用用户输入的密码重试
            self.decode_btn.config(state='disabled')
            self.progress.start()
            self.update_status("正在重试解码...")
            
            thread = threading.Thread(target=self.decode_worker_with_password, args=(file_path, password))
            thread.daemon = True
            thread.start()
        else:
            self.log_message("[DEBUG] 用户取消了密码输入")
    
    def decode_worker_with_password(self, file_path, password):
        """使用指定密码的解码工作线程"""
        try:
            self.log_message(f"使用自定义密码重试解码: {file_path}")
            
            # 构建命令
            script_path = self.script_dir / "process_xlog_files.sh"
            cmd = ["bash", str(script_path), file_path]
            
            user_id = self.user_id_var.get().strip()
            if user_id:
                cmd.append(user_id)
                
            self.log_message(f"执行命令: {' '.join(cmd)}")
            
            # 切换到脚本目录
            original_cwd = os.getcwd()
            os.chdir(self.script_dir)
            
            try:
                # 准备环境变量，使用用户输入的密码
                env = os.environ.copy()
                env['GUI_MODE'] = '1'
                env['XLOG_PASSWORD'] = password
                
                # 调试信息：显示密码的前3个字符
                password_preview = password[:3] + '*' * (len(password) - 3) if len(password) > 3 else '*' * len(password)
                self.log_message(f"[DEBUG] 使用密码重试: {password_preview}")
                
                # 执行脚本
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1,
                    env=env
                )
                
                # 实时显示输出
                if process.stdout:
                    for line in iter(process.stdout.readline, ''):
                        if line:
                            # 移除ANSI颜色代码
                            import re
                            clean_line = re.sub(r'\x1b\[[0-9;]*m', '', line.strip())
                            if clean_line:
                                self.root.after(0, self.log_message, clean_line)
                            
                process.wait()
                
                if process.returncode == 0:
                    self.root.after(0, self.log_message, "\n✅ 解码完成！")
                    self.root.after(0, self.update_status, "解码完成")
                    self.root.after(0, messagebox.showinfo, "成功", "XLog 文件解码完成！")
                else:
                    self.root.after(0, self.log_message, f"\n❌ 解码仍然失败，退出代码: {process.returncode}")
                    self.root.after(0, self.update_status, "解码失败")
                    self.root.after(0, messagebox.showerror, "错误", "解码失败，请检查密码是否正确")
                    
            finally:
                os.chdir(original_cwd)
                
        except Exception as e:
            error_msg = f"解码过程中发生错误: {str(e)}"
            self.root.after(0, self.log_message, f"\n❌ {error_msg}")
            self.root.after(0, self.update_status, "发生错误")
        finally:
            self.root.after(0, lambda: self.decode_btn.config(state='normal'))
            self.root.after(0, self.progress.stop)
            
    def open_output_folder(self):
        """打开输出文件夹"""
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showwarning("警告", "请先选择一个文件")
            return
            
        # 输出文件夹通常在ZIP文件同目录下
        zip_dir = Path(file_path).parent
        
        try:
            # 在 Finder 中打开文件夹
            subprocess.run(["open", str(zip_dir)])
        except Exception as e:
            messagebox.showerror("错误", f"无法打开文件夹: {str(e)}")

def main():
    # 配置日志
    log_file = Path.home() / "xlog_decoder.log"
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    # 明确初始化 GUI 环境
    try:
        # 创建主窗口
        root = tk.Tk()
        
        # macOS 特定配置
        if sys.platform == 'darwin':
            # 设置应用在 Dock 中的显示
            root.createcommand('tk::mac::ReopenApplication', lambda: root.deiconify())
            
            # 设置应用菜单栏行为
            root.createcommand('tk::mac::Quit', lambda: root.quit())
            
            # 确保应用在前台显示
            root.lift()
            root.attributes('-topmost', True)
            root.after_idle(lambda: root.attributes('-topmost', False))
        
        # 设置应用样式
        try:
            # 使用系统主题
            style = ttk.Style()
            if sys.platform == 'darwin':
                style.theme_use('aqua')  # macOS 原生主题
            else:
                # 其他平台使用默认主题
                available_themes = style.theme_names()
                if 'clam' in available_themes:
                    style.theme_use('clam')
                elif 'alt' in available_themes:
                    style.theme_use('alt')
            
            logging.info(f"✅ GUI 主题已设置: {style.theme_use()}")
        except Exception as e:
            logging.warning(f"⚠️ 设置GUI主题失败: {e}")
        
        # 创建应用实例
        app = XLogDecoderApp(root)
        logging.info("✅ GUI 环境初始化完成")
        
    except Exception as e:
        logging.error(f"❌ GUI 环境初始化失败: {e}")
        # 如果 GUI 初始化失败，尝试基本的 tkinter 设置
        try:
            root = tk.Tk()
            app = XLogDecoderApp(root)
            logging.info("✅ 使用基本 GUI 环境")
        except Exception as fallback_error:
            logging.error(f"❌ 基本 GUI 环境也无法初始化: {fallback_error}")
            print("错误: 无法初始化图形界面环境")
            sys.exit(1)
    
    # 检查命令行参数，支持文件拖拽到应用图标
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        if os.path.exists(file_path) and file_path.lower().endswith('.zip'):
            logging.info(f"📁 通过命令行参数接收到文件: {file_path}")
            # 延迟处理文件，确保UI完全加载
            root.after(1000, lambda: app.handle_dropped_file(file_path))
    
    # 运行应用
    root.mainloop()

if __name__ == "__main__":
    main()