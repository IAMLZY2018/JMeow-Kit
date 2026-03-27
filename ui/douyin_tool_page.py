# -*- coding: utf-8 -*-
"""
抖音工具页面模块
"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QCheckBox, QTextEdit, QGroupBox, QMessageBox, QFileDialog,
    QComboBox
)
from PySide6.QtGui import QFont, QClipboard
from PySide6.QtCore import QEvent
import re

from dy.comment.config import OUTPUT_FILE
from .collector_thread import CollectorThread, log_print
from .settings_page import SettingsDialog
from .widgets import StatsProgressWidget


class UrlInputWithPaste(QLineEdit):
    """支持自动提取抖音链接的输入框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent_widget = parent
    
    def paste(self):
        """重写粘贴方法，自动提取链接"""
        clipboard = QClipboard()
        text = clipboard.text()
        
        # 尝试提取抖音链接
        extracted_url = self.extract_douyin_url(text)
        
        if extracted_url:
            self.setText(extracted_url)
        else:
            super().paste()
    
    def insertFromMimeData(self, source):
        """处理拖放和粘贴操作"""
        text = source.text()
        
        # 尝试提取抖音链接
        extracted_url = self.extract_douyin_url(text)
        
        if extracted_url:
            self.setText(extracted_url)
        else:
            super().insertFromMimeData(source)
    
    @staticmethod
    def extract_douyin_url(text):
        """从文本中提取抖音链接
        
        支持格式：
        - https://v.douyin.com/xxx/
        - https://www.douyin.com/video/xxx
        - https://www.douyin.com/note/xxx
        """
        # 抖音短链接（支持包含连字符、下划线等特殊字符）
        pattern1 = r'https://v\.douyin\.com/[a-zA-Z0-9\-_]+/?'
        match = re.search(pattern1, text)
        if match:
            return match.group(0)
        
        # 抖音视频链接
        pattern2 = r'https://www\.douyin\.com/video/\d+'
        match = re.search(pattern2, text)
        if match:
            return match.group(0)
        
        # 抖音图文链接
        pattern3 = r'https://www\.douyin\.com/note/\d+'
        match = re.search(pattern3, text)
        if match:
            return match.group(0)
        
        return None


