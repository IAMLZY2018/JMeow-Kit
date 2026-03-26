# -*- coding: utf-8 -*-
"""
设备管理模块 - 生成和管理设备唯一标识
"""
import os
import json
import platform
import hashlib
import uuid
from pathlib import Path


class DeviceManager:
    """设备管理类"""
    
    DEVICE_ID_FILE = "device_info.json"
    
    @staticmethod
    def get_device_id() -> str:
        """
        获取设备ID，如果不存在则生成并保存
        
        Returns:
            设备唯一标识
        """
        # 获取用户目录
        user_dir = Path.home() / ".jmeow_kit"
        user_dir.mkdir(exist_ok=True)
        
        device_file = user_dir / DeviceManager.DEVICE_ID_FILE
        
        # 如果文件存在，读取设备ID
        if device_file.exists():
            try:
                with open(device_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get("device_id", "")
            except Exception:
                pass
        
        # 生成新的设备ID
        device_id = DeviceManager._generate_device_id()
        
        # 保存到文件
        try:
            with open(device_file, 'w', encoding='utf-8') as f:
                json.dump({"device_id": device_id}, f)
        except Exception:
            pass
        
        return device_id
    
    @staticmethod
    def _generate_device_id() -> str:
        """
        根据设备特征生成唯一指纹
        
        Returns:
            设备唯一标识
        """
        # 收集设备特征
        features = []
        
        # 1. 机器名
        try:
            features.append(platform.node())
        except Exception:
            pass
        
        # 2. 系统信息
        try:
            features.append(platform.system())
            features.append(platform.release())
            features.append(platform.version())
        except Exception:
            pass
        
        # 3. CPU信息
        try:
            features.append(platform.processor())
        except Exception:
            pass
        
        # 4. MAC地址
        try:
            mac = uuid.getnode()
            features.append(str(mac))
        except Exception:
            pass
        
        # 5. 用户名
        try:
            features.append(os.getlogin())
        except Exception:
            pass
        
        # 组合所有特征并生成哈希
        combined = "|".join(features)
        device_id = hashlib.sha256(combined.encode('utf-8')).hexdigest()
        
        return device_id
    
    @staticmethod
    def get_platform() -> str:
        """
        获取当前平台标识
        
        Returns:
            平台标识 (windows / mac / linux)
        """
        system = platform.system().lower()
        if system == "windows":
            return "windows"
        elif system == "darwin":
            return "mac"
        else:
            return "linux"
    
    @staticmethod
    def get_device_user_name() -> str:
        """
        获取设备用户名
        
        Returns:
            设备用户名（机器名（用户名））
        """
        node_name = ""
        user_name = ""
        
        # 获取机器名
        try:
            node_name = platform.node()
        except Exception:
            pass
        
        # 获取用户名
        try:
            user_name = os.getlogin()
        except Exception:
            pass
        
        # 组合成 "机器名（用户名）" 格式
        if node_name and user_name:
            return f"{node_name}（{user_name}）"
        elif node_name:
            return node_name
        elif user_name:
            return user_name
        return ""
