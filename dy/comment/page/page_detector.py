# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 页面检测模块
"""
from ..utils.logger import log_print


def detect_page_type(url: str) -> str:
    """根据 URL 判断是图文(note)还是视频(video)
    
    Args:
        url: 页面 URL
        
    Returns:
        str: 页面类型 (note/video/unknown)
    """
    if "/note/" in url:
        return "note"
    if "/video/" in url:
        return "video"
    return "unknown"


def get_video_title(page) -> str:
    """获取视频/图文标题
    
    Args:
        page: Playwright页面对象
    
    Returns:
        str: 视频标题，获取失败返回空字符串
    """
    title = ""
    
    try:
        # 方法1：从页面元数据获取
        title = page.evaluate("""
        () => {
            // 尝试从全局变量或window对象获取
            if (window.__RENDER_DATA__) {
                try {
                    const data = JSON.parse(window.__RENDER_DATA__);
                    // 视频页面
                    if (data.aweme_detail && data.aweme_detail.desc) {
                        return data.aweme_detail.desc;
                    }
                    // 图文页面
                    if (data.noteDetail && data.noteDetail.desc) {
                        return data.noteDetail.desc;
                    }
                } catch (e) {}
            }
            return "";
        }
        """)
        
        if title:
            return title
        
        # 方法2：从页面DOM获取
        title = page.evaluate("""
        () => {
            // 尝试多种选择器
            const selectors = [
                '[data-e2e="video-desc"]',
                '[class*="video-desc"]',
                '[class*="VideoDesc"]',
                'h1[class*="title"]',
                '[class*="note-title"]'
            ];
            
            for (const sel of selectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const text = el.innerText || el.textContent;
                    if (text && text.trim()) {
                        return text.trim();
                    }
                }
            }
            return "";
        }
        """)
        
        return title
        
    except Exception as e:
        log_print(f"⚠️ 获取视频标题失败: {e}")
        return ""


def get_comment_count(page, page_type: str) -> int:
    """尝试从页面获取评论总数
    
    Args:
        page: Playwright页面对象
        page_type: 页面类型 (note/video)
    
    Returns:
        评论总数，获取失败返回0
    """
    count = 0
    
    try:
        # 方法1：从评论区标题获取（如"全部评论 1234"）
        count = page.evaluate("""
        () => {
            // 尝试多种选择器
            const selectors = [
                '[data-e2e="comment-list-container"] [class*="title"]',
                '[class*="comment-title"]',
                '[class*="CommentTitle"]',
                '[data-e2e="comment-title"]'
            ];
            
            for (const sel of selectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const text = el.innerText || el.textContent;
                    // 匹配 "全部评论 1234" 或 "评论(1234)" 等格式
                    const match = text.match(/(\\d+)/);
                    if (match) {
                        return parseInt(match[1]);
                    }
                }
            }
            return 0;
        }
        """)
        
        if count > 0:
            return count
        
        # 方法2：从评论按钮获取（如"评论(1234)"）
        count = page.evaluate("""
        () => {
            const selectors = [
                '[data-e2e="comment-icon"]',
                '[data-e2e="feed-comment-icon"]',
                'button[class*="comment"]'
            ];
            
            for (const sel of selectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const text = el.innerText || el.textContent;
                    // 匹配 "评论(1234)" 或 "1234" 等格式
                    const match = text.match(/(\\d+)/);
                    if (match) {
                        return parseInt(match[1]);
                    }
                }
            }
            return 0;
        }
        """)
        
        if count > 0:
            return count
        
        # 方法3：从页面元数据获取（极速模式可用）
        # 尝试从已拦截的请求中获取
        count = page.evaluate("""
        () => {
            // 尝试从全局变量或window对象获取
            if (window.__RENDER_DATA__) {
                try {
                    const data = JSON.parse(window.__RENDER_DATA__);
                    // 视频页面
                    if (data.aweme_detail) {
                        return data.aweme_detail.comment_count || 0;
                    }
                    // 图文页面
                    if (data.noteDetail) {
                        return data.noteDetail.comment_count || 0;
                    }
                } catch (e) {}
            }
            return 0;
        }
        """)
        
        return count
        
    except Exception as e:
        log_print(f"⚠️ 获取评论总数失败: {e}")
        return 0
