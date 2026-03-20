# -*- coding: utf-8 -*-
"""
抖音工具页面模块
"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QCheckBox, QTextEdit, QGroupBox, QMessageBox, QFileDialog,
    QProgressBar
)
from PySide6.QtGui import QFont

from dy.comment.config import OUTPUT_FILE
from .collector_thread import CollectorThread, log_print
from .settings_page import SettingsDialog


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
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("请输入抖音视频或图文链接")
        url_layout.addWidget(self.url_input)
        input_layout.addLayout(url_layout)
        
        # 选项
        self.collect_replies_cb = QCheckBox("采集子评论")
        self.collect_replies_cb.setChecked(True)
        input_layout.addWidget(self.collect_replies_cb)
        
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
        
        self.export_btn = QPushButton("导出CSV")
        self.export_btn.clicked.connect(self.export_csv)
        btn_layout.addWidget(self.export_btn)
        
        settings_btn = QPushButton("设置")
        settings_btn.clicked.connect(self.show_settings)
        btn_layout.addWidget(settings_btn)
        
        btn_layout.addStretch()
        
        input_layout.addLayout(btn_layout)
        
        main_layout.addWidget(input_group)
        
        # 进度显示
        progress_group = QGroupBox("进度")
        progress_layout = QVBoxLayout(progress_group)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("等待开始...")
        progress_layout.addWidget(self.progress_label)
        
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
    
    def start_collect(self):
        """开始采集"""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "警告", "请输入视频链接")
            return
        
        # 禁用开始按钮，启用停止按钮
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        # 获取采集模式和是否展开子评论
        collect_mode = self.config.get("COLLECT_MODE", "fast")
        expand_replies = self.collect_replies_cb.isChecked()
        
        # 创建采集线程
        self.collector_thread = CollectorThread(
            url, 
            self.config, 
            collect_mode,
            expand_replies
        )
        self.collector_thread.log_signal.connect(self.append_log)
        self.collector_thread.progress_signal.connect(self.update_progress)
        self.collector_thread.finished_signal.connect(self.collect_finished)
        self.collector_thread.start()
    
    def stop_collect(self):
        """停止采集"""
        if self.collector_thread:
            self.collector_thread.stop()
            self.append_log(log_print("正在停止采集..."))
    
    def export_csv(self):
        """导出CSV"""
        # 检查是否有采集结果文件
        if not Path(OUTPUT_FILE).exists():
            QMessageBox.warning(self, "警告", "没有可导出的数据，请先采集评论")
            return
        
        # 选择保存路径
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存CSV文件", "douyin_comments.csv", "CSV文件 (*.csv)"
        )
        
        if file_path:
            try:
                # 复制文件
                import shutil
                shutil.copy(OUTPUT_FILE, file_path)
                self.append_log(log_print(f"✅ 导出文件: {file_path}"))
                QMessageBox.information(self, "成功", f"文件已保存到: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {e}")
    
    def append_log(self, msg):
        """添加日志"""
        self.log_text.append(msg)
    
    def update_progress(self, value):
        """更新进度"""
        self.progress_bar.setValue(value)
        self.progress_label.setText(f"进度: {value}%")
    
    def collect_finished(self, total):
        """采集完成"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setValue(100)
        self.progress_label.setText(f"完成: 共采集 {total} 条评论")
