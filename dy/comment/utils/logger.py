# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 日志工具模块
"""
from datetime import datetime


def log_print(msg):
    """带时间戳的打印函数
    
    Args:
        msg: 要打印的消息
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {msg}")
