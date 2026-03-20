# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 滚动控制模块
"""
import time
import random

from ..config import SCROLL_STEPS, SCROLL_DELTA, SCROLL_JITTER, SCROLL_PAUSE
from ..utils.logger import log_print


# ================= NOTE 页面滚动 =================
def get_comment_area_pos_note(page):
    """note 页面：获取第一条评论的位置
    
    Args:
        page: Playwright页面对象
        
    Returns:
        dict: 位置信息 {x, y, debug}
    """
    time.sleep(1)

    pos = page.evaluate("""
    () => {
        const allComments = document.querySelectorAll('[data-e2e="comment-item"]');
        for (let i = 0; i < allComments.length; i++) {
            const item = allComments[i];
            const rect = item.getBoundingClientRect();
            if (rect.width > 0 && rect.height > 0 && rect.left > 0) {
                return {
                    x: rect.left + rect.width / 2,
                    y: rect.top + rect.height / 2,
                    debug: `left=${rect.left.toFixed(0)}, top=${rect.top.toFixed(0)}`
                };
            }
        }
        return null;
    }
    """)
    return pos


def scroll_for_steps_note(page, pos):
    """note 页面：鼠标放在评论区滚动
    
    Args:
        page: Playwright页面对象
        pos: 位置信息
    """
    for i in range(SCROLL_STEPS):
        delta = SCROLL_DELTA + random.randint(-SCROLL_JITTER, SCROLL_JITTER)
        page.mouse.wheel(0, delta)
        print(f"    ↻ 滚动: delta={delta}")
        time.sleep(SCROLL_PAUSE + random.uniform(0, 0.2))


# ================= VIDEO 页面滚动 =================
def get_comment_area_pos_video(page):
    """video 页面：获取评论区中心坐标
    
    Args:
        page: Playwright页面对象
        
    Returns:
        dict: 位置信息 {x, y}
    """
    pos = page.evaluate("""
    () => {
        const item = document.querySelector('[data-e2e="comment-item"]');
        if (!item) return null;
        const rect = item.getBoundingClientRect();
        return {
            x: rect.left + rect.width / 2,
            y: window.innerHeight / 2
        };
    }
    """)
    return pos


def scroll_for_steps_video(page, pos):
    """video 页面：鼠标精确定位到评论区滚动
    
    Args:
        page: Playwright页面对象
        pos: 位置信息
    """
    for _ in range(SCROLL_STEPS):
        delta = SCROLL_DELTA + random.randint(-SCROLL_JITTER, SCROLL_JITTER)
        page.mouse.move(pos["x"], pos["y"])
        page.mouse.wheel(0, delta)
        print(f"    ↻ 滚动: delta={delta}")
        time.sleep(SCROLL_PAUSE + random.uniform(0, 0.2))


# ================= 等待评论区就绪 =================
def wait_for_comments_note(page):
    """note 页面：点击评论按钮后等待评论加载
    
    Args:
        page: Playwright页面对象
    """
    print("⏳ 等待评论加载...")
    open_comment_panel(page)

    for _ in range(20):
        if page.locator('[data-e2e="comment-item"]').count() > 0:
            count = page.locator('[data-e2e="comment-item"]').count()
            print(f"✅ 评论已加载：{count} 条")
            return
        time.sleep(1)
    raise RuntimeError("❌ 评论加载失败")


def wait_for_comments_video(page):
    """video 页面：滚动让评论区进入视口
    
    Args:
        page: Playwright页面对象
    """
    print("⏳ 等待评论加载...")
    page.mouse.wheel(0, 2000)
    time.sleep(2)

    for _ in range(20):
        if page.locator('[data-e2e="comment-item"]').count() > 0:
            count = page.locator('[data-e2e="comment-item"]').count()
            print(f"✅ 评论已加载：{count} 条")
            return
        time.sleep(1)
    raise RuntimeError("❌ 评论加载失败")


def open_comment_panel(page):
    """图文(note)页面的评论区默认收起，需点击评论按钮展开
    
    Args:
        page: Playwright页面对象
    """
    print("🖱️ 尝试点击评论按钮展开评论区...")

    selectors = [
        '[data-e2e="comment-icon"]',
        '[data-e2e="note-comment-icon"]',
        'text=/评论\\(\\d+\\)/',
        'text=/^评论$/',
    ]

    for sel in selectors:
        try:
            locator = page.locator(sel).first
            if locator.count() > 0:
                locator.click(timeout=3000)
                print(f"✅ 已点击评论按钮：{sel}")
                time.sleep(2)
                return
        except Exception as e:
            print(f"  ⚠️ 选择器 [{sel}] 未命中：{e}")

    raise RuntimeError("❌ 找不到评论按钮")
