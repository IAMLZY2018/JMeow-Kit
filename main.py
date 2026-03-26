# -*- coding: utf-8 -*-
"""
JMeow Kit - 主程序入口
"""
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QThread, Signal, QTimer, QObject

from ui.main_window import MainWindow
from activation_dialog import ActivationDialog
from activation_manager import ActivationManager
from update_dialog import UpdateDialog
from api_service import APIService
from device_manager import DeviceManager


class ApiCallThread(QThread):
    """API调用线程"""
    finished_signal = Signal(dict)
    
    def __init__(self, device_id: str, platform: str, check_activation: bool = False):
        super().__init__()
        self.device_id = device_id
        self.platform = platform
        self.check_activation = check_activation  # 是否检查激活状态
    
    def run(self):
        # 1. 记录用户活跃
        APIService.record_user_active(self.device_id, "open_app")
        
        # 2. 验证激活码（如果有本地激活码）
        activation_manager = ActivationManager()
        saved_code, _ = activation_manager.load_saved_activation()
        
        activation_result = None
        if saved_code:
            activation_result = APIService.verify_activation_code(
                self.device_id, 
                saved_code, 
                DeviceManager.get_device_user_name()
            )
        
        # 3. 检查更新
        APIService.get_latest_version(self.platform)
        
        # 返回激活验证结果
        result = {
            "check_activation": self.check_activation,
            "activation_result": activation_result
        }
        self.finished_signal.emit(result)


class ActivationController(QObject):
    """激活控制器 - 管理激活验证流程"""
    
    def __init__(self, window, device_id):
        super().__init__()
        self.window = window
        self.device_id = device_id
        self.platform = DeviceManager.get_platform()
        self.active_thread = None  # 保持线程引用
        self.api_thread = None  # 定时API调用线程
        self.timer = None  # 定时器
    
    def check_activation(self):
        """检查激活状态"""
        # 无感验证：自动验证本地激活码
        activation_manager = ActivationManager()
        success, error_msg = activation_manager.auto_verify()
        
        if not success:
            # 验证失败，在主窗口内显示激活对话框
            activation_dialog = ActivationDialog(error_msg=error_msg if error_msg else "", parent=self.window)
            if activation_dialog.exec() != ActivationDialog.Accepted:
                # 用户取消激活，退出程序
                sys.exit(0)
                return
            
            # 激活成功后，检查更新
            update_dialog = UpdateDialog(current_version="1.0.0", parent=self.window)
            update_dialog.exec()
        
        # 记录用户活跃 (open_app事件)
        self.active_thread = ApiCallThread(self.device_id, self.platform, check_activation=False)
        self.active_thread.start()
        
        # 启动定时器，每5分钟调用一次
        self.start_periodic_api_call()
    
    def start_periodic_api_call(self):
        """启动定时API调用"""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.periodic_api_call)
        self.timer.start(5 * 60 * 1000)  # 5分钟 = 5 * 60 * 1000 毫秒
    
    def periodic_api_call(self):
        """定时API调用"""
        self.api_thread = ApiCallThread(self.device_id, self.platform, check_activation=True)
        self.api_thread.finished_signal.connect(self.on_periodic_api_finished)
        self.api_thread.start()
    
    def on_periodic_api_finished(self, result: dict):
        """定时API调用完成回调"""
        if result.get("check_activation"):
            activation_result = result.get("activation_result")
            
            if activation_result:
                # 检查激活码是否验证失败或过期
                if activation_result.get("code") != 200:
                    # 验证失败，显示激活对话框
                    error_msg = activation_result.get("msg", "激活码验证失败")
                    self.show_activation_dialog(error_msg)
                else:
                    # 验证成功，检查是否过期
                    data = activation_result.get("data", {})
                    expire_time = data.get("expireTime", "")
                    
                    activation_manager = ActivationManager()
                    if activation_manager.check_activation_expired(expire_time):
                        # 激活码已过期
                        self.show_activation_dialog("激活码已过期")
    
    def show_activation_dialog(self, error_msg: str):
        """显示激活对话框"""
        activation_dialog = ActivationDialog(error_msg=error_msg, parent=self.window)
        if activation_dialog.exec() != ActivationDialog.Accepted:
            # 用户取消激活，退出程序
            sys.exit(0)


def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 获取设备ID
    device_id = DeviceManager.get_device_id()
    
    # 1. 先显示主窗口
    window = MainWindow()
    window.show()
    
    # 2. 创建激活控制器
    controller = ActivationController(window, device_id)
    
    # 3. 延迟执行激活验证（让窗口先显示出来）
    QTimer.singleShot(100, controller.check_activation)
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
