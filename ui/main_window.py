# -*- coding: utf-8 -*-
"""
主窗口模块
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QFrame, QMenu, QLabel
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QFont

from .config_manager import Config
from .douyin_tool_page import DouyinToolPage
from .short_video_tool_page import ShortVideoToolPage
from .transcription_tool_page import TranscriptionToolPage
from .title_bar import TitleBar


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.config = Config()
        self.init_ui()
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        # 关闭无头浏览器
        from dy.comment.browser.edge_manager import close_headless_browser
        close_headless_browser()
        
        # 接受关闭事件
        event.accept()
    
    def init_ui(self):
        self.setWindowTitle("JMeow自媒体助手")
        self.setMinimumSize(900, 650)
        
        # 隐藏系统标题栏
        self.setWindowFlags(Qt.FramelessWindowHint)
        
        # 设置窗口背景透明，避免多层背景
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        
        # 主框（包含所有内容）- 使用样式表实现圆角
        main_frame = QFrame()
        main_frame.setObjectName("mainFrame")
        main_frame.setStyleSheet("""
            #mainFrame {
                border: 1px solid #999999;
                border-radius: 8px;
                background-color: white;
            }
        """)
        self.setCentralWidget(main_frame)
        
        frame_layout = QVBoxLayout(main_frame)
        frame_layout.setContentsMargins(0, 0, 0, 0)
        frame_layout.setSpacing(0)
        
        # 自定义标题栏
        self.title_bar = TitleBar(self)
        frame_layout.addWidget(self.title_bar)
        
        # 内容区域
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 15, 20, 20)
        content_layout.setSpacing(15)
        
        # 导航栏
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(10)
        
        # 导航按钮
        self.douyin_btn = QPushButton("抖音评论采集")
        self.douyin_btn.setCheckable(True)
        self.douyin_btn.setChecked(True)
        self.douyin_btn.clicked.connect(lambda: self.switch_page(0))
        nav_layout.addWidget(self.douyin_btn)
        
        self.short_video_btn = QPushButton("下载工具")
        self.short_video_btn.setCheckable(True)
        self.short_video_btn.clicked.connect(lambda: self.switch_page(1))
        nav_layout.addWidget(self.short_video_btn)
        
        self.transcription_btn = QPushButton("文案识别")
        self.transcription_btn.setCheckable(True)
        self.transcription_btn.clicked.connect(lambda: self.switch_page(2))
        nav_layout.addWidget(self.transcription_btn)
        
        nav_layout.addStretch()
        
        # 帮助菜单
        self.help_btn = QPushButton("帮助")
        self.help_btn.setFixedHeight(30)
        
        # 创建下拉菜单
        help_menu = QMenu(self.help_btn)
        help_menu.setStyleSheet("""
            QMenu {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #0078d4;
                color: white;
            }
        """)
        
        # 添加"联系客服"菜单项
        contact_action = QAction("联系客服", self)
        contact_action.triggered.connect(self.show_contact_dialog)
        help_menu.addAction(contact_action)
        
        self.help_btn.setMenu(help_menu)
        nav_layout.addWidget(self.help_btn)
        
        content_layout.addLayout(nav_layout)
        
        # 页面容器
        self.page_stack = QStackedWidget()
        
        # 抖音工具页面
        self.douyin_page = DouyinToolPage(self.config)
        self.page_stack.addWidget(self.douyin_page)
        
        # 短视频工具页面
        self.short_video_page = ShortVideoToolPage()
        self.page_stack.addWidget(self.short_video_page)
        
        # 转写工具页面
        self.transcription_page = TranscriptionToolPage()
        self.page_stack.addWidget(self.transcription_page)
        
        content_layout.addWidget(self.page_stack)
        
        # 底部联系客服提示
        footer_widget = QWidget()
        footer_widget.setFixedHeight(30)
        footer_layout = QHBoxLayout(footer_widget)
        footer_layout.setContentsMargins(0, 0, 0, 0)
        footer_layout.addStretch()

        self.contact_hint_label = QLabel("更多定制需求，异常反馈，联系客服")
        self.contact_hint_label.setFont(QFont("Microsoft YaHei", 10))
        self.contact_hint_label.setStyleSheet("""
            QLabel {
                color: #999999;
                text-decoration: none;
            }
            QLabel:hover {
                color: #0078d4;
                text-decoration: underline;
                cursor: pointer;
            }
        """)
        self.contact_hint_label.setCursor(Qt.PointingHandCursor)
        self.contact_hint_label.mousePressEvent = lambda event: self.show_contact_dialog()
        footer_layout.addWidget(self.contact_hint_label)

        content_layout.addWidget(footer_widget)
        
        frame_layout.addWidget(content_widget)
    
    def switch_page(self, index):
        """切换页面"""
        self.douyin_btn.setChecked(index == 0)
        self.short_video_btn.setChecked(index == 1)
        self.transcription_btn.setChecked(index == 2)
        self.page_stack.setCurrentIndex(index)
    
    def show_contact_dialog(self):
        """显示联系客服对话框"""
        from contact_dialog import ContactDialog
        dialog = ContactDialog(parent=self)
        dialog.exec()
