# -*- coding: utf-8 -*-
"""
自定义标题栏组件
"""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QFont


class TitleBar(QWidget):
    """自定义标题栏"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.press_pos = QPoint()
        self.init_ui()
    
    def init_ui(self):
        self.setFixedHeight(40)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 10, 0)
        layout.setSpacing(10)
        
        # 标题
        title_label = QLabel("JMeow Kit")
        title_label.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("抖音评论采集工具")
        layout.addWidget(subtitle_label)
        
        layout.addStretch()
        
        # 最小化按钮
        self.min_btn = QPushButton("—")
        self.min_btn.setFixedSize(40, 30)
        self.min_btn.clicked.connect(self.minimize_window)
        layout.addWidget(self.min_btn)
        
        # 最大化按钮
        self.max_btn = QPushButton("□")
        self.max_btn.setFixedSize(40, 30)
        self.max_btn.clicked.connect(self.maximize_window)
        layout.addWidget(self.max_btn)
        
        # 关闭按钮
        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(40, 30)
        self.close_btn.clicked.connect(self.close_window)
        layout.addWidget(self.close_btn)
    
    def minimize_window(self):
        """最小化窗口"""
        if self.parent_window:
            self.parent_window.showMinimized()
    
    def maximize_window(self):
        """最大化/还原窗口"""
        if self.parent_window:
            if self.parent_window.isMaximized():
                self.parent_window.showNormal()
            else:
                self.parent_window.showMaximized()
    
    def close_window(self):
        """关闭窗口"""
        if self.parent_window:
            self.parent_window.close()
    
    def mousePressEvent(self, event):
        """鼠标按下事件"""
        if event.button() == Qt.LeftButton:
            self.press_pos = event.globalPosition().toPoint()
    
    def mouseMoveEvent(self, event):
        """鼠标移动事件 - 拖动窗口"""
        if event.buttons() == Qt.LeftButton and self.parent_window:
            if not self.parent_window.isMaximized():
                current_pos = event.globalPosition().toPoint()
                window_pos = self.parent_window.pos()
                new_pos = window_pos + (current_pos - self.press_pos)
                self.parent_window.move(new_pos)
                self.press_pos = current_pos
    
    def mouseDoubleClickEvent(self, event):
        """双击标题栏 - 最大化/还原"""
        if event.button() == Qt.LeftButton:
            self.maximize_window()
