# -*- coding: utf-8 -*-
"""
ffmpeg 自动下载和安装管理器
"""
import os
import sys
import platform
import subprocess
import zipfile
import tarfile
import shutil
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError
import json


class FFmpegManager:
    """ffmpeg 管理器"""
    
    # ffmpeg 下载链接
    FFMPEG_DOWNLOADS = {
        'Windows': {
            'url': 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip',
            'filename': 'ffmpeg-essentials.zip',
            'extract_dir': 'ffmpeg-essentials-build'
        },
        'Darwin': {  # macOS
            'url': 'https://evermeet.cx/ffmpeg/getrelease/ffmpeg/zip',
            'filename': 'ffmpeg.zip',
            'extract_dir': 'ffmpeg'
        },
        'Linux': {
            'url': 'https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz',
            'filename': 'ffmpeg.tar.xz',
            'extract_dir': 'ffmpeg-amd64-static'
        }
    }
    
    def __init__(self):
        self.system = platform.system()
        self.user_dir = Path.home() / '.jmeow_kit' / 'ffmpeg'
        self.user_dir.mkdir(parents=True, exist_ok=True)
    
    def is_installed(self):
        """检查 ffmpeg 是否已安装"""
        # 1. 检查系统 PATH
        try:
            result = subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return True
        except Exception:
            pass
        
        # 2. 检查用户目录
        ffmpeg_path = self.get_ffmpeg_path()
        if ffmpeg_path and ffmpeg_path.exists():
            return True
        
        return False
    
    def get_ffmpeg_path(self):
        """获取 ffmpeg 可执行文件路径"""
        if self.system == 'Windows':
            return self.user_dir / 'bin' / 'ffmpeg.exe'
        else:
            return self.user_dir / 'bin' / 'ffmpeg'
    
    def download_ffmpeg(self, progress_callback=None):
        """下载 ffmpeg"""
        if self.system not in self.FFMPEG_DOWNLOADS:
            return False, f"不支持的操作系统: {self.system}"
        
        download_info = self.FFMPEG_DOWNLOADS[self.system]
        url = download_info['url']
        filename = download_info['filename']
        
        download_path = self.user_dir / filename
        
        try:
            if progress_callback:
                progress_callback(f"开始下载 ffmpeg...")
            
            # 下载文件
            request = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            response = urlopen(request, timeout=30)
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            chunk_size = 8192
            last_percent = -1  # 记录上次显示的百分比
            
            if progress_callback:
                progress_callback(f"文件大小: {total_size / 1024 / 1024:.2f} MB")
            
            with open(download_path, 'wb') as f:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    # 只在百分比变化时更新（减少UI更新频率）
                    if total_size > 0 and progress_callback:
                        percent = int(downloaded / total_size * 100)
                        if percent != last_percent:
                            progress_callback(f"下载进度: {percent}%")
                            last_percent = percent
            
            if progress_callback:
                progress_callback("下载完成，开始解压...")
            
            # 解压文件
            success, message = self.extract_ffmpeg(download_path, progress_callback)
            
            # 删除下载文件
            if download_path.exists():
                download_path.unlink()
            
            return success, message
        
        except URLError as e:
            return False, f"下载失败: {str(e)}"
        except Exception as e:
            return False, f"下载出错: {str(e)}"
    
    def extract_ffmpeg(self, archive_path, progress_callback=None):
        """解压 ffmpeg"""
        try:
            if progress_callback:
                progress_callback("正在解压文件...")
            
            if self.system == 'Windows':
                # Windows: ZIP 文件
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    # 找到 ffmpeg 可执行文件
                    for member in zip_ref.namelist():
                        if member.endswith('ffmpeg.exe'):
                            # 提取到用户目录
                            source = zip_ref.open(member)
                            target = self.user_dir / 'bin' / 'ffmpeg.exe'
                            target.parent.mkdir(parents=True, exist_ok=True)
                            with open(target, 'wb') as f:
                                shutil.copyfileobj(source, f)
                            source.close()
                        
                        elif member.endswith('ffprobe.exe'):
                            source = zip_ref.open(member)
                            target = self.user_dir / 'bin' / 'ffprobe.exe'
                            target.parent.mkdir(parents=True, exist_ok=True)
                            with open(target, 'wb') as f:
                                shutil.copyfileobj(source, f)
                            source.close()
            
            elif self.system == 'Darwin':
                # macOS: ZIP 文件
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(self.user_dir / 'bin')
                    
                    # 设置执行权限
                    ffmpeg_path = self.user_dir / 'bin' / 'ffmpeg'
                    if ffmpeg_path.exists():
                        ffmpeg_path.chmod(0o755)
            
            else:
                # Linux: tar.xz 文件
                with tarfile.open(archive_path, 'r:xz') as tar_ref:
                    for member in tar_ref.getmembers():
                        if 'ffmpeg' in member.name and member.name.endswith('ffmpeg'):
                            source = tar_ref.extractfile(member)
                            target = self.user_dir / 'bin' / 'ffmpeg'
                            target.parent.mkdir(parents=True, exist_ok=True)
                            with open(target, 'wb') as f:
                                shutil.copyfileobj(source, f)
                            target.chmod(0o755)
                        
                        elif 'ffprobe' in member.name and member.name.endswith('ffprobe'):
                            source = tar_ref.extractfile(member)
                            target = self.user_dir / 'bin' / 'ffprobe'
                            target.parent.mkdir(parents=True, exist_ok=True)
                            with open(target, 'wb') as f:
                                shutil.copyfileobj(source, f)
                            target.chmod(0o755)
            
            if progress_callback:
                progress_callback("解压完成")
            
            return True, "ffmpeg 安装成功"
        
        except Exception as e:
            return False, f"解压失败: {str(e)}"
    
    def get_ffmpeg_env_path(self):
        """获取 ffmpeg 的 PATH 环境变量"""
        bin_dir = self.user_dir / 'bin'
        if bin_dir.exists():
            return str(bin_dir)
        return None
    
    def add_to_path(self):
        """将 ffmpeg 添加到当前进程的 PATH"""
        bin_dir = self.get_ffmpeg_env_path()
        if bin_dir:
            current_path = os.environ.get('PATH', '')
            if bin_dir not in current_path:
                os.environ['PATH'] = f"{bin_dir}{os.pathsep}{current_path}"
            return True
        return False
    
    def remove_ffmpeg(self):
        """删除已下载的 ffmpeg"""
        try:
            if self.user_dir.exists():
                shutil.rmtree(self.user_dir)
            return True, "ffmpeg 已删除"
        except Exception as e:
            return False, f"删除失败: {str(e)}"
