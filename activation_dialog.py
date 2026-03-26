# -*- coding: utf-8 -*-
"""
激活验证对话框 - 仅在验证失败时显示
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from api_service import APIService
from device_manager import DeviceManager
from activation_manager import ActivationManager


class VerifyThread(QThread):
    """验证激活码线程"""
    finished_signal = Signal(dict)
    
    def __init__(self, device_id: str, code: str, device_user_name: str = ""):
        super().__init__()
        self.device_id = device_id
        self.code = code
        self.device_user_name = device_user_name
    
    def run(self):
        result = APIService.verify_activation_code(self.device_id, self.code, self.device_user_name)
        self.finished_signal.emit(result)


class ActivationDialog(QDialog):
    """激活验证对话框"""
    
    def __init__(self, error_msg: str = "", parent=None):
        super().__init__(parent)
        self.device_id = DeviceManager.get_device_id()
        self.device_user_name = DeviceManager.get_device_user_name()
        self.activation_manager = ActivationManager()
        self.verification_result = None
        self.error_msg = error_msg
        self.init_ui()
    
    def get_activation_file_path(self) -> Path:
        """获取激活信息文件路径"""
        user_dir = Path.home() / ".jmeow_kit"
        user_dir.mkdir(exist_ok=True)
        return user_dir / self.ACTIVATION_FILE
    
    def load_saved_activation(self) -> tuple:
        """
        加载本地保存的激活信息
        
        Returns:
            (激活码, 过期时间) 或 (None, None)
        """
        try:
            file_path = self.get_activation_file_path()
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    code = data.get("code", "")
                    expire_time_str = data.get("expireTime", "")
                    return code, expire_time_str
        except Exception:
            pass
        return None, None
    
    def save_activation(self, code: str, expire_time: str):
        """
        保存激活信息到本地
        
        Args:
            code: 激活码
            expire_time: 过期时间
        """
        try:
            file_path = self.get_activation_file_path()
            data = {
                "code": code,
                "expireTime": expire_time
            }
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f)
        except Exception:
            pass
    
    def check_activation_expired(self, expire_time_str: str) -> bool:
        """
        检查激活是否过期
        
        Args:
            expire_time_str: 过期时间字符串
            
        Returns:
            True表示已过期，False表示未过期
        """
        try:
            if not expire_time_str:
                return True
            
            # 尝试解析过期时间
            expire_time = datetime.fromisoformat(expire_time_str.replace('Z', '+00:00'))
            now = datetime.now(expire_time.tzinfo)
            return now > expire_time
        except Exception:
            return True
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("激活验证")
        self.setFixedSize(400, 220)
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
        title_label = QLabel("请输入激活码")
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        frame_layout.addWidget(title_label)
        
        # 错误提示（如果有）
        if self.error_msg:
            error_label = QLabel(self.error_msg)
            error_label.setStyleSheet("color: #d13438; font-size: 12px;")
            error_label.setAlignment(Qt.AlignCenter)
            error_label.setWordWrap(True)
            frame_layout.addWidget(error_label)
        
        # 激活码输入框
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("请输入激活码")
        self.code_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #cccccc;
                border-radius: 4px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #0078d4;
            }
        """)
        frame_layout.addWidget(self.code_input)
        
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
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setFixedHeight(35)
        self.cancel_btn.setStyleSheet("""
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
        self.cancel_btn.clicked.connect(self.reject)
        
        self.verify_btn = QPushButton("验证")
        self.verify_btn.setFixedHeight(35)
        self.verify_btn.setStyleSheet("""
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
        self.verify_btn.clicked.connect(self.verify_code)
        
        btn_layout.addWidget(self.contact_btn)
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addWidget(self.verify_btn)
        frame_layout.addLayout(btn_layout)
        
        # 提示标签
        self.tip_label = QLabel("")
        self.tip_label.setStyleSheet("color: #d13438; font-size: 12px;")
        self.tip_label.setAlignment(Qt.AlignCenter)
        frame_layout.addWidget(self.tip_label)
    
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
    
    def verify_code(self):
        """验证激活码"""
        code = self.code_input.text().strip()
        
        if not code:
            self.tip_label.setText("请输入激活码")
            return
        
        # 禁用按钮
        self.verify_btn.setEnabled(False)
        self.verify_btn.setText("验证中...")
        self.tip_label.setText("")
        
        # 启动验证线程
        self.verify_thread = VerifyThread(self.device_id, code, self.device_user_name)
        self.verify_thread.finished_signal.connect(self.on_verify_finished)
        self.verify_thread.start()
    
    def on_verify_finished(self, result: dict):
        """验证完成回调"""
        self.verify_btn.setEnabled(True)
        self.verify_btn.setText("验证")
        
        if result.get("code") == 200:
            data = result.get("data", {})
            expire_time = data.get("expireTime", "")
            
            # 检查是否过期
            if not self.activation_manager.check_activation_expired(expire_time):
                # 未过期，保存激活码
                code = self.code_input.text().strip()
                self.activation_manager.save_activation(code, expire_time)
                
                self.verification_result = result
                QMessageBox.information(self, "成功", "激活验证成功！")
                self.accept()
            else:
                # 已过期
                self.tip_label.setText("激活码已过期")
        else:
            msg = result.get("msg", "验证失败")
            self.tip_label.setText(f"验证失败: {msg}")
