# -*- coding: utf-8 -*-
"""
API服务模块 - 封装与服务器交互的接口
"""
import requests
from typing import Optional, Dict, Any
from datetime import datetime


class APIService:
    """API服务类"""
    
    BASE_URL = "https://www.feijimiao.cn"
    APP_CODE = "JMeow-Kit"
    
    @staticmethod
    def record_user_active(device_id: str, event: str) -> Dict[str, Any]:
        """
        记录用户活跃
        
        Args:
            device_id: 设备ID
            event: 事件类型 (open_app / login)
            
        Returns:
            响应数据
        """
        url = f"{APIService.BASE_URL}/api/user/active"
        data = {
            "appCode": APIService.APP_CODE,
            "deviceId": device_id,
            "event": event
        }
        
        try:
            response = requests.post(url, json=data, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": 500, "msg": str(e), "data": None}
    
    @staticmethod
    def verify_activation_code(device_id: str, code: str, device_user_name: str = "") -> Dict[str, Any]:
        """
        验证激活码
        
        Args:
            device_id: 设备ID
            code: 激活码
            device_user_name: 设备用户名（选填）
            
        Returns:
            响应数据，包含expireTime
        """
        url = f"{APIService.BASE_URL}/api/user/activation/verify"
        data = {
            "appCode": APIService.APP_CODE,
            "code": code,
            "deviceId": device_id,
            "deviceUserName": device_user_name
        }
        
        try:
            response = requests.post(url, json=data, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": 500, "msg": str(e), "data": None}
    
    @staticmethod
    def get_latest_version(platform: str) -> Dict[str, Any]:
        """
        获取应用最新版本信息
        
        Args:
            platform: 平台标识 (windows / mac / linux)
            
        Returns:
            响应数据，包含版本信息
        """
        url = f"{APIService.BASE_URL}/api/user/app/latest"
        data = {
            "appCode": APIService.APP_CODE,
            "platform": platform
        }
        
        try:
            response = requests.post(url, json=data, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": 500, "msg": str(e), "data": None}
