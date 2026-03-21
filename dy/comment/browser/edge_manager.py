# -*- coding: utf-8 -*-
"""
抖音评论采集器 - Edge 浏览器管理模块
"""
import time
import subprocess
import requests

from ..config import EDGE_PATH, DEBUG_PORT, USER_DATA_DIR, HEADLESS
from ..utils.logger import log_print

# 全局无头浏览器实例（用于复用）
_headless_browser = None
_headless_context = None


def is_debug_port_open():
    """检查调试端口是否已开启
    
    Returns:
        bool: 端口是否开启
    """
    try:
        return requests.get(f"http://localhost:{DEBUG_PORT}/json", timeout=2).status_code == 200
    except:
        return False


def start_edge():
    """启动 Edge 浏览器"""
    print("🚀 启动 Edge...")
    subprocess.Popen([
        EDGE_PATH,
        f"--remote-debugging-port={DEBUG_PORT}",
        f"--user-data-dir={USER_DATA_DIR}",
        "--start-maximized",
        "--disable-infobars",
        "--disable-extensions",
    ])
    for _ in range(10):
        if is_debug_port_open():
            print("✅ Edge 启动成功")
            return
        time.sleep(1)
    raise RuntimeError("❌ Edge 启动失败")


def connect_edge(p, headless=False):
    """连接到 Edge 浏览器
    
    Args:
        p: Playwright 实例
        headless: 是否使用无头模式
        
    Returns:
        tuple: (browser, page) 浏览器和页面对象
    """
    global _headless_browser, _headless_context
    
    if headless:
        # 无头模式：检查是否有 Edge 正在运行（有头模式）
        if is_debug_port_open():
            log_print("⚠️ Edge 正在运行，无头模式将连接到现有浏览器")
            browser = p.chromium.connect_over_cdp(f"http://localhost:{DEBUG_PORT}")
            ctx = browser.contexts[0]
            page = ctx.new_page()
            return browser, page
        
        # 检查是否有无头浏览器实例可以复用
        if _headless_browser is not None:
            try:
                # 尝试创建新页面来测试浏览器是否还活着
                page = _headless_context.new_page()
                log_print("✅ 复用无头浏览器实例")
                return _headless_browser, page
            except:
                # 浏览器已关闭，重新创建
                _headless_browser = None
                _headless_context = None
        
        # 启动新的无头浏览器
        log_print("🚀 启动无头浏览器...")
        _headless_browser = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=True,
            executable_path=EDGE_PATH,
            args=[
                "--disable-infobars",
                "--disable-extensions",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        _headless_context = _headless_browser
        
        # 创建新页面
        page = _headless_browser.new_page()
        log_print("✅ 无头浏览器启动成功（使用已保存的登录状态）")
        return _headless_browser, page
    else:
        # 有头模式：连接到已有的 Edge 浏览器
        if not is_debug_port_open():
            start_edge()
        else:
            log_print("✅ Edge 已运行")
        browser = p.chromium.connect_over_cdp(f"http://localhost:{DEBUG_PORT}")
        ctx = browser.contexts[0]
        # 每次都创建新的页面（标签页），而不是复用现有页面
        page = ctx.new_page()
        return browser, page


def close_headless_browser():
    """关闭无头浏览器（软件退出时调用）"""
    global _headless_browser, _headless_context
    
    if _headless_browser is not None:
        try:
            _headless_browser.close()
            log_print("✅ 无头浏览器已关闭")
        except:
            pass
        _headless_browser = None
        _headless_context = None
