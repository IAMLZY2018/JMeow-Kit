# -*- coding: utf-8 -*-
"""
Apple风格UI组件库
模仿iPadOS 18的Glassmorphism设计风格
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QGraphicsDropShadowEffect,
    QSizePolicy
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QFont


class GlassCard(QFrame):
    """玻璃拟态卡片组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._opacity = 0.85
        self._blur_radius = 20
        self._border_radius = 16
        
        self.init_style()
    
    def init_style(self):
        """初始化样式"""
        self.setStyleSheet(f"""
            GlassCard {{
                background-color: rgba(255, 255, 255, {self._opacity});
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: {self._border_radius}px;
            }}
        """)
        
        # 添加阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        # 设置大小策略
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


class IOSButton(QPushButton):
    """iOS风格按钮"""
    
    def __init__(self, text="", style_type="default", parent=None):
        super().__init__(text, parent)
        self.style_type = style_type
        self._opacity = 1.0
        
        self.init_style()
        self.setup_animation()
    
    def init_style(self):
        """初始化样式"""
        styles = {
            "default": """
                QPushButton {
                    background-color: rgba(0, 122, 255, 0.1);
                    color: #007AFF;
                    border: none;
                    border-radius: 12px;
                    padding: 12px 24px;
                    font-size: 15px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: rgba(0, 122, 255, 0.2);
                }
                QPushButton:pressed {
                    background-color: rgba(0, 122, 255, 0.3);
                }
            """,
            "primary": """
                QPushButton {
                    background-color: #007AFF;
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 12px 24px;
                    font-size: 15px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: #0051D5;
                }
                QPushButton:pressed {
                    background-color: #003D9C;
                }
            """,
            "success": """
                QPushButton {
                    background-color: #34C759;
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 12px 24px;
                    font-size: 15px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: #248A3D;
                }
                QPushButton:pressed {
                    background-color: #1B7F31;
                }
            """,
            "danger": """
                QPushButton {
                    background-color: #FF3B30;
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 12px 24px;
                    font-size: 15px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: #D70015;
                }
                QPushButton:pressed {
                    background-color: #A8000D;
                }
            """,
            "ghost": """
                QPushButton {
                    background-color: transparent;
                    color: #007AFF;
                    border: none;
                    border-radius: 12px;
                    padding: 12px 24px;
                    font-size: 15px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: rgba(0, 122, 255, 0.1);
                }
                QPushButton:pressed {
                    background-color: rgba(0, 122, 255, 0.2);
                }
            """
        }
        
        self.setStyleSheet(styles.get(self.style_type, styles["default"]))
        self.setCursor(Qt.PointingHandCursor)
    
    def setup_animation(self):
        """设置动画"""
        self._animation = QPropertyAnimation(self, b"opacity")
        self._animation.setDuration(200)
        self._animation.setEasingCurve(QEasingCurve.InOutQuad)
    
    def get_opacity(self):
        return self._opacity
    
    def set_opacity(self, value):
        self._opacity = value
        self.update()
    
    opacity = Property(float, get_opacity, set_opacity)


class SidebarItem(QPushButton):
    """侧边栏项目"""
    
    clicked_with_data = Signal(str)
    
    def __init__(self, icon_text="", label_text="", item_id="", parent=None):
        super().__init__(parent)
        self.item_id = item_id
        self._is_active = False
        
        self.setup_ui(icon_text, label_text)
        self.init_style()
    
    def setup_ui(self, icon_text, label_text):
        """设置UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # 图标
        icon_label = QLabel(icon_text)
        icon_label.setStyleSheet("""
            QLabel {
                font-size: 20px;
                color: #007AFF;
            }
        """)
        layout.addWidget(icon_label)
        
        # 文字
        text_label = QLabel(label_text)
        text_label.setStyleSheet("""
            QLabel {
                font-size: 15px;
                color: #1C1C1E;
            }
        """)
        layout.addWidget(text_label)
        layout.addStretch()
        
        self.setLayout(layout)
        self.setFixedHeight(48)
    
    def init_style(self):
        """初始化样式"""
        self.update_style()
        self.setCursor(Qt.PointingHandCursor)
    
    def set_active(self, active):
        """设置激活状态"""
        self._is_active = active
        self.update_style()
    
    def update_style(self):
        """更新样式"""
        if self._is_active:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(0, 122, 255, 0.1);
                    border: none;
                    border-radius: 12px;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    border-radius: 12px;
                }
                QPushButton:hover {
                    background-color: rgba(0, 0, 0, 0.05);
                }
            """)
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        super().mousePressEvent(event)
        self.clicked_with_data.emit(self.item_id)


class StatusLabel(QLabel):
    """状态标签"""
    
    def __init__(self, text="", status="default", parent=None):
        super().__init__(text, parent)
        self.status = status
        self.init_style()
    
    def init_style(self):
        """初始化样式"""
        styles = {
            "success": """
                QLabel {
                    background-color: rgba(52, 199, 89, 0.1);
                    color: #34C759;
                    border-radius: 8px;
                    padding: 4px 12px;
                    font-size: 13px;
                    font-weight: 500;
                }
            """,
            "warning": """
                QLabel {
                    background-color: rgba(255, 149, 0, 0.1);
                    color: #FF9500;
                    border-radius: 8px;
                    padding: 4px 12px;
                    font-size: 13px;
                    font-weight: 500;
                }
            """,
            "error": """
                QLabel {
                    background-color: rgba(255, 59, 48, 0.1);
                    color: #FF3B30;
                    border-radius: 8px;
                    padding: 4px 12px;
                    font-size: 13px;
                    font-weight: 500;
                }
            """,
            "default": """
                QLabel {
                    background-color: rgba(142, 142, 147, 0.1);
                    color: #8E8E93;
                    border-radius: 8px;
                    padding: 4px 12px;
                    font-size: 13px;
                    font-weight: 500;
                }
            """
        }
        
        self.setStyleSheet(styles.get(self.status, styles["default"]))


class SectionHeader(QLabel):
    """分组标题"""
    
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("""
            QLabel {
                color: #8E8E93;
                font-size: 13px;
                font-weight: 600;
                padding: 0px 0px 8px 16px;
            }
        """)
