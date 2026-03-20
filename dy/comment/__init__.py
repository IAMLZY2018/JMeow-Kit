# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 主包
"""

from .config import *
from .scraper import scrape
from .utils.logger import log_print
from .browser.edge_manager import connect_edge, start_edge, is_debug_port_open
from .page.page_detector import detect_page_type, get_comment_count
from .collectors.fast_collector import FastCollector
from .collectors.stable_collector import extract_comments
from .comment.comment_handler import save_new, expand_replies, expand_replies_fast
from .scroll.scroll_controller import (
    get_comment_area_pos_note, get_comment_area_pos_video,
    scroll_for_steps_note, scroll_for_steps_video,
    wait_for_comments_note, wait_for_comments_video, open_comment_panel
)

__version__ = "1.0.0"
__all__ = [
    "scrape",
    "log_print",
    "connect_edge",
    "start_edge", 
    "is_debug_port_open",
    "detect_page_type",
    "get_comment_count",
    "FastCollector",
    "extract_comments",
    "save_new",
    "expand_replies",
    "expand_replies_fast",
    "get_comment_area_pos_note",
    "get_comment_area_pos_video",
    "scroll_for_steps_note",
    "scroll_for_steps_video",
    "wait_for_comments_note",
    "wait_for_comments_video",
    "open_comment_panel",
]
