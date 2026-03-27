# -*- coding: utf-8 -*-
"""
采集线程模块
"""
import csv
from pathlib import Path
from datetime import datetime
from PySide6.QtCore import QThread, Signal

from dy.comment.config import OUTPUT_FILE
from dy.comment.scraper import scrape


def log_print(msg):
    """带时间戳的打印函数"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    return f"[{timestamp}] {msg}"


class CollectorThread(QThread):
    """采集线程"""
    log_signal = Signal(str)  # 日志信号
    progress_signal = Signal(int)  # 进度信号
    total_signal = Signal(int)  # 总数信号
    finished_signal = Signal(int)  # 完成信号(总评论数)
    error_signal = Signal(str)  # 错误信号（用于弹窗提示）
    
    def __init__(self, url, config, collect_mode="fast", expand_replies=True, headless=False):
        super().__init__()
        self.url = url
        self.config = config
        self.collect_mode = collect_mode
        self.expand_replies = expand_replies
        self.headless = headless
        self.is_running = True
        self.total_count = 0
    
    def run(self):
        """运行采集"""
        try:
            self.log_signal.emit(log_print("开始采集..."))
            self.log_signal.emit(log_print(f"采集模式: {self.collect_mode}"))
            self.log_signal.emit(log_print(f"展开子评论: {self.expand_replies}"))
            
            # 更新全局配置
            import dy.comment.config as comment_config
            comment_config.SCROLL_STEPS = self.config.get("SCROLL_STEPS")
            comment_config.SCROLL_DELTA = self.config.get("SCROLL_DELTA")
            comment_config.SCROLL_JITTER = self.config.get("SCROLL_JITTER")
            comment_config.SCROLL_PAUSE = self.config.get("SCROLL_PAUSE")
            comment_config.NO_GROWTH_LIMIT = self.config.get("NO_GROWTH_LIMIT")
            comment_config.EXPAND_REPLIES = self.expand_replies
            comment_config.HEADLESS = self.headless
            
            # 重定向日志输出
            import builtins
            original_print = builtins.print
            def custom_print(*args, **kwargs):
                msg = ' '.join(str(arg) for arg in args)
                if msg and not msg.startswith('['):
                    msg = log_print(msg)
                self.log_signal.emit(msg)
            builtins.print = custom_print
            
            try:
                # 设置进度回调
                import dy.comment.scraper as scraper
                scraper.set_progress_callback(self.progress_signal.emit)
                scraper.set_total_callback(self.total_signal.emit)
                
                # 调用模块化的采集函数，获取保存的文件路径
                output_file = scrape(self.url, mode=self.collect_mode, headless=self.headless)
                
                # 读取结果文件统计评论数
                if output_file and Path(output_file).exists():
                    # 根据文件扩展名选择读取方式
                    if output_file.endswith('.json'):
                        import json
                        with open(output_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            self.total_count = len(data)
                    elif output_file.endswith('.xlsx'):
                        try:
                            import openpyxl
                            wb = openpyxl.load_workbook(output_file)
                            ws = wb.active
                            self.total_count = ws.max_row - 1  # 减去表头
                        except:
                            self.total_count = 0
                    else:  # CSV
                        with open(output_file, 'r', encoding='utf-8-sig') as f:
                            reader = csv.reader(f)
                            next(reader)  # 跳过表头
                            self.total_count = sum(1 for _ in reader)
                
                self.log_signal.emit(log_print(f"✅ 采集完成，共 {self.total_count} 条评论"))
                self.finished_signal.emit(self.total_count)
                
            finally:
                # 恢复原始print
                builtins.print = original_print
                
        except Exception as e:
            # 只输出错误消息，不输出堆栈跟踪
            error_msg = str(e)
            
            # 处理特殊错误类型
            if error_msg == "NEED_LOGIN_HEADLESS":
                # 无头模式下未登录
                self.error_signal.emit(
                    "检测到未登录抖音账号\n\n"
                    "请按以下步骤操作：\n"
                    "1. 取消勾选'无头运行'\n"
                    "2. 点击'开始采集'\n"
                    "3. 在打开的浏览器中完成登录\n"
                    "4. 正常使用抖音刷2个以上的视频\n"
                    "5. 再执行采集任务"
                )
            elif error_msg == "NEED_LOGIN_NORMAL":
                # 有头模式下未登录
                self.error_signal.emit(
                    "检测到未登录抖音账号\n\n"
                    "请按以下步骤操作：\n"
                    "1. 在打开的浏览器中完成登录\n"
                    "2. 正常使用抖音刷2个以上的视频\n"
                    "3. 再执行采集任务"
                )
            elif error_msg == "LOGIN_TIMEOUT":
                # 登录超时
                self.error_signal.emit(
                    "登录超时\n\n"
                    "请重新运行软件，并在浏览器中完成登录"
                )
            elif "Target page, context or browser has been closed" in error_msg or "browser has been closed" in error_msg:
                # 浏览器被关闭
                self.log_signal.emit(log_print("⚠️ 任务异常终止！有头模式下请勿关闭打开的浏览器界面！"))
            elif "用户停止采集" in error_msg:
                # 用户主动停止
                self.log_signal.emit(log_print("✅ 已停止采集"))
            else:
                # 其他错误
                self.log_signal.emit(log_print(error_msg))
            
            self.finished_signal.emit(0)
    
    def stop(self):
        """停止采集"""
        self.is_running = False
        # 设置全局停止标志
        import dy.comment.scraper as scraper
        scraper.set_stop_flag(True)
        # 强制关闭浏览器
        try:
            from dy.comment.browser.edge_manager import close_headless_browser
            close_headless_browser()
        except:
            pass
