# -*- coding: utf-8 -*-
"""
版本更新检查对话框
"""
import json
import webbrowser
from pathlib import Path
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, 
    QFrame, QMessageBox, QHBoxLayout
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from api_service import APIService
from device_manager import DeviceManager


class CheckUpdateThread(QThread):
    """检查更新线程"""
    finished_signal = Signal(dict)
    
    def __init__(self, platform: str):
        super().__init__()
        self.platform = platform
    
    def run(self):
        result = APIService.get_latest_version(self.platform)
        self.finished_signal.emit(result)


class UpdateDialog(QDialog):
    """版本更新对话框"""
    
    SKIP_UPDATE_FILE = "skip_update.json"
    
    def __init__(self, current_version: str = "1.0.0", parent=None):
        super().__init__(parent)
        self.current_version = current_version
        self.platform = DeviceManager.get_platform()
        self.update_info = None
        self.init_ui()
    
    def get_skip_update_file_path(self) -> Path:
        """获取跳过更新信息文件路径"""
        user_dir = Path.home() / ".jmeow_kit"
        user_dir.mkdir(exist_ok=True)
        return user_dir / self.SKIP_UPDATE_FILE
    
    def load_skip_version(self) -> str:
        """
        加载跳过的版本号
        
        Returns:
            跳过的版本号，如果没有则返回空字符串
        """
        try:
            file_path = self.get_skip_update_file_path()
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get("skip_version", "")
        except Exception:
            pass
        return ""
    
    def save_skip_version(self, version: str):
        """
        保存跳过的版本号
        
        Args:
            version: 要跳过的版本号
        """
        try:
            file_path = self.get_skip_update_file_path()
            data = {"skip_version": version}
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f)
        except Exception:
            pass
    
    def compare_versions(self, version1: str, version2: str) -> int:
        """
        比较两个版本号
        
        Args:
            version1: 版本号1
            version2: 版本号2
            
        Returns:
            1: version1 > version2
            0: version1 == version2
            -1: version1 < version2
        """
        try:
            v1_parts = [int(x) for x in version1.split('.')]
            v2_parts = [int(x) for x in version2.split('.')]
            
            # 补齐版本号长度
            max_len = max(len(v1_parts), len(v2_parts))
            v1_parts.extend([0] * (max_len - len(v1_parts)))
            v2_parts.extend([0] * (max_len - len(v2_parts)))
            
            for i in range(max_len):
                if v1_parts[i] > v2_parts[i]:
                    return 1
                elif v1_parts[i] < v2_parts[i]:
                    return -1
            return 0
        except Exception:
            return 0
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("检查更新")
        self.setFixedSize(450, 320)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setModal(True)  # 设置为模态对话框
        
        # 主框
        main_frame = QFrame()
        main_frame.setObjectName("mainFrame")
        main_frame.setStyleSheet("""
            #mainFrame {
                border: 1px solid #999999;
                border-radius: 8px;
                background-color: white;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(main_frame)
        
        frame_layout = QVBoxLayout(main_frame)
        frame_layout.setContentsMargins(20, 20, 20, 20)
        frame_layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("检查更新")
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        frame_layout.addWidget(title_label)
        
        # 内容区域
        self.content_label = QLabel("正在检查更新...")
        self.content_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.content_label.setWordWrap(True)
        self.content_label.setStyleSheet("font-size: 13px; line-height: 1.5;")
        self.content_label.setMinimumHeight(150)
        frame_layout.addWidget(self.content_label)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        # 联系客服按钮
        self.contact_btn = QPushButton("联系客服")
        self.contact_btn.setFixedHeight(35)
        self.contact_btn.setStyleSheet("""
            QPushButton {
                background-color: #f0f0f0;
                border: none;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        self.contact_btn.clicked.connect(self.show_contact_dialog)
        
        # 跳过更新按钮（非强制更新时显示）
        self.skip_btn = QPushButton("继续使用且不再提醒")
        self.skip_btn.setFixedHeight(35)
        self.skip_btn.setStyleSheet("""
            QPushButton {
                background-color: #f0f0f0;
                border: none;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        self.skip_btn.clicked.connect(self.skip_update)
        self.skip_btn.setVisible(False)
        
        # 更新按钮
        self.update_btn = QPushButton("立即更新")
        self.update_btn.setFixedHeight(35)
        self.update_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #006cbd;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.update_btn.clicked.connect(self.download_update)
        self.update_btn.setVisible(False)
        
        # 关闭按钮
        self.close_btn = QPushButton("关闭")
        self.close_btn.setFixedHeight(35)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f0f0f0;
                border: none;
                border-radius: 4px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        self.close_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.contact_btn)
        btn_layout.addWidget(self.skip_btn)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.close_btn)
        frame_layout.addLayout(btn_layout)
        
        # 启动检查
        self.check_update()
    
    def showEvent(self, event):
        """显示事件 - 将对话框居中显示在父窗口"""
        super().showEvent(event)
        if self.parent():
            parent_rect = self.parent().geometry()
            dialog_rect = self.geometry()
            x = parent_rect.x() + (parent_rect.width() - dialog_rect.width()) // 2
            y = parent_rect.y() + (parent_rect.height() - dialog_rect.height()) // 2
            self.move(x, y)
    
    def show_contact_dialog(self):
        """显示联系客服对话框"""
        from contact_dialog import ContactDialog
        dialog = ContactDialog(parent=self)
        dialog.exec()
    
    def check_update(self):
        """检查更新"""
        self.check_thread = CheckUpdateThread(self.platform)
        self.check_thread.finished_signal.connect(self.on_check_finished)
        self.check_thread.start()
    
    def on_check_finished(self, result: dict):
        """检查完成回调"""
        if result.get("code") == 200:
            data = result.get("data", {})
            self.update_info = data
            
            latest_version = data.get("version", "")
            force_update = data.get("forceUpdate", False)
            update_content = data.get("updateContent", "")
            publish_time = data.get("publishTime", "")
            
            # 比较版本号是否匹配
            if latest_version == self.current_version:
                # 版本号匹配，当前已是最新版本
                content = "当前已是最新版本！\n\n"
                content += f"当前版本: {self.current_version}\n"
                content += f"发布时间: {publish_time}\n\n"
                content += f"更新内容:\n{update_content}\n"
                self.content_label.setText(content)
            else:
                # 版本号不匹配，提示更新
                # 检查是否跳过此版本
                skip_version = self.load_skip_version()
                if skip_version == latest_version and not force_update:
                    # 用户选择跳过此版本且非强制更新，直接关闭
                    self.accept()
                    return
                
                # 显示更新信息
                content = f"发现新版本: {latest_version}\n"
                content += f"当前版本: {self.current_version}\n\n"
                content += f"发布时间: {publish_time}\n\n"
                content += f"更新内容:\n{update_content}\n"
                
                if force_update:
                    content += "\n⚠️ 此版本需要强制更新"
                
                self.content_label.setText(content)
                self.update_btn.setVisible(True)
                
                if force_update:
                    # 强制更新：只显示更新按钮
                    self.skip_btn.setVisible(False)
                    self.close_btn.setVisible(False)
                else:
                    # 非强制更新：显示跳过和更新按钮
                    self.skip_btn.setVisible(True)
                    self.close_btn.setVisible(False)
        else:
            msg = result.get("msg", "检查更新失败")
            self.content_label.setText(f"检查更新失败: {msg}")
    
    def skip_update(self):
        """跳过此版本更新"""
        if self.update_info:
            latest_version = self.update_info.get("version", "")
            self.save_skip_version(latest_version)
        self.accept()
    
    def download_update(self):
        """下载更新"""
        if self.update_info:
            download_url = self.update_info.get("downloadUrl", "")
            if download_url:
                webbrowser.open(download_url)
            else:
                QMessageBox.warning(self, "错误", "未找到下载地址")
