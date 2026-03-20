# -*- coding: utf-8 -*-
"""
短视频工具页面模块
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class ShortVideoToolPage(QWidget):
    """短视频工具页面"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        label = QLabel("短视频工具")
        label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        layout.addWidget(label)
        
        hint = QLabel("功能开发中...")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)
        
        layout.addStretch()
