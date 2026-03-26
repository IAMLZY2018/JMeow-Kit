# -*- coding: utf-8 -*-
"""
激活管理器 - 实现无感验证逻辑
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple
from PySide6.QtCore import QThread, Signal

from api_service import APIService
from device_manager import DeviceManager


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


class ActivationManager:
    """激活管理器"""
    
    ACTIVATION_FILE = "activation.json"
    
    def __init__(self):
        self.device_id = DeviceManager.get_device_id()
        self.device_user_name = DeviceManager.get_device_user_name()
    
    def get_activation_file_path(self) -> Path:
        """获取激活信息文件路径"""
        user_dir = Path.home() / ".jmeow_kit"
        user_dir.mkdir(exist_ok=True)
        return user_dir / self.ACTIVATION_FILE
    
    def load_saved_activation(self) -> Tuple[Optional[str], Optional[str]]:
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
    
    def verify_activation_code(self, code: str) -> dict:
        """
        验证激活码（同步）
        
        Args:
            code: 激活码
            
        Returns:
            验证结果
        """
        return APIService.verify_activation_code(self.device_id, code, self.device_user_name)
    
    def auto_verify(self) -> Tuple[bool, Optional[str]]:
        """
        自动验证本地激活码（无感验证）
        
        Returns:
            (是否验证成功, 错误信息)
        """
        saved_code, saved_expire_time = self.load_saved_activation()
        
        if not saved_code:
            return False, "未找到本地激活码"
        
        # 调用接口验证
        result = self.verify_activation_code(saved_code)
        
        if result.get("code") != 200:
            msg = result.get("msg", "验证失败")
            return False, f"激活码验证失败: {msg}"
        
        # 检查是否过期
        data = result.get("data", {})
        expire_time = data.get("expireTime", "")
        
        if self.check_activation_expired(expire_time):
            return False, "激活码已过期"
        
        # 验证成功，更新本地过期时间
        self.save_activation(saved_code, expire_time)
        return True, None
