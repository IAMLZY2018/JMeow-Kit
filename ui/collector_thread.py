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
    finished_signal = Signal(int)  # 完成信号(总评论数)
    
    def __init__(self, url, config, collect_mode="fast", expand_replies=True):
        super().__init__()
        self.url = url
        self.config = config
        self.collect_mode = collect_mode
        self.expand_replies = expand_replies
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
                
                # 调用模块化的采集函数
                scrape(self.url, mode=self.collect_mode)
                
                # 读取结果文件统计评论数
                output_file = OUTPUT_FILE
                if Path(output_file).exists():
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
            import traceback
            error_msg = f"❌ 采集失败: {str(e)}\n{traceback.format_exc()}"
            self.log_signal.emit(log_print(error_msg))
            self.finished_signal.emit(0)
    
    def stop(self):
        """停止采集"""
        self.is_running = False