class DouyinToolPage(QWidget):
    """抖音工具页面"""
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.collector_thread = None
        self.init_ui()
    
    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 输入区域
        input_group = QGroupBox("评论采集")
        input_layout = QVBoxLayout(input_group)
        input_layout.setSpacing(10)
        
        # URL输入
        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("视频链接:"))
        self.url_input = UrlInputWithPaste(self)
        self.url_input.setPlaceholderText("请输入抖音视频或图文链接，支持粘贴分享文本")
        url_layout.addWidget(self.url_input)
        input_layout.addLayout(url_layout)
        
        # 选项
        options_layout = QHBoxLayout()
        options_layout.setSpacing(20)
        
        # 子评论选项容器（用于控制间距）
        reply_option_layout = QHBoxLayout()
        reply_option_layout.setSpacing(5)  # 设置小间距
        
        self.collect_replies_cb = QCheckBox("采集子评论")
        self.collect_replies_cb.setChecked(self.config.get("COLLECT_REPLIES", False))
        reply_option_layout.addWidget(self.collect_replies_cb)
        
        # 添加提示符号
        tip_label = QLabel("ⓘ")
        tip_label.setToolTip("开启子评论采集速度会慢很多，非必要可以不开")
        tip_label.setStyleSheet("QLabel { color: #999; font-size: 14px; }")
        # 设置提示立即显示
        tip_label.setToolTipDuration(0)  # 0表示不自动隐藏
        reply_option_layout.addWidget(tip_label)
        
        options_layout.addLayout(reply_option_layout)
        
        self.headless_cb = QCheckBox("无头运行")
        self.headless_cb.setChecked(self.config.get("HEADLESS", False))
        options_layout.addWidget(self.headless_cb)
        
        # 数据保存格式选择
        options_layout.addWidget(QLabel("保存格式:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["CSV", "Excel", "JSON"])
        # 加载保存的格式配置
        saved_format = self.config.get("OUTPUT_FORMAT", "csv")
        format_index = {"csv": 0, "excel": 1, "json": 2}.get(saved_format.lower(), 0)
        self.format_combo.setCurrentIndex(format_index)
        self.format_combo.setFixedWidth(80)
        options_layout.addWidget(self.format_combo)
        
        # 更多设置按钮
        settings_btn = QPushButton("更多设置")
        settings_btn.clicked.connect(self.show_settings)
        options_layout.addWidget(settings_btn)
        
        options_layout.addStretch()
        input_layout.addLayout(options_layout)
        
        # 数据保存目录
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("保存目录:"))
        self.dir_input = QLineEdit()
        self.dir_input.setPlaceholderText("默认保存到当前目录")
        # 加载保存的目录配置
        saved_dir = self.config.get("OUTPUT_DIR", ".")
        self.dir_input.setText(saved_dir)
        dir_layout.addWidget(self.dir_input)
        
        self.dir_btn = QPushButton("选择目录")
        self.dir_btn.clicked.connect(self.select_output_dir)
        dir_layout.addWidget(self.dir_btn)
        
        self.open_dir_btn = QPushButton("打开目录")
        self.open_dir_btn.clicked.connect(self.open_output_dir)
        dir_layout.addWidget(self.open_dir_btn)
        
        input_layout.addLayout(dir_layout)
        
        # 按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.start_btn = QPushButton("开始采集")
        self.start_btn.clicked.connect(self.start_collect)
        btn_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("停止采集")
        self.stop_btn.clicked.connect(self.stop_collect)
        self.stop_btn.setEnabled(False)
        btn_layout.addWidget(self.stop_btn)
        
        btn_layout.addStretch()
        
        input_layout.addLayout(btn_layout)
        
        main_layout.addWidget(input_group)
        
        # 进度显示
        progress_group = QGroupBox("采集进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.stats_widget = StatsProgressWidget(self)
        progress_layout.addWidget(self.stats_widget)
        
        main_layout.addWidget(progress_group)
        
        # 日志区域
        log_group = QGroupBox("运行日志")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(200)
        log_layout.addWidget(self.log_text)
        
        main_layout.addWidget(log_group)
        
        # 添加弹性空间
        main_layout.addStretch()
    
    def show_settings(self):
        """显示设置对话框"""
        dialog = SettingsDialog(self.config, self)
        dialog.exec()
    
    def select_output_dir(self):
        """选择输出目录"""
        dir_path = QFileDialog.getExistingDirectory(
            self, "选择保存目录", 
            self.dir_input.text() if self.dir_input.text() != "." else ""
        )
        if dir_path:
            self.dir_input.setText(dir_path)
    
    def open_output_dir(self):
        """打开输出目录"""
        import os
        import subprocess
        
        output_dir = self.dir_input.text().strip() or "."
        output_path = Path(output_dir)
        
        # 如果目录不存在，创建它
        if not output_path.exists():
            output_path.mkdir(parents=True, exist_ok=True)
        
        # 打开目录
        if os.name == 'nt':  # Windows
            os.startfile(str(output_path.absolute()))
        elif os.name == 'posix':  # Linux/Mac
            subprocess.Popen(['xdg-open', str(output_path.absolute())])
    
    def start_collect(self):
        """开始采集"""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "警告", "请输入视频链接")
            return
        
        # 尝试提取抖音链接
        extracted_url = UrlInputWithPaste.extract_douyin_url(url)
        if extracted_url:
            url = extracted_url
            # 更新输入框显示提取后的链接
            self.url_input.setText(url)
        elif not url.startswith('http'):
            QMessageBox.warning(self, "警告", "请输入有效的抖音链接")
            return
        
        # 禁用开始按钮，启用停止按钮
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        # 获取采集模式、是否展开子评论、是否无头运行
        collect_mode = self.config.get("COLLECT_MODE", "fast")
        expand_replies = self.collect_replies_cb.isChecked()
        headless = self.headless_cb.isChecked()
        
        # 获取输出格式和目录
        output_format = self.format_combo.currentText().lower()
        output_dir = self.dir_input.text().strip() or "."
        
        # 保存配置到本地文件
        self.config.set("OUTPUT_FORMAT", output_format)
        self.config.set("OUTPUT_DIR", output_dir)
        self.config.set("COLLECT_REPLIES", expand_replies)
        self.config.set("HEADLESS", headless)
        self.config.save_config()
        
        # 更新配置
        import dy.comment.config as comment_config
        comment_config.OUTPUT_FORMAT = output_format
        comment_config.OUTPUT_DIR = output_dir
        
        # 创建采集线程
        self.collector_thread = CollectorThread(
            url, 
            self.config, 
            collect_mode,
            expand_replies,
            headless
        )
        self.collector_thread.log_signal.connect(self.append_log)
        self.collector_thread.progress_signal.connect(self.update_progress)
        self.collector_thread.total_signal.connect(self.update_total)
        self.collector_thread.finished_signal.connect(self.collect_finished)
        self.collector_thread.error_signal.connect(self.show_error_dialog)
        self.collector_thread.start()
    
    def show_error_dialog(self, error_msg):
        """显示错误对话框"""
        QMessageBox.warning(self, "提示", error_msg)
    
    def stop_collect(self):
        """停止采集"""
        if self.collector_thread:
            # 弹窗确认
            reply = QMessageBox.question(
                self, 
                "确认停止", 
                "确定要停止采集吗？\n已采集的数据将会保存。",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.collector_thread.stop()
                self.append_log(log_print("正在停止采集..."))
    
    def append_log(self, msg):
        """添加日志"""
        # 检查是否包含特殊标记，添加颜色
        if "📊 本次预计采集" in msg:
            msg = f'<span style="color: #ff4444; font-weight: bold;">{msg}</span>'
        elif "⚠️ 本次未开启子评论采集" in msg:
            msg = f'<span style="color: #ff8800;">{msg}</span>'
        
        self.log_text.append(msg)
    
    def update_progress(self, value):
        """更新进度 - value为已采集数量"""
        self.stats_widget.set_count(value)
        self.stats_widget.set_status(f"采集中...")
    
    def update_total(self, total):
        """更新总数"""
        self.stats_widget.set_total(total)
    
    def collect_finished(self, total):
        """采集完成"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.stats_widget.set_count(total)
        self.stats_widget.set_status(f"✅ 采集完成")
