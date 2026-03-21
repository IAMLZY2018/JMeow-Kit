# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 配置模块
"""

# ================= 浏览器配置 =================
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
DEBUG_PORT = 9222
USER_DATA_DIR = r"C:\edge-debug"

# ================= 输出文件配置 =================
OUTPUT_DIR = "."  # 输出目录，默认当前目录
OUTPUT_FORMAT = "csv"  # 输出格式: csv, excel, json
OUTPUT_FILE = "douyin_comments.csv"  # 兼容旧代码
REQUEST_LOG_FILE = "douyin_request_log.csv"  # 兼容旧代码

# ================= 滚动配置 =================
SCROLL_STEPS = 2        # 每轮滚动步数
SCROLL_DELTA = 500      # 每步滚动基准幅度（px）
SCROLL_JITTER = 50      # 每步幅度随机浮动范围（px）
SCROLL_PAUSE = 0.6      # 每步滚动间隔（秒）
NO_GROWTH_LIMIT = 3     # 连续无新增多少轮才结束
EXPAND_REPLIES = True   # 是否展开子评论
HEADLESS = False        # 是否无头模式运行

# ================= 采集模式配置 =================
# 模式选择: "stable" = 稳定模式(DOM解析), "fast" = 极速模式(XHR拦截)
COLLECT_MODE = "fast"
