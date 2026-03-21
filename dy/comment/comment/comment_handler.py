# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 评论处理模块
"""
import time
import random

from ..utils.logger import log_print


def save_new(comments, seen, writer):
    """只保存 seen 里没有的评论，返回新增数量
    
    CSV 字段顺序：
    视频ID, 评论ID, 主评论ID, 是否作者回复, 用户名, 评论内容, 精确时间, 地区, 点赞数
    
    Args:
        comments: 评论列表
        seen: 已存在的评论ID集合
        writer: CSV写入器 或 JSONL写入函数
        
    Returns:
        int: 新增评论数量
    """
    new_count = 0
    for c in comments:
        # 使用评论ID作为唯一标识
        key = c.get("comment_id", "") or (c["user"] + c["content"])
        if key in seen:
            continue
        seen.add(key)
        
        # 准备评论数据
        comment_data = [
            c.get("video_id", ""),
            c.get("comment_id", ""),
            c.get("parent_comment_id", ""),
            c.get("is_author_reply", 0),
            c.get("user", ""),
            c.get("content", ""),
            c.get("exact_time", ""),
            c.get("location", ""),
            c.get("likes", "0")
        ]
        
        # 判断writer是函数还是CSV writer对象
        if callable(writer):
            # JSONL写入函数
            writer(comment_data)
        else:
            # CSV writer对象
            writer.writerow(comment_data)
        
        new_count += 1
    return new_count


def expand_replies(page):
    """展开所有子评论（回复）- 稳定模式
    
    Args:
        page: Playwright页面对象
    """
    expanded_count = 0

    # 方法1：使用 Playwright 定位器查找展开按钮
    try:
        buttons = page.locator('text=/展开\\d+条回复/').all()
        for btn in buttons:
            try:
                btn.scroll_into_view_if_needed(timeout=1000)
                time.sleep(0.2)
                btn.click(timeout=2000)
                expanded_count += 1
                time.sleep(0.5)
            except:
                continue
    except:
        pass

    # 方法2：查找"展开更多"按钮
    try:
        more_buttons = page.locator('text=/展开更多/').all()
        for btn in more_buttons:
            try:
                btn.scroll_into_view_if_needed(timeout=1000)
                time.sleep(0.2)
                btn.click(timeout=2000)
                expanded_count += 1
                time.sleep(0.5)
            except:
                continue
    except:
        pass

    # 方法3：使用 JS 直接查找并点击展开按钮
    try:
        js_expanded = page.evaluate("""
        () => {
            let count = 0;
            const allElements = document.querySelectorAll('*');
            for (const el of allElements) {
                const text = (el.innerText || '').trim();
                if (/展开\\d+条回复/.test(text) || text === '展开更多') {
                    try {
                        el.click();
                        count++;
                    } catch (e) {}
                }
            }
            return count;
        }
        """)
        expanded_count += js_expanded
    except:
        pass

    if expanded_count > 0:
        print(f"    📂 展开了 {expanded_count} 个子评论")


def expand_replies_fast(page, collector):
    """极速模式：展开子评论并等待 XHR 请求完成
    
    Args:
        page: Playwright页面对象
        collector: FastCollector实例
        
    Returns:
        int: 展开的子评论数量
    """
    expanded_count = 0

    # 方法1：使用 Playwright 定位器查找展开按钮
    try:
        # 匹配 "展开1条回复"、"展开2条回复" 等
        buttons = page.locator('text=/展开\\d+条回复/').all()
        for btn in buttons:
            try:
                wait_time = random.uniform(0.3, 0.8)
                btn.scroll_into_view_if_needed(timeout=1000)
                time.sleep(0.2)
                btn.click(timeout=2000)
                expanded_count += 1
                time.sleep(wait_time)
            except:
                continue
    except:
        pass

    # 方法2：查找"展开更多"按钮（子评论太多时）
    try:
        more_buttons = page.locator('text=/展开更多/').all()
        for btn in more_buttons:
            try:
                wait_time = random.uniform(0.3, 0.8)
                btn.scroll_into_view_if_needed(timeout=1000)
                time.sleep(0.2)
                btn.click(timeout=2000)
                expanded_count += 1
                time.sleep(wait_time)
            except:
                continue
    except:
        pass

    # 方法3：使用 JS 在评论列表内查找展开按钮
    try:
        js_result = page.evaluate("""
        () => {
            let count = 0;
            
            // 只在评论列表项内查找，更精确的范围
            const commentItems = document.querySelectorAll('[data-e2e="comment-item"]');
            if (commentItems.length === 0) {
                // 备用：查找评论区域
                const commentArea = document.querySelector('[data-e2e="comment-list"]') || 
                                   document.querySelector('[class*="comment-list"]');
                if (commentArea) {
                    commentItems = commentArea.querySelectorAll('*');
                }
            }
            
            // 遍历每个评论项
            for (const item of commentItems) {
                const allElements = item.querySelectorAll('*');
                for (const el of allElements) {
                    const text = (el.innerText || '').trim();
                    // 只匹配 "展开X条回复" 或 "展开更多"
                    if (/^展开\\d+条回复$/.test(text) || text === '展开更多') {
                        try {
                            el.click();
                            count++;
                        } catch (e) {}
                    }
                }
            }
            return count;
        }
        """)
        if js_result and js_result > 0:
            expanded_count += js_result
    except:
        pass

    return expanded_count
