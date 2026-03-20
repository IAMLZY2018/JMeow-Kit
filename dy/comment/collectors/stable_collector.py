# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 稳定模式收集器
通过 DOM 解析提取评论
"""


def extract_comments(page):
    """从 DOM 精准提取当前所有评论（包括子评论）
    
    Args:
        page: Playwright页面对象
        
    Returns:
        list: 评论列表
    """
    return page.evaluate("""
    () => {
        const results = [];

        // 提取单条评论的通用函数
        function extractComment(item, isReply = false) {
            let user = "";
            const img = item.querySelector('[data-e2e="comment-item-avatar"] img');
            if (img) user = img.alt || "";

            let content = "";
            const wrap = item.querySelector('.C7LroK_h');
            if (wrap) {
                const leaves = wrap.querySelectorAll('span:not(:has(span))');
                content = [...leaves].map(s => s.innerText.trim()).join('').trim();
            }
            if (!content) {
                const textEl = item.querySelector('[data-e2e="comment-item-content"]');
                if (textEl) content = textEl.innerText.trim();
            }

            let timeStr = "", location = "";
            const info = item.querySelector('[class*="comment-item-info-wrap"]');
            if (info) {
                const m = info.innerText.match(/(\\d+(?:分钟|小时|天)前)[·\\s]*([\\u4e00-\\u9fa5]+)?/);
                if (m) { timeStr = m[1] || ""; location = m[2] || ""; }
            }

            let likes = "";
            const likeEl = item.querySelector('[data-e2e="comment-like-count"]');
            if (likeEl) likes = likeEl.innerText.trim();

            if (content) {
                return {
                    user,
                    content: isReply ? "【回复】" + content : content,
                    timeStr,
                    location,
                    likes
                };
            }
            return null;
        }

        // 遍历所有主评论
        for (const item of document.querySelectorAll('[data-e2e="comment-item"]')) {
            // 提取主评论
            const mainComment = extractComment(item, false);
            if (mainComment) results.push(mainComment);

            // 提取子评论（回复）
            const replySelectors = [
                '[data-e2e="sub-comment-item"]',
                '[class*="sub-comment-item"]',
                '[class*="reply-item"]',
                '[class*="CommentItem"] [class*="reply"] [data-e2e="comment-item"]',
            ];

            for (const sel of replySelectors) {
                const replies = item.querySelectorAll(sel);
                for (const reply of replies) {
                    const replyComment = extractComment(reply, true);
                    if (replyComment) results.push(replyComment);
                }
            }
        }

        return results;
    }
    """)
