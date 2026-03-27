# -*- coding: utf-8 -*-
"""
配置管理模块
"""
import json
from pathlib import Path

from dy.comment.config import (
    SCROLL_STEPS, SCROLL_DELTA, SCROLL_JITTER, SCROLL_PAUSE,
    NO_GROWTH_LIMIT, EDGE_PATH, DEBUG_PORT, USER_DATA_DIR,
    OUTPUT_FILE, REQUEST_LOG_FILE, EXPAND_REPLIES, COLLECT_MODE,
    OUTPUT_DIR, OUTPUT_FORMAT
)


class Config:
    """配置管理类"""
    CONFIG_FILE = "config.json"
    
    DEFAULT_CONFIG = {
        "SCROLL_STEPS": SCROLL_STEPS,
        "SCROLL_DELTA": SCROLL_DELTA,
        "SCROLL_JITTER": SCROLL_JITTER,
        "SCROLL_PAUSE": SCROLL_PAUSE,
        "NO_GROWTH_LIMIT": NO_GROWTH_LIMIT,
        "EDGE_PATH": EDGE_PATH,
        "DEBUG_PORT": DEBUG_PORT,
        "USER_DATA_DIR": USER_DATA_DIR,
        "COLLECT_MODE": COLLECT_MODE,
        "EXPAND_REPLIES": EXPAND_REPLIES,
        # UI相关配置
        "OUTPUT_DIR": OUTPUT_DIR,
        "OUTPUT_FORMAT": OUTPUT_FORMAT,
        "COLLECT_REPLIES": False,  # 是否采集子评论
        "HEADLESS": False  # 是否无头运行
    }
    
    def __init__(self):
        # 获取用户目录
        self.user_dir = Path.home() / ".jmeow_kit"
        self.user_dir.mkdir(exist_ok=True)
        self.config_file = self.user_dir / self.CONFIG_FILE
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                    # 合并默认配置
                    config = self.DEFAULT_CONFIG.copy()
                    config.update(saved_config)
                    return config
            except:
                return self.DEFAULT_CONFIG.copy()
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def get(self, key, default=None):
        return self.config.get(key, default)
    
    def set(self, key, value):
        self.config[key] = value
