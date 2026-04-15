# -*- coding: utf-8 -*-
"""
依赖安装脚本 - 用于打包后的程序首次运行时安装缺失的依赖
"""
import os
import sys
import subprocess
import platform
from pathlib import Path


def get_base_dir():
    """获取程序基础目录"""
    if getattr(sys, 'frozen', False):
        # 打包后的程序
        return Path(sys.executable).parent
    else:
        # 开发环境
        return Path(__file__).parent


def check_module(module_name):
    """检查模块是否已安装"""
    try:
        __import__(module_name)
        return True
    except ImportError:
        return False


def install_package(package_name, index_url=None):
    """安装Python包"""
    cmd = [sys.executable, '-m', 'pip', 'install', package_name]
    if index_url:
        cmd.extend(['--index-url', index_url])
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600  # 10分钟超时
        )
        return result.returncode == 0
    except Exception as e:
        print(f"安装失败: {e}")
        return False


def check_and_install_dependencies():
    """检查并安装必要的依赖"""
    base_dir = get_base_dir()
    log_file = base_dir / 'dependency_install.log'
    
    # 需要检查的依赖
    dependencies = [
        {
            'name': 'torch',
            'display': 'PyTorch',
            'package': 'torch torchvision torchaudio',
            'index_url': 'https://download.pytorch.org/whl/cu121',
            'required': False,  # 可选依赖
        },
        {
            'name': 'faster_whisper',
            'display': 'faster-whisper',
            'package': 'faster-whisper',
            'index_url': None,
            'required': True,  # 必需依赖
        },
    ]
    
    missing_deps = []
    
    for dep in dependencies:
        if not check_module(dep['name']):
            missing_deps.append(dep)
    
    if not missing_deps:
        print("所有依赖已安装")
        return True
    
    # 显示缺失的依赖
    print("\n" + "=" * 50)
    print("检测到缺失的依赖:")
    for dep in missing_deps:
        print(f"  - {dep['display']}")
    print("=" * 50 + "\n")
    
    # 安装依赖
    for dep in missing_deps:
        print(f"\n正在安装 {dep['display']}...")
        
        success = install_package(
            dep['package'],
            dep.get('index_url')
        )
        
        if success:
            print(f"✓ {dep['display']} 安装成功")
        else:
            if dep['required']:
                print(f"✗ {dep['display']} 安装失败（必需依赖）")
                return False
            else:
                print(f"✗ {dep['display']} 安装失败（可选依赖，继续）")
    
    print("\n所有依赖安装完成！")
    return True


if __name__ == '__main__':
    check_and_install_dependencies()
