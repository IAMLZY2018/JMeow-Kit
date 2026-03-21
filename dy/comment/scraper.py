# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 主采集器模块
"""
import time
import random
import csv

from playwright.sync_api import sync_playwright

from .config import (
    OUTPUT_FILE, REQUEST_LOG_FILE, COLLECT_MODE,
    NO_GROWTH_LIMIT, OUTPUT_DIR, OUTPUT_FORMAT
)
from . import config as config_module
from .utils.logger import log_print
from .utils.data_exporter import DataExporter
from .browser.edge_manager import connect_edge
from .page.page_detector import detect_page_type, get_comment_count, get_video_title
from .collectors.fast_collector import FastCollector
from .collectors.stable_collector import extract_comments
from .comment.comment_handler import save_new, expand_replies, expand_replies_fast
from .scroll.scroll_controller import (
    get_comment_area_pos_note, get_comment_area_pos_video,
    scroll_for_steps_note, scroll_for_steps_video,
    wait_for_comments_note, wait_for_comments_video
)

# 全局进度回调函数
_progress_callback = None
_total_callback = None  # 总数回调
_expected_total = 0  # 预计总数


def set_progress_callback(callback):
    """设置进度回调函数"""
    global _progress_callback
    _progress_callback = callback


def set_total_callback(callback):
    """设置总数回调函数"""
    global _total_callback
    _total_callback = callback


def update_progress(current, total):
    """更新进度 - 发送实际采集数量"""
    global _progress_callback
    if _progress_callback:
        _progress_callback(current)


def notify_total(total):
    """通知总数"""
    global _total_callback
    if _total_callback:
        _total_callback(total)


# ================= 稳定模式采集 =================
def collect_note_stable(page, writer):
    """note 页面采集逻辑 - 稳定模式
    
    Args:
        page: Playwright页面对象
        writer: CSV写入器
    """
    print("🚀 开始采集 [NOTE模式 - 稳定模式]...")
    
    # 获取评论总数
    total_count = get_comment_count(page, "note")
    if total_count > 0:
        print(f"📊 本次预计采集 {total_count} 条评论")
        notify_total(total_count)
    else:
        print("⚠️ 无法获取评论总数，将采集所有可见评论")
    
    seen = set()
    total = 0
    no_growth = 0
    round_n = 0

    pos = get_comment_area_pos_note(page)
    if not pos:
        raise RuntimeError("❌ 找不到评论区坐标")

    print(f"📍 第一条评论位置: x={pos['x']:.0f}, y={pos['y']:.0f}")
    if 'debug' in pos:
        print(f"   {pos['debug']}")

    page.mouse.move(pos["x"], pos["y"])
    print(f"🖱️ 鼠标已移动到评论区")

    print("📥 提取初始评论...")
    comments = extract_comments(page)
    new_count = save_new(comments, seen, writer)
    total += new_count
    print(f"初始：页面 {len(comments)} 条，新增 {new_count} 条，累计 {total} 条")

    while True:
        round_n += 1

        if config_module.EXPAND_REPLIES:
            expand_replies(page)

        print(f"第{round_n}轮：滚动 {SCROLL_STEPS} 步...")
        scroll_for_steps_note(page, pos)

        comments = extract_comments(page)
        new_count = save_new(comments, seen, writer)
        total += new_count
        print(f"第{round_n}轮：页面 {len(comments)} 条，新增 {new_count} 条，累计 {total} 条")

        t = random.uniform(0, 2.0)
        print(f"  💤 暂停 {t:.1f}s")
        time.sleep(t)

        if new_count == 0:
            no_growth += 1
            print(f"  ⚠️ 无新增 {no_growth}/{NO_GROWTH_LIMIT}")
            if no_growth >= NO_GROWTH_LIMIT:
                print("🛑 连续无新增，采集完毕")
                break
        else:
            no_growth = 0

    print(f"\n🎉 完成！共 {total} 条评论")


def collect_video_stable(page, writer):
    """video 页面采集逻辑 - 稳定模式
    
    Args:
        page: Playwright页面对象
        writer: CSV写入器
    """
    print("🚀 开始采集 [VIDEO模式 - 稳定模式]...")
    
    # 获取评论总数
    total_count = get_comment_count(page, "video")
    if total_count > 0:
        print(f"📊 本次预计采集 {total_count} 条评论")
        notify_total(total_count)
    else:
        print("⚠️ 无法获取评论总数，将采集所有可见评论")
    
    seen = set()
    total = 0
    no_growth = 0
    round_n = 0

    pos = get_comment_area_pos_video(page)
    if not pos:
        raise RuntimeError("❌ 找不到评论区")
    print(f"📍 评论区坐标 x={pos['x']:.0f} y={pos['y']:.0f}")

    while True:
        round_n += 1

        if config_module.EXPAND_REPLIES:
            expand_replies(page)

        print(f"第{round_n}轮：滚动 {SCROLL_STEPS} 步...")
        scroll_for_steps_video(page, pos)

        comments = extract_comments(page)
        new_count = save_new(comments, seen, writer)
        total += new_count
        print(f"第{round_n}轮：页面 {len(comments)} 条，新增 {new_count} 条，累计 {total} 条")

        t = random.uniform(0, 2.0)
        print(f"  💤 暂停 {t:.1f}s")
        time.sleep(t)

        if new_count == 0:
            no_growth += 1
            print(f"  ⚠️ 无新增 {no_growth}/{NO_GROWTH_LIMIT}")
            if no_growth >= NO_GROWTH_LIMIT:
                print("🛑 连续无新增，采集完毕")
                break
        else:
            no_growth = 0

    print(f"\n🎉 完成！共 {total} 条评论")


# ================= 极速模式采集 =================
def collect_fast(page, writer, page_type, log_writer=None, collector=None, csv_file=None):
    """极速模式：通过 XHR 拦截采集评论
    
    Args:
        page: Playwright页面对象
        writer: CSV写入器
        page_type: 页面类型 (note/video)
        log_writer: 请求日志写入器
        collector: FastCollector实例
        csv_file: CSV文件对象（用于刷新）
    """
    global _expected_total
    
    log_print(f"🚀 开始采集 [{page_type.upper()}模式 - 极速模式]...")
    
    # 获取评论总数
    total_count = get_comment_count(page, page_type)
    if total_count > 0:
        _expected_total = total_count
        log_print(f"📊 本次预计采集 {total_count} 条评论")
        notify_total(total_count)
    else:
        log_print("⚠️ 无法获取评论总数，将采集所有可见评论")
    
    # 如果没有传入 collector，创建新的
    if collector is None:
        collector = FastCollector(request_log_writer=log_writer)
        page.on("response", collector.handle_response)
    
    seen = set()
    total = 0
    no_growth = 0
    round_n = 0
    
    # 获取评论区坐标
    if page_type == "note":
        pos = get_comment_area_pos_note(page)
        if not pos:
            raise RuntimeError("❌ 找不到评论区坐标")
        log_print(f"📍 第一条评论位置: x={pos['x']:.0f}, y={pos['y']:.0f}")
        page.mouse.move(pos["x"], pos["y"])
    else:
        pos = get_comment_area_pos_video(page)
        if not pos:
            raise RuntimeError("❌ 找不到评论区")
        log_print(f"📍 评论区坐标 x={pos['x']:.0f} y={pos['y']:.0f}")
    
    log_print(f"🖱️ 鼠标已移动到评论区")
    
    # 初始等待，让第一批评论加载完成
    log_print("⏳ 等待初始评论加载...")
    time.sleep(2)
    
    # 触发一次小滚动，确保评论请求被捕获
    page.mouse.wheel(0, 100)
    time.sleep(1)
    
    # 先获取初始已加载的评论（不展开子评论）
    comments = collector.get_and_clear_comments()
    if comments:
        new_count = save_new(comments, seen, writer)
        total += new_count
        # 立即刷新文件，确保数据写入磁盘
        if csv_file:
            csv_file.flush()
        # 更新进度
        update_progress(total, _expected_total)
        log_print(f"📥 初始加载：捕获 {len(comments)} 条，新增 {new_count} 条")
    else:
        log_print("⚠️ 初始加载：未捕获到评论，等待滚动触发...")
    
    while True:
        round_n += 1
        
        # 滚动触发请求
        log_print(f"━━━ 第{round_n}轮开始：滚动 {SCROLL_STEPS} 步 ━━━")
        if page_type == "note":
            scroll_for_steps_note(page, pos)
        else:
            scroll_for_steps_video(page, pos)
        
        # 等待 XHR 请求完成
        time.sleep(1.0)
        
        # 展开子评论（会触发 XHR 请求）- 放在滚动后，避免第一轮卡顿
        expanded_count = 0
        if config_module.EXPAND_REPLIES:
            expanded_count = expand_replies_fast(page, collector)
        
        # 获取拦截到的评论
        comments = collector.get_and_clear_comments()
        new_count = save_new(comments, seen, writer)
        total += new_count
        
        # 立即刷新文件，确保数据写入磁盘
        if csv_file:
            csv_file.flush()
        
        # 更新进度
        update_progress(total, _expected_total)
        
        # 显示统计（统一汇总）
        stats = collector.get_stats()
        parts = [f"捕获 {len(comments)} 条", f"新增 {new_count} 条", f"累计 {total} 条"]
        if expanded_count > 0:
            parts.append(f"展开 {expanded_count} 个子评论")
        log_print(f"━━━ 第{round_n}轮结束：" + "，".join(parts) + " ━━━")
        
        t = random.uniform(0, 2.0)
        log_print(f"💤 暂停 {t:.1f}s")
        time.sleep(t)
        
        if new_count == 0:
            no_growth += 1
            log_print(f"⚠️ 无新增 {no_growth}/{NO_GROWTH_LIMIT}")
            if no_growth >= NO_GROWTH_LIMIT:
                log_print("🛑 连续无新增，采集完毕")
                break
        else:
            no_growth = 0
    
    # 移除监听器
    page.remove_listener("response", collector.handle_response)
    
    log_print(f"🎉 完成！共 {total} 条评论")


# ================= 主流程 =================
def scrape(url, mode=COLLECT_MODE, headless=False) -> str:
    """主采集流程
    
    Args:
        url: 目标URL
        mode: 采集模式 (stable/fast)
        headless: 是否使用无头模式
    
    Returns:
        str: 保存的文件路径
    """
    page_type = detect_page_type(url)
    log_print(f"📄 页面类型：{page_type}")
    log_print(f"⚙️ 采集模式：{'稳定模式 (DOM解析)' if mode == 'stable' else '极速模式 (XHR拦截)'}")
    if headless:
        log_print(f"🎭 运行模式：无头模式")

    with sync_playwright() as p:
        browser, page = connect_edge(p, headless=headless)

        # 全屏浏览器（仅在有头模式下）
        if not headless:
            try:
                screen_info = page.evaluate("""
                () => ({
                    width: screen.availWidth,
                    height: screen.availHeight
                })
                """)
                log_print(f"📺 屏幕尺寸: {screen_info['width']}x{screen_info['height']}")

                page.evaluate("""
                () => {
                    window.moveTo(0, 0);
                    window.resizeTo(screen.availWidth, screen.availHeight);
                }
                """)

                try:
                    cdp = page.context.new_cdp_session(page)
                    cdp.send("Browser.setWindowBounds", {
                        "windowId": 1,
                        "bounds": {"windowState": "maximized"}
                    })
                except:
                    pass

                log_print("🖥️ 浏览器已全屏")
            except Exception as e:
                log_print(f"⚠️ 全屏设置失败: {e}")

        log_print("🌐 打开页面...")
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(1)
        
        # 刷新页面防止卡顿
        log_print("🔄 刷新页面防止卡顿...")
        page.reload(wait_until="domcontentloaded")
        
        # 检测是否需要登录
        time.sleep(2)
        need_login = False
        try:
            # 检测登录页面特征
            current_url = page.url
            page_content = page.content()
            
            # 检测是否跳转到登录页
            if "login" in current_url.lower() or "passport" in current_url.lower():
                need_login = True
            # 检测页面中是否有登录按钮或登录提示
            elif page.locator('text=/登录|请登录/').count() > 0:
                # 排除评论区中的"登录"字样（如"登录查看更多评论"）
                # 只有当页面顶部有明显的登录提示时才判定为未登录
                login_button_count = page.locator('button:has-text("登录"), a:has-text("登录")').count()
                if login_button_count > 0:
                    need_login = True
            # 检测是否有评论区域（有评论区说明已登录）
            else:
                # 增加等待时间，给评论区更多加载时间
                comment_list_found = False
                for retry in range(3):  # 最多重试3次
                    time.sleep(2)
                    try:
                        # 尝试多种评论区选择器
                        comment_selectors = [
                            '[data-e2e="comment-list"]',
                            '[data-e2e="comment-list-container"]',
                            '[class*="comment-list"]',
                            '[class*="CommentList"]'
                        ]
                        for selector in comment_selectors:
                            if page.locator(selector).count() > 0:
                                comment_list_found = True
                                break
                        if comment_list_found:
                            break
                    except:
                        pass
                
                if not comment_list_found:
                    # 最后再检测一次是否有用户头像或用户信息（已登录的标志）
                    try:
                        user_avatar = page.locator('[data-e2e="user-avatar"], [class*="avatar"]').count()
                        if user_avatar == 0:
                            need_login = True
                    except:
                        need_login = True
        except:
            pass
        
        # 如果需要登录且是无头模式，提示用户
        if need_login and headless:
            log_print("⚠️ 检测到未登录抖音账号")
            log_print("💡 请先使用有头模式登录一次，登录状态会自动保存")
            log_print("💡 后续使用无头模式时将自动使用已保存的登录状态")
            log_print("🔄 正在关闭浏览器...")
            try:
                page.close()
            except:
                pass
            raise RuntimeError("❌ 未登录抖音账号，请先使用有头模式登录，再使用无头模式采集")
        elif need_login:
            log_print("⚠️ 检测到未登录，请在浏览器中登录抖音账号")
            log_print("⏳ 等待登录...（登录后将继续采集）")
            # 等待用户登录（最多等待5分钟）
            for i in range(300):
                time.sleep(1)
                try:
                    # 检测是否已登录
                    if page.locator('[data-e2e="comment-list"]').count() > 0:
                        log_print("✅ 登录成功！继续采集...")
                        break
                except:
                    pass
            else:
                raise RuntimeError("❌ 登录超时，请重新运行")
        
        # 极速模式：刷新后立即注入 XHR 拦截器
        collector = None
        exporter = None
        
        # 创建数据导出器
        output_dir = getattr(config_module, 'OUTPUT_DIR', '.')
        output_format = getattr(config_module, 'OUTPUT_FORMAT', 'csv')
        
        # 创建导出器（用于JSONL实时写入）
        exporter = DataExporter(output_dir=output_dir, output_format=output_format)
        
        # JSONL文件对象和写入函数
        f_jsonl = None
        write_comment = None
        f_log = None
        log_writer = None
        
        if mode == "fast":
            # 创建JSONL写入器（实时写入）
            f_jsonl, write_comment = exporter.create_jsonl_writer()
            
            # 创建收集器并注入拦截器（不记录请求日志）
            collector = FastCollector(request_log_writer=None)
            page.on("response", collector.handle_response)
            log_print("⚡ XHR 拦截已注入")
        
        time.sleep(6)

        # 二次检测页面类型
        real_url = page.url
        if page_type == "unknown":
            page_type = detect_page_type(real_url)
            log_print(f"📄 重定向后页面类型：{page_type}  ({real_url})")

        # 根据页面类型等待评论加载
        if page_type == "note":
            wait_for_comments_note(page)
        else:
            wait_for_comments_video(page)
        
        # 获取视频标题
        video_title = get_video_title(page)
        if video_title:
            log_print(f"📺 正在采集: {video_title}")
            exporter.set_video_title(video_title)
        else:
            log_print("⚠️ 无法获取视频标题，使用默认文件名")
        
        # 根据模式选择采集方式
        if mode == "fast":
            # 极速模式
            collect_fast(page, write_comment, page_type, None, collector, f_jsonl)
            # 关闭文件
            if f_jsonl:
                f_jsonl.close()
        else:
            # 稳定模式
            f_jsonl, write_comment = exporter.create_jsonl_writer()
            try:
                if page_type == "note":
                    collect_note_stable(page, write_comment)
                else:
                    collect_video_stable(page, write_comment)
            finally:
                if f_jsonl:
                    f_jsonl.close()
        
        # 从JSONL加载数据并转换为目标格式
        jsonl_file = exporter.get_jsonl_file()
        
        if jsonl_file.exists():
            # 加载JSONL数据
            exporter.load_from_jsonl(jsonl_file)
            
            # 如果用户选择的不是JSONL，需要转换格式
            if output_format != "jsonl":
                # 导出为目标格式
                final_file = exporter.export()
                
                log_print(f"📁 数据已保存到: {final_file}")
                log_print(f"📦 缓存文件: {jsonl_file}")
                return str(final_file)
            else:
                # 用户选择JSONL格式，将临时文件移动到输出目录
                import shutil
                final_jsonl = exporter.output_dir / jsonl_file.name
                shutil.move(str(jsonl_file), str(final_jsonl))
                
                log_print(f"📁 数据已保存到: {final_jsonl}")
                return str(final_jsonl)
        else:
            log_print(f"⚠️ JSONL文件不存在: {jsonl_file}")
            return None


# 导入配置中的常量，避免循环引用
from .config import SCROLL_STEPS
